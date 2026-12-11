# worker.py — POSE DEL CUERPO, MANOS y CARA con IA (ONNX) en un proceso APARTE de TD (modulo ia_pose).
# Mismo esquema que ia_recorte/worker.py: lo arranca TD con su python.exe; si truena, TD sigue.
#   python.exe -I worker.py <memoria> <pose.onnx> <carpeta python de ia> [manos.onnx] [cara.onnx]
# Memoria (archivo mmap en %TEMP%), cada lado escribe SOLO sus campos:
#   TD:     0 magic · 4 alto · 8 ancho · 12 in_seq · 20 parar · 24 td_t (double, 24-31)
#           96 quiere manos (u32) · 100 quiere cara (u32) · 104 lado de la imagen grande (u32)
#   worker: 16 out_seq · 32 worker_t · 40 ms pose · 48 estado (32 bytes) · 80 ms manos y cara (double)
#   despues de 128 bytes, en orden:
#     imagen RGB uint8 192x192 (de arriba a abajo, con barras: la camara entera cabe) -> la POSE
#     pose: 17 x (y, x, confianza) float32, en coordenadas de ese cuadro (0-1, y hacia abajo)
#     imagen RGB uint8 GxG (G = campo 104), el MISMO cuadro con las mismas barras, mas grande -> MANOS y CARA
#     manos: 2 x 21 x (y, x, confianza, z) float32 (mano 0 = la de la muneca izquierda de la pose, 1 = derecha)
#     cara: 478 x (y, x, confianza, z) float32
# Las manos y la cara NO usan un detector: el recuadro sale de la pose (muneca + codo, ojos + nariz) o, si en el
# cuadro anterior ya se encontraron, de sus propios puntos (como hace MediaPipe al seguir).
# Los recortes (girados, bilineales) se hacen en la GPU con un ONNX chiquito de GridSample que se arma aqui mismo
# (~2 ms los tres); si esa GPU no puede, en numpy (~5 ms cada uno).
import mmap
import struct
import sys
import time

MEM, MODELO, PYIA = sys.argv[1], sys.argv[2], sys.argv[3]
MANOS = sys.argv[4] if len(sys.argv) > 4 else ''
CARA = sys.argv[5] if len(sys.argv) > 5 else ''
sys.path.insert(0, PYIA)
import numpy as np            # noqa: E402
import onnxruntime as ort     # noqa: E402

CAB = 128
N_POSE = 17 * 3 * 4
N_MANOS = 2 * 21 * 4 * 4
N_CARA = 478 * 4 * 4
NM, NC = 224, 256                 # entrada del modelo de manos y del de cara
ESC_CARA = 1.7                    # recuadro al seguir = lo que mide la malla x esto (1.5 se encoge, 2.0 crece)
PRES_MANO = 0.35                  # MediaPipe usa 0.5; con camaras de show (lejos, borrosas) se pierden mucho


def u32(m, o):
    return struct.unpack_from('<I', m, o)[0]


def f64(m, o):
    return struct.unpack_from('<d', m, o)[0]


def estado(m, txt):
    struct.pack_into('<d', m, 32, time.time())
    struct.pack_into('<32s', m, 48, txt.encode('utf-8')[:32])


def sesion(ruta):
    ops = ort.SessionOptions()
    ops.log_severity_level = 3
    return ort.InferenceSession(ruta, ops, providers=['DmlExecutionProvider', 'CPUExecutionProvider'])


def unit(v):
    L = float(np.hypot(v[0], v[1]))
    return (v / L).astype(np.float32) if L > 1e-6 else np.array([0.0, -1.0], np.float32)


def puntos_recorte(roi, n):
    """Pixeles de la imagen (x, y) que caen en cada pixel del recorte n x n. roi = (centro, lado, der, arriba):
    'der' y 'arriba' son los vectores unitarios de la imagen que quedan a la derecha y arriba del recorte."""
    c, lado, der, arriba = roi
    t = (np.arange(n, dtype=np.float32) + 0.5) / n - 0.5
    px = c[0] + lado * (t[None, :] * der[0] - t[:, None] * arriba[0])
    py = c[1] + lado * (t[None, :] * der[1] - t[:, None] * arriba[1])
    return px.astype(np.float32), py.astype(np.float32)


