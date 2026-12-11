# ia_pose — POSE DEL CUERPO con IA (MoveNet Lightning, Issue #11): 17 puntos del artista (nariz, hombros, codos,
#   munecas, caderas, rodillas, tobillos...) de CUALQUIER TOP (capturadora, video), no solo webcams.
#   Mismo esquema que ia_recorte: la IA corre en un PROCESO APARTE (worker.py con el python.exe de TD).
#   /project2/ia_pose: sel (la camara) -> chico (192x192 con barras: la camara entera) -> [memoria <-> worker]
#   -> puntos en coordenadas de la CAMARA (0-1, abajo-izquierda como TD), suavizados:
#     out1  = TOP 17x1 rgba32float (r = u, g = v, b = confianza): las escenas lo leen con texelFetch
#     pose  = CHOP con nariz_u, nariz_v, nariz_c ... tobillo_der_c (para cualquier otra cosa)
#     out3  = la camara RETRASADA lo que tarda la pose (para que el esqueleto no llegue tarde; tope 5 cuadros)
#   Pagina Pose del show: Modo · Camara · Poses por segundo · Suavizado · Confianza minima · Estado.
#   ~2 ms por pose en una RTX 2060. Modelo: control/preparar_ia.py (D:/td_ia/modelos/pose). Trae la escena ESQUELETO.
S = op('/project2/show')
R = op('/project2')

