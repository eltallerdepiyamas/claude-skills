# worker.py — RECORTE del artista con IA (Robust Video Matting) en un proceso APARTE de TD (modulo ia_recorte).
# Mismo esquema que ia_profundidad/worker.py: lo arranca TD con su python.exe; si truena, TD sigue.
#   python.exe -I worker.py <memoria> <modelo.onnx> <carpeta python de ia> <downsample_ratio>
# Memoria (archivo mmap en %TEMP%), cada lado escribe SOLO sus campos:
#   TD:     0 magic · 4 alto · 8 ancho · 12 in_seq · 20 parar · 24 td_t (double, 24-31) · 96 reset
#   worker: 16 out_seq · 32 worker_t · 40 ms · 48 estado (32 bytes)
#   despues de 128 bytes: imagen RGB uint8 (de arriba a abajo), luego alfa float32 (1 = persona).
import mmap
import struct
import sys
import time

MEM, MODELO, PYIA, RATIO = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
sys.path.insert(0, PYIA)
import numpy as np            # noqa: E402
import onnxruntime as ort     # noqa: E402

CAB = 128


def u32(m, o):
    return struct.unpack_from('<I', m, o)[0]


def f64(m, o):
    return struct.unpack_from('<d', m, o)[0]


def estado(m, txt):
    struct.pack_into('<d', m, 32, time.time())
    struct.pack_into('<32s', m, 48, txt.encode('utf-8')[:32])


def main():
    with open(MEM, 'r+b') as f:
        m = mmap.mmap(f.fileno(), 0)
    alto, ancho = u32(m, 4), u32(m, 8)
    n_in = alto * ancho * 3
    o_in, o_out = CAB, CAB + n_in
    estado(m, 'cargando modelo')
    ops = ort.SessionOptions()
    ops.log_severity_level = 3
    try:
        s = ort.InferenceSession(MODELO, ops, providers=['DmlExecutionProvider', 'CPUExecutionProvider'])
    except Exception as e:
        estado(m, ('error: %s' % e)[:32])
        return
    gpu = 'Dml' in s.get_providers()[0]
    estado(m, 'listo (GPU)' if gpu else 'listo (CPU)')
    cero = np.zeros((1, 1, 1, 1), np.float32)
    rec = [cero] * 4                           # memoria del video (RVM es recurrente: bordes estables)
    dr = np.array([RATIO], np.float32)
    ultimo, reset_visto = 0, 0
    while True:
        ahora = time.time()
        if u32(m, 20) or ahora - f64(m, 24) > 10:      # TD pidio parar o dejo de latir
            break
        struct.pack_into('<d', m, 32, ahora)
        r = u32(m, 96)
        if r != reset_visto:                           # cambio de camara / corte: olvidar lo anterior
            reset_visto, rec = r, [cero] * 4
        seq = u32(m, 12)
        if seq == ultimo:
            time.sleep(0.002)
            continue
        ultimo = seq
        t0 = time.perf_counter()
        img = np.frombuffer(m, np.uint8, n_in, o_in).reshape(alto, ancho, 3)
        src = (img.astype(np.float32) / 255.0).transpose(2, 0, 1)[None]
        out = s.run(None, {'src': src, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': dr})
        rec = out[2:6]
        a = np.ascontiguousarray(out[1][0, 0], np.float32)
        m[o_out:o_out + a.nbytes] = a.tobytes()
        struct.pack_into('<d', m, 40, (time.perf_counter() - t0) * 1000.0)
        estado(m, 'GPU corriendo' if gpu else 'CPU corriendo')
        struct.pack_into('<I', m, 16, ultimo)          # al ultimo: TD solo lee la salida ya completa
    estado(m, 'apagado')          # (sin m.close(): numpy aun ve la memoria; al salir el proceso se libera)


if __name__ == '__main__':
    main()