def a_imagen(roi, q, n):
    """Puntos del recorte (k, 2: x, y en pixeles 0-n) -> pixeles de la imagen."""
    c, lado, der, arriba = roi
    qx, qy = q[:, 0] / n - 0.5, q[:, 1] / n - 0.5
    return np.stack([c[0] + lado * (qx * der[0] - qy * arriba[0]),
                     c[1] + lado * (qx * der[1] - qy * arriba[1])], axis=1).astype(np.float32)


def recorte_numpy(img, roi, n):
    """Plan B sin GPU: bilineal en numpy. img G x G x 3 uint8 -> n x n x 3 float32 0-1."""
    G = img.shape[0]
    px, py = puntos_recorte(roi, n)
    px = np.clip(px - 0.5, 0, G - 1.001)
    py = np.clip(py - 0.5, 0, G - 1.001)
    x0, y0 = px.astype(np.int32), py.astype(np.int32)
    fx, fy = (px - x0.astype(np.float32))[..., None], (py - y0.astype(np.float32))[..., None]
    plano = img.reshape(-1, 3).astype(np.float32) * (1.0 / 255.0)
    k = (y0 * G + x0).ravel()
    a, b = plano[k].reshape(n, n, 3), plano[k + 1].reshape(n, n, 3)
    d, e = plano[k + G].reshape(n, n, 3), plano[k + G + 1].reshape(n, n, 3)
    ab = a + (b - a) * fx
    return ab + (d + (e - d) * fx - ab) * fy


class Recortes:
    """Los recortes de las dos manos y la cara en UNA pasada de GPU (GridSample). Plan B: numpy."""

    def __init__(self):
        self.s = None
        try:
            from onnx import helper as h, TensorProto as T
            nodos = [
                h.make_node('Cast', ['img'], ['f'], to=T.FLOAT),
                h.make_node('Mul', ['f', 'k255'], ['f1']),
                h.make_node('Transpose', ['f1'], ['f2'], perm=[2, 0, 1]),
                h.make_node('Unsqueeze', ['f2', 'ax0'], ['x']),
                h.make_node('GridSample', ['x', 'gm'], ['hm'], mode='bilinear', padding_mode='border', align_corners=0),
                h.make_node('Transpose', ['hm'], ['manos'], perm=[0, 2, 3, 1]),
                h.make_node('GridSample', ['x', 'gc'], ['cara'], mode='bilinear', padding_mode='border', align_corners=0),
            ]
            g = h.make_graph(
                nodos, 'recortes',
                [h.make_tensor_value_info('img', T.UINT8, ['G', 'G', 3]),
                 h.make_tensor_value_info('gm', T.FLOAT, [1, NM, 2 * NM, 2]),
                 h.make_tensor_value_info('gc', T.FLOAT, [1, NC, NC, 2])],
                [h.make_tensor_value_info('manos', T.FLOAT, [1, NM, 2 * NM, 3]),
                 h.make_tensor_value_info('cara', T.FLOAT, [1, 3, NC, NC])],
                [h.make_tensor('k255', T.FLOAT, [], [1 / 255.0]), h.make_tensor('ax0', T.INT64, [1], [0])])
            mod = h.make_model(g, opset_imports=[h.make_opsetid('', 16)])
            mod.ir_version = 8
            self.s = ort.InferenceSession(mod.SerializeToString(),
                                          providers=['DmlExecutionProvider', 'CPUExecutionProvider'])
        except Exception:
            self.s = None
        self.gm = np.zeros((1, NM, 2 * NM, 2), np.float32)
        self.gc = np.zeros((1, NC, NC, 2), np.float32)

    def sacar(self, img, rois_m, roi_c):
        """img G x G x 3 uint8. Regresa ([mano0, mano1] NHWC (1, NM, NM, 3) o None, cara NCHW (1, 3, NC, NC) o None)."""
        G = float(img.shape[0])
        if self.s is None:
            mm = [recorte_numpy(img, r, NM)[None] if r is not None else None for r in rois_m]
            cc = recorte_numpy(img, roi_c, NC).transpose(2, 0, 1)[None] if roi_c is not None else None
            return mm, (np.ascontiguousarray(cc) if cc is not None else None)
        for k, r in enumerate(rois_m):
            if r is not None:
                px, py = puntos_recorte(r, NM)
                self.gm[0, :, k * NM:(k + 1) * NM, 0] = px * (2.0 / G) - 1.0
                self.gm[0, :, k * NM:(k + 1) * NM, 1] = py * (2.0 / G) - 1.0
        if roi_c is not None:
            px, py = puntos_recorte(roi_c, NC)
            self.gc[0, :, :, 0] = px * (2.0 / G) - 1.0
            self.gc[0, :, :, 1] = py * (2.0 / G) - 1.0
        om, oc = self.s.run(None, {'img': img, 'gm': self.gm, 'gc': self.gc})
        mm = [np.ascontiguousarray(om[:, :, k * NM:(k + 1) * NM]) if r is not None else None for k, r in enumerate(rois_m)]
        return mm, (oc if roi_c is not None else None)


