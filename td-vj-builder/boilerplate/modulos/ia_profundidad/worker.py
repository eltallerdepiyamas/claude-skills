# worker.py — PROFUNDIDAD por IA en un proceso APARTE de TouchDesigner (modulo ia_profundidad).
# Lo arranca TD con su propio python.exe; si este proceso truena, TD sigue al aire.
#   python.exe -I worker.py <memoria> <modelo.onnx> <carpeta python de ia>
# Memoria compartida (archivo mmap en %TEMP%): TD escribe la imagen chica (RGB uint8, de arriba a abajo) y sube
# in_seq; aqui se corre Depth Anything V2 y se escribe la profundidad (float32 0-1, 1 = cerca) con out_seq = in_seq.
# Se apaga solo si TD deja de latir 10 s (TD cerrado o trabado) o si TD pide parar.
import mmap
import os
import struct
import sys
import time

MEM, MODELO, PYIA = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, PYIA)
import numpy as np            # noqa: E402
import onnxruntime as ort     # noqa: E402

# cabecera (cada lado escribe SOLO sus campos, en su lugar fijo):
#   TD:     0 magic 'TDIA' · 4 alto · 8 ancho · 12 in_seq · 20 parar · 24 td_t
#   worker: 16 out_seq · 32 worker_t · 40 ms · 48 estado (32 bytes)
TAM_CAB = 128
MEDIA = np.array([0.485, 0.456, 0.406], np.float32).reshape(3, 1, 1)
DESV = np.array([0.229, 0.224, 0.225], np.float32).reshape(3, 1, 1)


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
    o_in, o_out = TAM_CAB, TAM_CAB + n_in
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
    ultimo, lo, hi = 0, None, None
    while True:
        ahora = time.time()
        if u32(m, 20) or ahora - f64(m, 24) > 10:     # TD pidio parar o dejo de latir
            break
        struct.pack_into('<d', m, 32, ahora)
        seq = u32(m, 12)
        if seq == ultimo:
            time.sleep(0.003)
            continue
        ultimo = seq
        t0 = time.perf_counter()
        img = np.frombuffer(m, np.uint8, n_in, o_in).reshape(alto, ancho, 3)
        x = (img.astype(np.float32).transpose(2, 0, 1) / 255.0 - MEDIA) / DESV
        d = s.run(None, {'pixel_values': x[None]})[0][0]
        # normalizacion estable: percentiles 2-98 con memoria (sin parpadeo de brillo entre cuadros)
        a, b = np.percentile(d, 2), np.percentile(d, 98)
        lo = a if lo is None else lo * 0.85 + a * 0.15
        hi = b if hi is None else hi * 0.85 + b * 0.15
        d = np.clip((d - lo) / max(hi - lo, 1e-6), 0.0, 1.0).astype(np.float32)
        if d.shape != (alto, ancho):
            d = d[:alto, :ancho]
        m[o_out:o_out + d.nbytes] = d.tobytes()
        struct.pack_into('<d', m, 40, (time.perf_counter() - t0) * 1000.0)
        estado(m, 'GPU corriendo' if gpu else 'CPU corriendo')
        struct.pack_into('<I', m, 16, ultimo)          # al ultimo: TD solo lee la salida ya completa
    estado(m, 'apagado')          # (sin m.close(): numpy aun ve la memoria; al salir el proceso se libera)


if __name__ == '__main__':
    main()