LIB = r'''# ia_lib — puente con el worker de pose (lo escribe modulos/ia_pose/instalar.py; no editar aqui)
import mmap, os, struct, subprocess, sys, tempfile, time
import numpy as np
LADO = 192
CAB = 128
N_IN, N_OUT = LADO * LADO * 3, 17 * 3 * 4
GRANDE = 512                      # la misma camara, mas grande, para recortar manos y cara (worker.py)
N_G, N_MANOS, N_CARA = GRANDE * GRANDE * 3, 2 * 21 * 4 * 4, 478 * 4 * 4
MODELO = 'pose/movenet_lightning_v4.onnx'
MODELO_MANOS = 'manos/handpose_mediapipe_2023feb.onnx'
MODELO_CARA = 'cara/facemesh_v2_256.onnx'
NOMBRES = ['nariz', 'ojo_izq', 'ojo_der', 'oreja_izq', 'oreja_der', 'hombro_izq', 'hombro_der', 'codo_izq',
           'codo_der', 'muneca_izq', 'muneca_der', 'cadera_izq', 'cadera_der', 'rodilla_izq', 'rodilla_der',
           'tobillo_izq', 'tobillo_der']
ESCENA = '/project2/base17/escena_modular'
TAG = 'usa_ia_pose'               # lo pone _lib/ia_escena.py en las escenas que usan la pose
TAG_MANOS, TAG_CARA = 'usa_ia_manos', 'usa_ia_cara'   # ademas de la pose, usan las manos / la cara
TAGS = (TAG, TAG_MANOS, TAG_CARA)
_M = {'puntos': np.zeros((17, 3), np.float32), 'manos': np.zeros((2, 21, 4), np.float32),
      'cara': np.zeros((478, 4), np.float32)}


def _S():
    return op('/project2/show')


def modo():
    return str(_S().par.Iaposmodo.eval())


def escenas():
    E = op(ESCENA)
    return [c for c in E.children if set(TAGS) & set(c.tags)] if E is not None else []


def visuales():
    """Bases de VISUAL (1-16) o de FX (18-32) que usan la pose (tag usa_ia_pose: estela_cuerpo, manos_de_luz...)."""
    R = op('/project2')
    return [b for b in (R.op('base%d' % k) for k in list(range(1, 17)) + list(range(18, 33)))
            if b is not None and set(TAGS) & set(b.tags)]


def al_aire(tags=TAGS):
    """Hay al aire una escena, un VISUAL (switch2) o un FX (switch23) con alguno de estos tags."""
    E = op(ESCENA)
    p = getattr(E.par, 'Modoescena', None) if E is not None else None
    c = E.op(str(p.eval())) if p is not None else None
    if c is not None and set(tags) & set(c.tags):
        return True
    for lib in ('vis_knobs_lib', 'fx_knobs_lib'):
        v = op('/project2/' + lib)
        try:
            b = v.module.active_base() if v is not None else None
        except Exception:
            b = None
        if b is not None and set(tags) & set(b.tags):
            return True
    return False


def quiere(que):
    """'manos' o 'cara': el worker los calcula este cuadro? (show > Pose > Manos / Cara: auto = solo si algo al
    aire los usa; cuestan ~3 ms la pareja de manos y ~2 ms la cara, en el proceso de la IA, no en el de TD)."""
    m = str(getattr(_S().par, 'Iapos' + que).eval())
    if m == 'apagado' or not trabajar():
        return False
    return m == 'siempre' or modo() == 'siempre' or al_aire((TAG_MANOS,) if que == 'manos' else (TAG_CARA,))


def cargar():
    m = modo()
    return m == 'siempre' or (m == 'auto' and bool(escenas() or visuales()))


def trabajar():
    m = modo()
    return m == 'siempre' or (m == 'auto' and al_aire())


def listo():
    """1 si hay pose fresca (la escena la usa); 0 = la escena se ve sin esqueleto."""
    return 1.0 if trabajar() and corriendo() and time.time() - _M.get('t_leido', 0) < 1.0 else 0.0


def _ia():
    d = project.folder
    for _ in range(4):
        c = os.path.join(d, '_recursos_td', 'ia')
        if os.path.isdir(c):
            return c.replace(chr(92), '/')
        d = os.path.dirname(d)
    return ''


def pyia():
    """onnxruntime local (control/preparar_ia.py) o el de _recursos_td."""
    for c in ('D:/td_ia/venv_onnx/Lib/site-packages', 'C:/td_ia/venv_onnx/Lib/site-packages',
              (_ia() + '/python') if _ia() else ''):
        if c and os.path.isdir(os.path.join(c, 'onnxruntime')):
            return c
    return ''


def modelo(rel=MODELO):
    for c in ('D:/td_ia/modelos/' + rel, 'C:/td_ia/modelos/' + rel, (_ia() + '/modelos/' + rel) if _ia() else ''):
        if c and os.path.exists(c):
            return c
    return ''


def corriendo():
    p = _M.get('proc')
    return p is not None and p.poll() is None


def arrancar():
    if corriendo():
        return
    py_ia, mod = pyia(), modelo()
    if not py_ia or not mod:
        _M['error'] = 'falta la IA en esta compu: python control/preparar_ia.py'
        return
    if not sys.platform.startswith('win'):
        _M['error'] = 'por ahora solo Windows (DirectML)'
        return
    for k in ('m', 'f'):
        try:
            _M[k].close()
        except Exception:
            pass
    viejo = _M.get('mem')
    if viejo:
        try:
            os.remove(viejo)
        except OSError:
            pass
    mem = os.path.join(tempfile.gettempdir(), 'td_ia_pose_%d_%d.mem' % (os.getpid(), int(time.time() * 1000)))
    with open(mem, 'wb') as f:
        f.write(bytes(CAB + N_IN + N_OUT + N_G + N_MANOS + N_CARA))
    f = open(mem, 'r+b')
    m = mmap.mmap(f.fileno(), 0)
    struct.pack_into('<4sII', m, 0, b'TDIA', LADO, LADO)
    struct.pack_into('<d', m, 24, time.time())
    struct.pack_into('<I', m, 104, GRANDE)
    py = app.binFolder + '/python.exe'
    worker = project.folder + '/modulos/ia_pose/worker.py'
    # sin el modelo de manos o de cara (preparar_ia.py viejo) la pose sigue igual
    proc = subprocess.Popen([py, '-I', worker, mem, mod, py_ia, modelo(MODELO_MANOS), modelo(MODELO_CARA)],
                            creationflags=0x08000000, stdout=subprocess.DEVNULL,
                            stderr=open(os.path.join(tempfile.gettempdir(), 'td_ia_pose.log'), 'w'))
    _M.update({'m': m, 'f': f, 'proc': proc, 'seq': 0, 'leido': 0, 'error': '', 'mem': mem, 't_cuadros': []})


def parar():
    m = _M.get('m')
    if m is not None:
        try:
            struct.pack_into('<I', m, 20, 1)
        except Exception:
            pass
    p = _M.get('proc')
    if p is not None:
        try:
            p.wait(timeout=2)
        except Exception:
            p.kill()
    _M['proc'] = None


def _a_camara(p):
    """Del cuadro cuadrado con barras (192 o GRANDE) a coordenadas de la CAMARA (u derecha, v ARRIBA como TD).
    p: (n, 3+) con y, x, confianza[, z]; regresa u, v, confianza[, z]."""
    sel = parent().op('sel')
    asp = max(sel.width, 1) / max(sel.height, 1)
    y, x = p[:, 0], p[:, 1]
    if asp >= 1.0:
        u, yy = x, (y - 0.5) * asp + 0.5
    else:
        u, yy = (x - 0.5) / asp + 0.5, y
    q = np.array(p, np.float32, copy=True)
    q[:, 0], q[:, 1] = u, 1.0 - yy
    return q


def _suavizar(viejo, nuevo, s):
    """Puntos (n, 4) u, v, confianza, z: suaviza lo que sigue visto; lo que aparece entra sin suavizar."""
    ok = nuevo[:, 2] > 0.0
    r = viejo.copy()
    sigue = ok & (viejo[:, 2] > 0.0)
    if sigue.any() and np.median(np.hypot(*(nuevo[sigue, :2] - viejo[sigue, :2]).T)) > 0.08:
        sigue[:] = False                                   # brinco (corte de camara, otra mano): sin suavizar, si no
                                                           # quedan puntos fantasma a medio camino
    r[sigue, :2] = viejo[sigue, :2] * s + nuevo[sigue, :2] * (1.0 - s)
    r[sigue, 3] = viejo[sigue, 3] * s + nuevo[sigue, 3] * (1.0 - s)
    r[ok & ~sigue] = nuevo[ok & ~sigue]
    r[ok, 2] = nuevo[ok, 2]
    r[~ok, 2] = viejo[~ok, 2] * 0.6 * (viejo[~ok, 2] > 0.05)   # lo que se pierde se apaga rapido
    return r


def cuadro():
    """Cada cuadro (Execute DAT reloj): latido, leer la pose nueva (suavizada) y mandar la siguiente imagen."""
    S = _S()
    if not cargar():
        if corriendo():
            parar()
        return
    if not corriendo():
        if time.time() - _M.get('reintento', 0) > 5:
            _M['reintento'] = time.time()
            try:
                arrancar()
            except Exception as e:
                _M['error'] = str(e)[:80]
        return
    m = _M['m']
    struct.pack_into('<d', m, 24, time.time())
    hecho = struct.unpack_from('<I', m, 16)[0]
    if hecho and hecho != _M['leido']:
        nuevo = _a_camara(np.frombuffer(m, np.float32, 51, CAB + N_IN).reshape(17, 3))
        s = min(max(float(S.par.Iapossuave.eval()), 0.0), 0.95)
        viejo = _M['puntos']
        ok = nuevo[:, 2] >= float(S.par.Iaposconf.eval())
        mezcla = viejo.copy()
        mezcla[ok, :2] = viejo[ok, :2] * s + nuevo[ok, :2] * (1.0 - s)
        nuevos = ok & (viejo[:, 2] <= 0.0)                  # punto que reaparece: sin suavizar desde donde estaba
        mezcla[nuevos, :2] = nuevo[nuevos, :2]
        mezcla[:, 2] = np.where(ok, nuevo[:, 2], viejo[:, 2] * 0.7)   # el que se pierde se apaga poco a poco
        _M['puntos'] = mezcla
        o = CAB + N_IN + N_OUT + N_G
        if struct.unpack_from('<I', m, 96)[0]:
            nm = np.frombuffer(m, np.float32, 2 * 21 * 4, o).reshape(2, 21, 4)
            # las manos se mueven mas rapido que el cuerpo: su propio suavizado, menor (si no, el dibujo se queda atras)
            sm = min(max(_pv('Iapossuavem', s * 0.5), 0.0), 0.95)
            _M['manos'] = np.stack([_suavizar(_M['manos'][k], _a_camara(nm[k]), sm) for k in range(2)])
        else:
            _M['manos'] = np.zeros((2, 21, 4), np.float32)
        if struct.unpack_from('<I', m, 100)[0]:
            nc = np.frombuffer(m, np.float32, 478 * 4, o + N_MANOS).reshape(478, 4)
            sc = min(max(_pv('Iapossuavec', s), 0.0), 0.95)
            _M['cara'] = _suavizar(_M['cara'], _a_camara(nc), sc)
        else:
            _M['cara'] = np.zeros((478, 4), np.float32)
        f0 = _M.setdefault('enviado', {}).pop(hecho, None)     # cuadro de la imagen que dio esta pose
        if f0 is not None:
            lat = absTime.frame - f0
            _M['lat'] = lat if 'lat' not in _M else _M['lat'] * 0.8 + lat * 0.2
        _M['leido'] = hecho
        _M['t_leido'] = time.time()
        _M['t_cuadros'] = (_M['t_cuadros'] + [time.time()])[-30:]
        for n in ('puntos', 'canales', 'manos_pts', 'cara_pts'):
            if parent().op(n) is not None:
                parent().op(n).cook(force=True)
    if hecho != _M['seq'] or not trabajar():
        return
    ahora = time.time()
    if ahora - _M.get('t_envio', 0) < 1.0 / max(1.0, S.par.Iaposvel.eval()):
        return
    img = parent().op('chico').numpyArray(delayed=True)
    if img is None:
        return
    qm, qc = quiere('manos'), quiere('cara')
    g = parent().op('grande').numpyArray(delayed=True) if (qm or qc) else None
    if g is None:
        qm = qc = False
    _M['t_envio'] = ahora
    m[CAB:CAB + N_IN] = (np.clip(img[::-1, :, :3], 0, 1) * 255).astype(np.uint8).tobytes()
    if g is not None:
        o = CAB + N_IN + N_OUT
        m[o:o + N_G] = (np.clip(g[::-1, :, :3], 0, 1) * 255).astype(np.uint8).tobytes()
    struct.pack_into('<II', m, 96, int(qm), int(qc))
    _M['seq'] += 1
    env = _M.setdefault('enviado', {})
    env[_M['seq']] = absTime.frame - 1                   # numpyArray(delayed=True) = la imagen del cuadro anterior
    for k in [k for k in env if k < _M['seq'] - 20]:
        env.pop(k)
    struct.pack_into('<I', m, 12, _M['seq'])


def retraso():
    """Cuadros que se retrasa la camara (out3) para que empate con el esqueleto. 0 sin pose fresca o apagado.
    Tope 5: mas atras la camara ya no empata con el audio (misma idea que el recorte, Issue #6).
    CALIBRAR > Retraso: ajuste suma o resta cuadros a lo medido (si en el venue el esqueleto va antes o despues)."""
    if not _S().par.Iapossync.eval() or not listo():
        return 0
    aj = int(_pv('Iaposretaj', 0))
    return int(min(max(round(min(max(_M.get('lat', 0.0), 0.0), 5)) + aj, 0), 8))


_VOLVIO = {}


def recien(o):
    # cuadros desde que el nodo o volvio a cocinarse. Un FX / escena fuera del aire NO se cocina: su Cache TOP se queda
    # con los cuadros de la vez anterior y, al volver, mostraba otro video un instante (2026-12-01, visto por el usuario)
    f = absTime.frame
    d = _VOLVIO.get(o.path)
    if d is None or f - d[1] > 2 or f < d[1]:
        d = [f, f]
    d[1] = f
    _VOLVIO[o.path] = d
    return f - d[0]


def retraso_de(cache):
    # retraso para ESE Cache TOP: 0 al volver al aire y sube conforme se llena con cuadros nuevos
    return min(retraso(), recien(cache))


def _pv(n, d):
    # valor de un parametro de show > Pose; d si el show es de antes de que existiera
    p = getattr(_S().par, n, None)
    return float(p.eval()) if p is not None else float(d)


def _cal(q):
    """CALIBRAR: espejo, escala (desde el centro) y mover. q = copia con u, v en las columnas 0 y 1.
    Se aplica al leer: los puntos guardados quedan crudos (el suavizado no se entera de la calibracion)."""
    esp, e, dx, dy = bool(_pv('Iaposespejo', 0)), _pv('Iaposescala', 1.0), _pv('Iaposdx', 0.0), _pv('Iaposdy', 0.0)
    if not esp and e == 1.0 and dx == 0.0 and dy == 0.0:
        return q
    u = q[..., 0]
    if esp:
        u = 1.0 - u
    q[..., 0] = (u - 0.5) * e + 0.5 + dx
    q[..., 1] = (q[..., 1] - 0.5) * e + 0.5 + dy
    return q


def puntos():
    p = _cal(_M['puntos'].copy())
    if not listo():
        p[:, 2] = 0.0
    return p


def manos():
    """(2, 21, 4): u, v, confianza, z de cada punto de cada mano (0 = la izquierda de la pose, 1 = la derecha)."""
    return _cal(_M['manos'].copy()) if listo() else np.zeros((2, 21, 4), np.float32)


def cara():
    """(478, 4): u, v, confianza, z de la malla de la cara (MediaPipe Face Mesh: 468 + 10 del iris)."""
    return _cal(_M['cara'].copy()) if listo() else np.zeros((478, 4), np.float32)


def _d(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def gestos():
    """Numeros listos para mover cosas (0-1): por mano centro, punta del indice, pellizco y abierta; de la cara
    centro, boca abierta y ojos abiertos. Distancias medidas contra el tamano de la mano / de la cara."""
    asp = max(parent().op('sel').width, 1) / max(parent().op('sel').height, 1)
    g = {}
    for k, lado in enumerate(('izq', 'der')):
        h = manos()[k].copy()
        h[:, 0] *= asp                                     # distancias sin estirar por el aspecto
        hay = float(h[0, 2])
        palma = max(_d(h[0], h[9]), 1e-4)                  # muneca -> nudillo del medio
        g['mano_%s_c' % lado] = hay
        g['mano_%s_u' % lado], g['mano_%s_v' % lado] = float(manos()[k, 9, 0]), float(manos()[k, 9, 1])
        g['mano_%s_indice_u' % lado], g['mano_%s_indice_v' % lado] = float(manos()[k, 8, 0]), float(manos()[k, 8, 1])
        g['mano_%s_pellizco' % lado] = (1.0 - min(max(_d(h[4], h[8]) / palma - 0.15, 0.0) / 0.6, 1.0)) * (hay > 0)
        abre = np.mean([_d(h[0], h[i]) for i in (8, 12, 16, 20)]) / palma
        g['mano_%s_abierta' % lado] = min(max((abre - 1.0) / 0.9, 0.0), 1.0) * (hay > 0)
    c = cara().copy()
    c[:, 0] *= asp
    hay = float(c[0, 2])
    alto = max(_d(c[10], c[152]), 1e-4)                    # frente -> barbilla
    g['cara_c'] = hay
    g['cara_u'], g['cara_v'] = float(cara()[1, 0]), float(cara()[1, 1])     # punta de la nariz
    g['cara_boca'] = min(max(_d(c[13], c[14]) / alto / 0.25, 0.0), 1.0) * (hay > 0)
    ojo = (_d(c[159], c[145]) + _d(c[386], c[374])) * 0.5 / alto
    g['cara_ojos'] = min(max((ojo - 0.015) / 0.05, 0.0), 1.0) * (hay > 0)
    return g


def estado():
    m = modo()
    if m == 'apagado':
        return 'APAGADO'
    if not cargar():
        return 'AUTOMATICO · ninguna escena usa la pose'
    if _M.get('error'):
        return 'NO ARRANCA: ' + _M['error']
    if not corriendo():
        return 'ARRANCANDO...'
    if not trabajar():
        return 'EN ESPERA · trabaja cuando una escena de pose esta al aire'
    txt = struct.unpack_from('<32s', _M['m'], 48)[0].split(bytes(1))[0].decode('utf-8', 'replace')
    t = _M.get('t_cuadros') or []
    por_s = (len(t) - 1) / max(t[-1] - t[0], 1e-3) if len(t) > 1 else 0.0
    ms = struct.unpack_from('<d', _M['m'], 40)[0]
    vistos = int((_M['puntos'][:, 2] >= float(_S().par.Iaposconf.eval())).sum())
    sync = (' · camara retrasada %d cuadros' % retraso()) if _S().par.Iapossync.eval() else ''
    extra = ''
    if quiere('manos') or quiere('cara'):
        partes = []
        if quiere('manos'):
            partes.append('%d manos' % int((_M['manos'][:, 0, 2] > 0).sum()) if modelo(MODELO_MANOS) else 'sin modelo de manos')
        if quiere('cara'):
            partes.append(('cara si' if _M['cara'][0, 2] > 0 else 'cara no') if modelo(MODELO_CARA) else 'sin modelo de cara')
        extra = ' · %s (+%.1f ms)' % (', '.join(partes), struct.unpack_from('<d', _M['m'], 80)[0])
    # menos de 20 poses por segundo con 20+ pedidas: la GPU esta ocupada (visual pesado, camaras): se nota en el dibujo
    gpu = ' · GPU CARGADA (bajar visual o poses por segundo)' if 1 < por_s < min(20, _S().par.Iaposvel.eval() - 2) else ''
    return ('%s · %.0f por segundo · %.1f ms · %d de 17 puntos%s%s%s' % (txt.upper() or 'CARGANDO', por_s, ms, vistos, extra, sync, gpu)) if por_s else (txt.upper() or 'CARGANDO MODELO')
'''