class Manos:
    """MediaPipe Hands (landmarks, 224x224 NHWC 0-1): 21 puntos en pixeles del recorte y presencia."""

    def __init__(self, ruta):
        self.s = sesion(ruta)
        self.ent = self.s.get_inputs()[0].name
        self.prev = [None, None]          # puntos (21, 2) en pixeles de la imagen grande del cuadro anterior

    def roi(self, k, pose, G):
        """Recuadro de la mano k: de sus puntos anteriores (sigue) o de la pose (muneca + codo)."""
        p = self.prev[k]
        if p is not None:
            arriba = unit(p[9] - p[0])                       # muneca -> nudillo del medio = arriba
            der = np.array([-arriba[1], arriba[0]], np.float32)
            lo, hi = p.min(0), p.max(0)
            lado = max(float(max(hi - lo)) * 1.9, 24.0)
            return (lo + hi) * 0.5 + arriba * lado * 0.05, lado, der, arriba
        mu, co = pose[9 + k], pose[7 + k]                    # (y, x, conf) 0-1
        if mu[2] < 0.2 or co[2] < 0.2:
            return None
        w = np.array([mu[1], mu[0]], np.float32) * G
        d = w - np.array([co[1], co[0]], np.float32) * G
        L = float(np.hypot(*d))
        if L < 4:
            return None
        arriba = (d / L).astype(np.float32)
        der = np.array([-arriba[1], arriba[0]], np.float32)
        return w + arriba * L * 0.35, max(L * 1.3, 24.0), der, arriba

    def rois(self, pose, G):
        a, b = self.prev
        if a is not None and b is not None:                  # las dos siguen la MISMA mano: se queda la que la pose
            ca, cb = a.mean(0), b.mean(0)                     # ve mas cerca de su muneca
            if np.hypot(*(ca - cb)) < 0.5 * float(max(a.max(0) - a.min(0))):
                mu = [np.array([pose[9 + k][1], pose[9 + k][0]], np.float32) * G for k in range(2)]
                k = 1 if np.hypot(*(ca - mu[0])) < np.hypot(*(cb - mu[1])) else 0
                self.prev[k] = None
        return [self.roi(k, pose, G) for k in range(2)]

    def leer(self, rois, recortes, G, salida):
        for k in range(2):
            salida[k] = 0.0
            if recortes[k] is None:
                self.prev[k] = None
                continue
            o = self.s.run(None, {self.ent: recortes[k]})
            pres = float(np.asarray(o[1]).ravel()[0])
            if pres < PRES_MANO:
                self.prev[k] = None
                continue
            pts = np.asarray(o[0], np.float32).reshape(21, 3)
            q = a_imagen(rois[k], pts[:, :2], NM)
            self.prev[k] = q
            salida[k, :, 0] = q[:, 1] / G
            salida[k, :, 1] = q[:, 0] / G
            salida[k, :, 2] = pres
            salida[k, :, 3] = pts[:, 2] / NM


