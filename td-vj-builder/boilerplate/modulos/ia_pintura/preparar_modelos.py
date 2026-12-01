#!/usr/bin/env python3
"""preparar_modelos.py — baja y prepara los modelos de ESTILO PINTURA (modulo ia_pintura). FUERA de TD, una vez por compu.

    python preparar_modelos.py [carpeta]        (default: D:/td_ia/modelos/estilo)

Necesita `pip install onnx` (cualquier Python). Baja los 5 modelos fast neural style de onnx/models (Apache-2.0,
6.7 MB c/u) y escribe <estilo>-dyn.onnx: el mismo modelo con alto y ancho LIBRES (los originales solo aceptan
224x224 y la pintura salia borrosa). Los pesos no cambian. En la RTX 2060: ~25 ms por imagen a 640x360.
"""
import os
import sys
import urllib.request

URL = 'https://media.githubusercontent.com/media/onnx/models/main/validated/vision/style_transfer/fast_neural_style/model/%s-9.onnx'
ESTILOS = ['mosaic', 'candy', 'rain-princess', 'udnie', 'pointilism']


def dinamico(origen, destino):
    import onnx
    m = onnx.load(origen)
    inits = {i.name for i in m.graph.initializer}
    for v in list(m.graph.input) + list(m.graph.output):
        if v.name in inits:
            continue
        d = v.type.tensor_type.shape.dim
        d[2].ClearField('dim_value')
        d[2].dim_param = 'alto'
        d[3].ClearField('dim_value')
        d[3].dim_param = 'ancho'
    del m.graph.value_info[:]
    solo = [i for i in m.graph.input if i.name not in inits]    # sin initializers en los inputs (optimiza mejor)
    del m.graph.input[:]
    m.graph.input.extend(solo)
    onnx.save(m, destino)


def main():
    carpeta = sys.argv[1] if len(sys.argv) > 1 else 'D:/td_ia/modelos/estilo'
    os.makedirs(carpeta, exist_ok=True)
    for e in ESTILOS:
        orig = os.path.join(carpeta, e + '-9.onnx')
        if not os.path.exists(orig):
            print('bajando', e)
            urllib.request.urlretrieve(URL % e, orig)
        dinamico(orig, os.path.join(carpeta, e + '-dyn.onnx'))
        print('[ok]', e + '-dyn.onnx')
    print('listo: en TD, show > Pintura > Carpeta de modelos =', carpeta, '(o dejarla vacia si es la default)')


if __name__ == '__main__':
    main()