CB_TOP = r'''# puntos_callbacks — Script TOP de ia_pose: 17x1 rgba32float (r = u, g = v, b = confianza)
import numpy as np
def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return


def onCook(scriptOp):
    p = op('ia_lib').module.puntos()
    a = np.ones((1, 17, 4), np.float32)
    a[0, :, :3] = p
    scriptOp.copyNumpyArray(a)
    return
'''

CB_MANOS = r'''# manos_callbacks — Script TOP de ia_pose: 21x2 rgba32float (renglon 0 = mano izq, 1 = der; r = u, g = v,
#   b = confianza, a = profundidad relativa a la muneca). Puntos de MediaPipe Hands: 0 muneca, 4 punta del pulgar,
#   8 indice, 12 medio, 16 anular, 20 menique.
import numpy as np
def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return


def onCook(scriptOp):
    scriptOp.copyNumpyArray(np.ascontiguousarray(op('ia_lib').module.manos(), np.float32))
    return
'''

CB_CARA = r'''# cara_callbacks — Script TOP de ia_pose: 478x1 rgba32float (r = u, g = v, b = confianza, a = profundidad).
#   Malla de MediaPipe Face Mesh: 1 punta de la nariz, 13/14 labios, 33/263 rabillos de los ojos, 468/473 iris.
import numpy as np
def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return


def onCook(scriptOp):
    scriptOp.copyNumpyArray(np.ascontiguousarray(op('ia_lib').module.cara()[None], np.float32))
    return
'''