class Cara:
    """MediaPipe Face Mesh V2 (256x256 NCHW 0-1): 478 puntos en pixeles del recorte. Si es cara lo decide la pose."""

    def __init__(self, ruta):
        self.s = sesion(ruta)
        self.ent = self.s.get_inputs()[0].name
        self.prev = None
        self.lado = 0.0

    def roi(self, pose, G):
        p = self.prev
        if p is not None:
            der = unit(p[263] - p[33])                       # rabillo de un ojo al otro (en la imagen)
            arriba = np.array([der[1], -der[0]], np.float32)
            if np.dot(arriba, p[168] - p[152]) < 0:          # entrecejo arriba de la barbilla
                der, arriba = -der, -arriba
            # de lado o con lentes la linea de los ojos miente un poco y, girando con ella, el error se suma cuadro a
            # cuadro hasta perderla: solo el 60% del giro y tope de 35 grados
            ang = float(np.clip(np.arctan2(der[1], der[0]) * 0.6, -0.61, 0.61))
            der = np.array([np.cos(ang), np.sin(ang)], np.float32)
            arriba = np.array([der[1], -der[0]], np.float32)
            lo, hi = p.min(0), p.max(0)
            ext = float(max(hi - lo))
            # x ESC_CARA, girado con los ojos y 10% hacia arriba (la frente casi no tiene puntos): lo unico que no la perdio
            # en el barrido con caras chicas, de lado y con lentes (2026-12-01). Con caras chicas o tapadas el tamano
            # que da la malla brinca y, siguiendo, se suma: maximo 10% de cambio por cuadro.
            lado = max(ext * ESC_CARA, 24.0)
            if self.lado:
                lado = min(max(lado, self.lado * 0.9), self.lado * 1.1)
            c = (lo + hi) * 0.5 + arriba * ext * 0.1
            cab = self.roi_pose(pose, G) if pose is not None else None
            if cab is None or np.hypot(*(c - cab[0])) < max(lado, cab[1]):
                if cab is not None:                          # amarrado al tamano de la cabeza que ve la pose
                    lado = min(max(lado, cab[1] * 0.6), cab[1] * 1.5)
                self.lado = lado
                return c, lado, der, arriba
            self.prev = None                                 # se fue a otra cara (o a nada): de vuelta a la pose
        r = self.roi_pose(pose, G) if pose is not None else None
        self.lado = r[1] if r is not None else 0.0
        return r

    def roi_pose(self, pose, G):
        """Recuadro de la cabeza segun la pose (nariz, ojos, orejas)."""
        n, oi, od = pose[0], pose[1], pose[2]
        if min(n[2], oi[2], od[2]) < 0.2:
            return None
        P = lambda q: np.array([q[1], q[0]], np.float32) * G  # noqa: E731
        n, oi, od = P(n), P(oi), P(od)
        ed = float(np.hypot(*(oi - od)))
        # tamano de la cabeza: entre los ojos, entre las orejas o de la nariz a la oreja (de perfil los ojos se juntan)
        lado = ed * 4.2
        orejas = [q for q in (pose[3], pose[4]) if q[2] > 0.2]
        if len(orejas) == 2:
            lado = max(lado, float(np.hypot(*(P(orejas[0]) - P(orejas[1])))) * 1.9)
        for q in orejas:
            lado = max(lado, float(np.hypot(*(P(q) - n))) * 2.6)
        if lado < 12:
            return None
        if ed > 0.12 * lado:                                 # de frente o tres cuartos: girar con la linea de los ojos
            der = unit(oi - od)
            arriba = np.array([der[1], -der[0]], np.float32)
            if np.dot(arriba, (oi + od) * 0.5 - n) < 0:
                der, arriba = -der, -arriba
        else:                                                # de perfil: derecho
            der, arriba = np.array([1.0, 0.0], np.float32), np.array([0.0, -1.0], np.float32)
        return n + arriba * lado * 0.05, max(lado, 24.0), der, arriba

    def valida(self, q, pose, G):
        """Confianza (0-1) de que la malla q (478 x 2, pixeles) es la cara del artista, o 0. Las salidas de "hay cara"
        de este modelo NO sirven (con un recuadro vacio inventa una cara y dice que si; probado 2026-12-01): decide
        la POSE. La nariz de la malla tiene que caer en la nariz de la pose y el tamano cuadrar con esa cabeza."""
        if pose is None:
            return 1.0
        n, oi, od = pose[0], pose[1], pose[2]
        conf = float(min(n[2], max(oi[2], od[2])))
        if conf < 0.25:
            return 0.0
        nariz = np.array([n[1], n[0]], np.float32) * G
        alto = float(np.hypot(*(q[10] - q[152])))
        if alto < 4.0 or float(np.hypot(*(q[1] - nariz))) > 0.35 * alto:
            return 0.0
        cab = self.roi_pose(pose, G)
        if cab is not None and not (0.15 < alto / cab[1] < 1.2):
            return 0.0
        return min(1.0, conf + 0.3)

    def leer(self, roi, recorte, G, salida, pose=None):
        """True si encontro la cara."""
        salida[:] = 0.0
        if recorte is None:
            self.prev = None
            return False
        o = self.s.run(None, {self.ent: recorte})
        pts = np.asarray(o[0], np.float32).reshape(478, 3)
        q = a_imagen(roi, pts[:, :2], NC)
        hay = self.valida(q, pose, G)
        if hay <= 0.0:
            self.prev = None
            return False
        self.prev = q
        salida[:, 0] = q[:, 1] / G
        salida[:, 1] = q[:, 0] / G
        salida[:, 2] = hay
        salida[:, 3] = pts[:, 2] / NC
        return True


