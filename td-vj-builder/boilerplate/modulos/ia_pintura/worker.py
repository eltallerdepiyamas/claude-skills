# worker.py — ESTILO PINTURA con IA (fast neural style, ONNX) en un proceso APARTE de TD (modulo ia_pintura).
# Mismo esquema que ia_recorte/worker.py: lo arranca TD con su python.exe; si truena, TD sigue.
#   python.exe -I worker.py <memoria> <carpeta de modelos> <carpeta python de ia> <estilo1,estilo2,...>
# Memoria (archivo mmap en %TEMP%), cada lado escribe SOLO sus campos:
#   TD:     0 magic · 4 alto · 8 ancho · 12 in_seq · 20 parar · 24 td_t · 96 estilo (indice en la lista; 24-31 es el double td_t)
#   worker: 16 out_seq · 32 worker_t · 40 ms · 48 estado (32 bytes)
#   despues de 128 bytes: imagen RGB uint8 (de arriba a abajo) de TD, luego la imagen PINTADA RGB uint8.
import mmap
import os
import struct
import sys
import time

MEM, MODELOS, PYIA, ESTILOS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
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
    n = alto * ancho * 3
    o_in, o_out = CAB, CAB + n
    ops = ort.SessionOptions()
    ops.log_severity_level = 3
    sesiones = {}                 # un modelo por estilo, se carga la primera vez que se pide (~1 s)
    gpu = False

    def sesion(i):
        nonlocal gpu
        i = min(max(i, 0), len(ESTILOS) - 1)
        if i not in sesiones:
            estado(m, 'cargando ' + ESTILOS[i])
            ruta = os.path.join(MODELOS, ESTILOS[i] + '-dyn.onnx')
            s = ort.InferenceSession(ruta, ops, providers=['DmlExecutionProvider', 'CPUExecutionProvider'])
            gpu = 'Dml' in s.get_providers()[0]
            sesiones[i] = (s, s.get_inputs()[0].name)
        return sesiones[i]

    try:
        sesion(u32(m, 96))
    except Exception as e:
        estado(m, ('error: %s' % e)[:32])
        return
    estado(m, 'listo (GPU)' if gpu else 'listo (CPU)')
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
        try:
            s, nombre = sesion(u32(m, 96))
        except Exception as e:
            estado(m, ('error: %s' % e)[:32])
            time.sleep(0.5)
            continue
        t0 = time.perf_counter()
        img = np.frombuffer(m, np.uint8, n, o_in).reshape(alto, ancho, 3)
        x = img.astype(np.float32).transpose(2, 0, 1)[None]          # el modelo quiere RGB 0-255
        y = s.run(None, {nombre: x})[0][0]
        out = np.ascontiguousarray(np.clip(y, 0, 255).transpose(1, 2, 0).astype(np.uint8))
        m[o_out:o_out + n] = out.tobytes()
        struct.pack_into('<d', m, 40, (time.perf_counter() - t0) * 1000.0)
        estado(m, 'GPU corriendo' if gpu else 'CPU corriendo')
        struct.pack_into('<I', m, 16, ultimo)          # al ultimo: TD solo lee la salida ya completa
    estado(m, 'apagado')


if __name__ == '__main__':
    main()