CB_CHOP = r'''# canales_callbacks — Script CHOP de ia_pose: nariz_u, nariz_v, nariz_c ... tobillo_der_c
def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return


def onCook(scriptOp):
    lib = op('ia_lib').module
    p = lib.puntos()
    scriptOp.clear()
    scriptOp.numSamples = 1
    for i, n in enumerate(lib.NOMBRES):
        for j, s in enumerate(('u', 'v', 'c')):
            scriptOp.appendChan('%s_%s' % (n, s))[0] = float(p[i, j])
    for n, v in lib.gestos().items():                # manos y cara: pellizco, abierta, boca, ojos...
        scriptOp.appendChan(n)[0] = v
    return
'''

REL = r'''# reloj — ia_pose: cada cuadro habla con el worker; al cerrar TD lo apaga
def onFrameStart(frame):
    op('ia_lib').module.cuadro()
    return


def onExit():
    op('ia_lib').module.parar()
    return
'''

C = R.op('ia_pose') or R.create(baseCOMP, 'ia_pose')
C.comment = 'POSE DEL CUERPO con IA (modulos/ia_pose). out1 = 17 puntos (TOP 17x1) · pose = CHOP'
exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
lugar_modulo(C)


def nodo(tipo, nombre, x, y):
    o = C.op(nombre) or C.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    for d in list(o.docked):             # Script / GLSL traen sus DATs pegados: aqui los callbacks y el shader son propios
        if d.name.startswith(nombre) or d.name.endswith('_callbacks1'):
            d.destroy()
    return o