def manos_y_cara(img, pose, R, manos, cara, quiere_m, quiere_c, sal_m, sal_c):
    """Un cuadro: recuadros (de la pose o siguiendo) -> recortes en la GPU -> modelos -> puntos en la imagen."""
    G = img.shape[0]
    rm = manos.rois(pose, G) if quiere_m else [None, None]
    rc = cara.roi(pose, G) if quiere_c else None
    mm, cc = R.sacar(img, rm, rc)
    if quiere_m:
        manos.leer(rm, mm, G, sal_m)
    if quiere_c:
        siguiendo = cara.prev is not None
        if not cara.leer(rc, cc, G, sal_c, pose) and siguiendo:
            r2 = cara.roi_pose(pose, G)                      # el seguimiento se fue: en el mismo cuadro, desde la pose
            if r2 is not None:
                cara.lado = r2[1]
                cara.leer(r2, R.sacar(img, [None, None], r2)[1], G, sal_c, pose)


def main():
    with open(MEM, 'r+b') as f:
        m = mmap.mmap(f.fileno(), 0)
    alto, ancho = u32(m, 4), u32(m, 8)
    G = u32(m, 104)
    n_in = alto * ancho * 3
    o_in = CAB
    o_pose = o_in + n_in
    o_g = o_pose + N_POSE
    o_manos = o_g + G * G * 3
    o_cara = o_manos + N_MANOS
    estado(m, 'cargando modelo')
    try:
        s = sesion(MODELO)
    except Exception as e:
        estado(m, ('error: %s' % e)[:32])
        return
    manos = cara = R = None
    if G and (MANOS or CARA):
        R = Recortes()
        try:
            manos = Manos(MANOS) if MANOS else None
        except Exception:
            manos = None
        try:
            cara = Cara(CARA) if CARA else None
        except Exception:
            cara = None
    entrada = s.get_inputs()[0].name
    gpu = 'Dml' in s.get_providers()[0]
    estado(m, 'listo (GPU)' if gpu else 'listo (CPU)')
    sal_m = np.zeros((2, 21, 4), np.float32)
    sal_c = np.zeros((478, 4), np.float32)
    ultimo = 0
    while True:
        ahora = time.time()
        if u32(m, 20) or ahora - f64(m, 24) > 10:      # TD pidio parar o dejo de latir
            break
        struct.pack_into('<d', m, 32, ahora)
        seq = u32(m, 12)
        if seq == ultimo:
            time.sleep(0.002)
            continue
        ultimo = seq
        t0 = time.perf_counter()
        img = np.frombuffer(m, np.uint8, n_in, o_in).reshape(1, alto, ancho, 3).astype(np.float32)   # 0-255, NHWC
        p = np.ascontiguousarray(s.run(None, {entrada: img})[0].reshape(17, 3), np.float32)        # y, x, confianza
        m[o_pose:o_pose + p.nbytes] = p.tobytes()
        t1 = time.perf_counter()
        struct.pack_into('<d', m, 40, (t1 - t0) * 1000.0)
        quiere_m = bool(manos is not None and u32(m, 96))
        quiere_c = bool(cara is not None and u32(m, 100))
        if quiere_m or quiere_c:
            grande = np.frombuffer(m, np.uint8, G * G * 3, o_g).reshape(G, G, 3)
            try:
                manos_y_cara(grande, p, R, manos, cara, quiere_m, quiere_c, sal_m, sal_c)
            except Exception as e:                      # una falla aqui no tumba la pose
                sal_m[:] = 0.0
                sal_c[:] = 0.0
                estado(m, ('manos/cara: %s' % e)[:32])
            m[o_manos:o_manos + N_MANOS] = sal_m.tobytes()
            m[o_cara:o_cara + N_CARA] = sal_c.tobytes()
            struct.pack_into('<d', m, 80, (time.perf_counter() - t1) * 1000.0)
        struct.pack_into('<I', m, 16, ultimo)          # al ultimo: TD solo lee la salida ya completa
        estado(m, 'GPU corriendo' if gpu else 'CPU corriendo')
    estado(m, 'apagado')


if __name__ == '__main__':
    main()