lib = nodo(textDAT, 'ia_lib', 0, 300)
try:
    lib.module.parar()
except Exception:
    pass
lib.text = LIB
cbt = nodo(textDAT, 'puntos_callbacks', 200, 300)
cbt.text = CB_TOP
cbc = nodo(textDAT, 'canales_callbacks', 400, 300)
cbc.text = CB_CHOP
sel = nodo(selectTOP, 'sel', 0, 0)
sel.par.top.expr = "op('/project2/show').par.Iaposfuente.eval()"
chico = nodo(fitTOP, 'chico', 200, 0)
chico.inputConnectors[0].connect(sel)
chico.par.outputresolution = 'custom'
chico.par.resolutionw, chico.par.resolutionh = 192, 192
chico.par.fit = 'fitbest'                # con barras: la camara entera (MoveNet quiere el cuerpo sin deformar)
chico.tags.add('res_propia')
grande = nodo(fitTOP, 'grande', 200, -150)       # misma camara y mismas barras, para recortar manos y cara
grande.inputConnectors[0].connect(sel)
grande.par.outputresolution = 'custom'
grande.par.resolutionw, grande.par.resolutionh = 512, 512
grande.par.fit = 'fitbest'
grande.tags.add('res_propia')
cbm = nodo(textDAT, 'manos_callbacks', 600, 300)
cbm.text = CB_MANOS
cbf = nodo(textDAT, 'cara_callbacks', 800, 300)
cbf.text = CB_CARA
mp = nodo(scriptTOP, 'manos_pts', 400, -450)
mp.par.callbacks = cbm
mp.par.outputresolution = 'custom'
mp.par.resolutionw, mp.par.resolutionh = 21, 2
mp.par.format = 'rgba32float'
mp.tags.add('res_propia')
om = nodo(outTOP, 'manos', 600, -450)
om.inputConnectors[0].connect(mp)
fp = nodo(scriptTOP, 'cara_pts', 400, -600)
fp.par.callbacks = cbf
fp.par.outputresolution = 'custom'
fp.par.resolutionw, fp.par.resolutionh = 478, 1
fp.par.format = 'rgba32float'
fp.tags.add('res_propia')
of = nodo(outTOP, 'cara', 600, -600)
of.inputConnectors[0].connect(fp)
pt = nodo(scriptTOP, 'puntos', 400, 0)
pt.par.callbacks = cbt
pt.par.outputresolution = 'custom'
pt.par.resolutionw, pt.par.resolutionh = 17, 1
pt.par.format = 'rgba32float'
pt.tags.add('res_propia')
o1 = nodo(outTOP, 'out1', 600, 0)
o1.inputConnectors[0].connect(pt)
ch = nodo(scriptCHOP, 'canales', 400, -150)
ch.par.callbacks = cbc
oc = nodo(outCHOP, 'pose', 600, -150)
oc.inputConnectors[0].connect(ch)
# CAMARA EN SINCRONIA: la pose llega unos cuadros tarde; un Cache TOP retrasa la camara esa edad medida
# (ia_lib.retraso()). out3 = esa camara (las escenas de pose la usan si miran la misma camara).
rt = nodo(cacheTOP, 'retraso', 200, -300)
rt.inputConnectors[0].connect(sel)
rt.par.cachesize = 10                       # hasta 8 cuadros (5 medidos + ajuste de CALIBRAR)
rt.par.outputindex.expr = "-op('ia_lib').module.retraso_de(me)"
rt.par.active = True
o3 = nodo(outTOP, 'out3', 400, -300)
o3.inputConnectors[0].connect(rt)
# VER PUNTOS (CALIBRAR): lo que ve la IA encima de la salida final. /project1/test_switch toma la vista
# como entrada 2 solo con show > Pose > Ver puntos encendido (apagado: la vista no se cocina).
cfr = nodo(textDAT, 'calibrar_frag', 1000, 300)
cfr.par.file = project.folder + '/shaders/global/calibrar_ia.frag'
cfr.par.syncfile = True
fin = nodo(selectTOP, 'final', 800, -750)
fin.par.top = '/project1/color_final'
vs = nodo(glslmultiTOP, 'vista', 1000, -750)
for _i, _o in enumerate((fin, pt, mp, fp)):
    vs.inputConnectors[_i].connect(_o)
vs.par.pixeldat = cfr
vs.par.outputresolution = 'useinput'
vs.par.vec0name = 'uResolution'
vs.par.vec0valuex.expr = "me.inputs[0].width if me.inputs else 1920"
vs.par.vec0valuey.expr = "me.inputs[0].height if me.inputs else 1080"
vs.tags.add('res_propia')
P1 = op('/project1')
_ts = P1.op('test_switch') if P1 is not None else None
if _ts is not None:
    cp = P1.op('cal_puntos') or P1.create(selectTOP, 'cal_puntos')
    cp.par.top = C.path + '/vista'
    cp.nodeX, cp.nodeY = _ts.nodeX, _ts.nodeY + 340
    cp.comment = 'VER PUNTOS (show > Pose > CALIBRAR): ia_pose/vista, entrada 2 de test_switch'
    _ts.inputConnectors[2].connect(cp)
    _ts.par.index.expr = ("2 if getattr(op('/project2/show').par, 'Iaposver', None) and op('/project2/show').par.Iaposver.eval() "
                          "else int(op('/project2/show').par.Pantallas.eval())")
rel = nodo(executeDAT, 'reloj', 0, 150)
rel.text = REL
rel.par.framestart = True
rel.par.exit = True
rel.par.active = True

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Pose'), None) or S.appendCustomPage('Pose')


def nuevo(n, crear, valor=None, **rango):
    if not hasattr(S.par, n):
        p = crear(n)[0]
        if valor is not None:
            p.default = valor
            p.val = valor
    p = getattr(S.par, n)
    for k, v in rango.items():
        setattr(p, k, v)
    return p


recien = not hasattr(S.par, 'Iaposmodo')
nuevo('Iaposmodo', lambda n: pg.appendMenu(n, label='Modo'), None)
S.par.Iaposmodo.menuNames = ['apagado', 'auto', 'siempre']
S.par.Iaposmodo.menuLabels = ['Apagado', 'Automatico (con una escena de pose al aire)', 'Siempre']
S.par.Iaposmodo.default = 'auto'
if recien:
    S.par.Iaposmodo = 'auto'
E = '/project2/base17/escena_modular'
fuente = E + '/SLOT_UNICA' if op(E + '/SLOT_UNICA') is not None else E + '/CAM_1'
nuevo('Iaposfuente', lambda n: pg.appendTOP(n, label='Camara (TOP)'), fuente if op(fuente) is not None else '')
nuevo('Iaposvel', lambda n: pg.appendInt(n, label='Poses por segundo'), 30, normMin=5, normMax=30, clampMin=True, min=2, clampMax=True, max=60)
nuevo('Iapossuave', lambda n: pg.appendFloat(n, label='Suavizado (0 = nervioso, 0.9 = muy lento)'), 0.5, normMin=0, normMax=0.9, clampMin=True, min=0, clampMax=True, max=0.95)
nuevo('Iaposconf', lambda n: pg.appendFloat(n, label='Confianza minima (puntos dudosos se apagan)'), 0.3, normMin=0, normMax=1, clampMin=True, min=0, clampMax=True, max=1)
nuevo('Iapossync', lambda n: pg.appendToggle(n, label='Retrasar la camara para que empate con el esqueleto'), True)
for _n, _lab in (('Iaposmanos', 'Manos (21 puntos por mano)'), ('Iaposcara', 'Cara (478 puntos)')):
    _rec = not hasattr(S.par, _n)
    nuevo(_n, lambda n, l=_lab: pg.appendMenu(n, label=l), None)
    getattr(S.par, _n).menuNames = ['apagado', 'auto', 'siempre']
    getattr(S.par, _n).menuLabels = ['Apagado', 'Automatico (con algo al aire que las use)', 'Siempre']
    getattr(S.par, _n).default = 'auto'
    if _rec:
        setattr(S.par, _n, 'auto')
S.par.Iapossuave.label = 'Suavizado del cuerpo (0 = nervioso, 0.9 = muy lento)'
# CALIBRAR (en el venue, con el artista enfrente): Ver puntos encima de la SALIDA y mover hasta que caigan encima
nuevo('Iaposver', lambda n: pg.appendToggle(n, label='Ver puntos (encima de la SALIDA, tambien sale por NDI / Spout)'), False)
nuevo('Iaposretaj', lambda n: pg.appendInt(n, label='Retraso de la camara: ajuste (cuadros, + = camara mas atras)'), 0, normMin=-3, normMax=5, clampMin=True, min=-5, clampMax=True, max=8)
nuevo('Iaposdx', lambda n: pg.appendFloat(n, label='Mover puntos: horizontal'), 0.0, normMin=-0.2, normMax=0.2, clampMin=True, min=-0.5, clampMax=True, max=0.5)
nuevo('Iaposdy', lambda n: pg.appendFloat(n, label='Mover puntos: vertical'), 0.0, normMin=-0.2, normMax=0.2, clampMin=True, min=-0.5, clampMax=True, max=0.5)
nuevo('Iaposescala', lambda n: pg.appendFloat(n, label='Escala de los puntos (desde el centro)'), 1.0, normMin=0.5, normMax=1.5, clampMin=True, min=0.25, clampMax=True, max=2.0)
nuevo('Iaposespejo', lambda n: pg.appendToggle(n, label='Espejo (la camara sale volteada)'), False)
nuevo('Iapossuavem', lambda n: pg.appendFloat(n, label='Suavizado de las manos'), 0.25, normMin=0, normMax=0.9, clampMin=True, min=0, clampMax=True, max=0.95)
nuevo('Iapossuavec', lambda n: pg.appendFloat(n, label='Suavizado de la cara'), 0.4, normMin=0, normMax=0.9, clampMin=True, min=0, clampMax=True, max=0.95)
nuevo('Iaposestado', lambda n: pg.appendStr(n, label='Estado'), '')
S.par.Iaposestado.expr = "op('/project2/ia_pose/ia_lib').module.estado() if absTime.frame >= 0 else ''"
S.par.Iaposestado.readOnly = True
secciones(S, 'Pose', [('Hiapos', 'POSE DEL CUERPO CON IA', ['Iaposmodo', 'Iaposfuente']),
                      ('Hiaposmc', 'MANOS Y CARA', ['Iaposmanos', 'Iaposcara']),
                      ('Hiaposaj', 'AJUSTES', ['Iaposvel', 'Iaposconf', 'Iapossync']),
                      ('Hiaposcal', 'CALIBRAR', ['Iaposver', 'Iaposretaj', 'Iaposdx', 'Iaposdy', 'Iaposescala', 'Iaposespejo',
                                                 'Iapossuave', 'Iapossuavem', 'Iapossuavec']),
                      ('Hiaposlee', 'LECTURA', ['Iaposestado'])])
if op('/project2/base17/escena_modular') is not None:
    _p = project.folder + '/modulos/ia_pose/escena_esqueleto.py'
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
print('[ok] ia_pose: %s · modelo %s · manos %s · cara %s · show > Pose > Modo' % (
    lib.module.estado(), lib.module.modelo() or 'NO ENCONTRADO (python control/preparar_ia.py)',
    'si' if lib.module.modelo(lib.module.MODELO_MANOS) else 'NO (python control/preparar_ia.py)',
    'si' if lib.module.modelo(lib.module.MODELO_CARA) else 'NO (python control/preparar_ia.py)'))
