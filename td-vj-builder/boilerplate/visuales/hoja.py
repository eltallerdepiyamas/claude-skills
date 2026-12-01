#!/usr/bin/env python3
"""hoja.py — HOJA DE CONTACTO del catalogo de visuales: thumb + nombre + tags, para escoger con el cliente.

FUERA de TD, desde la carpeta de la plantilla:
    python visuales/hoja.py                          arma exports/catalogo_visuales.html con los thumb.jpg que haya
    python visuales/hoja.py "<carpeta del lab>"      antes copia las fotos del lab (visuales/fotos.py en TD) a
                                                     visuales/<nombre>/thumb.jpg (320x180)
    python visuales/hoja.py --tags LZX --solo-led    solo los que pasan el filtro (como proyecto.json -> visuales)
Un solo .html (las imagenes van adentro): se manda por correo o se abre en el celular sin internet.
"""
import base64
import html
import json
import os
import shutil
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import catalogo  # noqa: E402
from costo_gpu import buscar_lab  # noqa: E402

SALIDA = os.path.join(RAIZ, 'exports', 'catalogo_visuales.html')


def thumb(origen, destino):
    try:
        from PIL import Image
        im = Image.open(origen).convert('RGB')
        im.thumbnail((320, 180))
        im.save(destino, 'JPEG', quality=80, optimize=True)
    except ImportError:
        shutil.copyfile(origen, destino)


def traer_fotos(lab):
    n = 0
    for base, nombre in sorted(catalogo.bases_colocadas(lab).items()):
        foto = os.path.join(lab, 'control', 'hoja', '%s_b.jpg' % base)
        d = os.path.join(RAIZ, 'visuales', nombre)
        if not os.path.isdir(d):
            continue
        if not os.path.isfile(foto):
            print('  [aviso] %s (%s): no hay %s; corre visuales/fotos.py en el lab' % (nombre, base, os.path.relpath(foto, lab)))
            continue
        thumb(foto, os.path.join(d, 'thumb.jpg'))
        print('  [ok] %s <- %s' % (nombre, os.path.relpath(foto, lab)))
        n += 1
    return n


CSS = '''
:root{color-scheme:dark}
body{margin:0;background:#000;color:#f5f5f7;font:15px/1.4 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",sans-serif}
header{padding:28px 32px 8px}
h1{margin:0;font-size:28px;font-weight:700;letter-spacing:.02em}
header p{margin:4px 0 0;color:#98989d}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px;padding:20px 32px 40px}
.card{background:#1c1c1e;border-radius:14px;overflow:hidden}
.img{aspect-ratio:16/9;background:#2c2c2e;display:flex;align-items:center;justify-content:center;color:#636366}
.img img{width:100%;height:100%;object-fit:cover;display:block}
.txt{padding:12px 14px 14px}
h2{margin:0;font-size:17px;font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.num{color:#98989d;font-weight:500;margin-right:6px}
.desc{margin:4px 0 10px;color:#c7c7cc;font-size:13px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{background:#2c2c2e;border-radius:999px;padding:2px 10px;font-size:12px;color:#e5e5ea}
.mood{background:#3a2d4a}
.si{background:#1f3d2b;color:#a6f0c0}
.ms{background:#3a3220;color:#ffd98a}
'''


def tarjeta(i, v, pc):
    img = os.path.join(RAIZ, v['carpeta'], 'thumb.jpg')
    if os.path.isfile(img):
        b64 = base64.b64encode(open(img, 'rb').read()).decode()
        foto = '<img alt="" src="data:image/jpeg;base64,%s">' % b64
    else:
        foto = 'sin foto'
    chips = ['<span class="chip mood">%s</span>' % html.escape(t) for t in v.get('mood') or []]
    chips += ['<span class="chip">%s</span>' % html.escape(t) for t in v.get('tags') or []]
    if v.get('led'):
        chips.append('<span class="chip si">LED</span>')
    if v.get('audio'):
        chips.append('<span class="chip si">audio</span>')
    ms = catalogo.ms_en(v, pc)
    if ms is not None:
        chips.append('<span class="chip ms">%.1f ms GPU</span>' % ms)
    return ('<div class="card"><div class="img">%s</div><div class="txt"><h2><span class="num">%02d</span>%s</h2>'
            '<div class="desc">%s</div><div class="chips">%s</div></div></div>'
            % (foto, i, html.escape(v.get('titulo') or v['nombre']), html.escape(v.get('descripcion') or ''), ''.join(chips)))


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    argv = sys.argv[1:]
    filtro = {}
    if '--tags' in argv:
        i = argv.index('--tags')
        filtro['tags'] = argv[i + 1].split(',')
        del argv[i:i + 2]
    if '--solo-led' in argv:
        filtro['solo_led'] = True
        argv.remove('--solo-led')
    if argv:
        lab = buscar_lab(argv[0])
        print('fotos de', lab)
        traer_fotos(lab)
    pc = catalogo.compu()
    cat = catalogo.paquetes(RAIZ)
    lista = [v for v in cat.values() if catalogo.pasa(v, filtro, pc)]
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    sub = '%d visuales · %s%s' % (len(lista), time.strftime('%Y-%m-%d'),
                                  (' · filtro: ' + json.dumps(filtro, ensure_ascii=False)) if filtro else '')
    doc = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
           'initial-scale=1"><title>Catalogo de visuales</title><style>%s</style></head><body><header><h1>CATALOGO DE '
           'VISUALES</h1><p>%s</p></header><main>%s</main></body></html>'
           % (CSS, html.escape(sub), ''.join(tarjeta(i, v, pc) for i, v in enumerate(lista, 1))))
    with open(SALIDA, 'w', encoding='utf-8') as h:
        h.write(doc)
    sin = [v['nombre'] for v in lista if not os.path.isfile(os.path.join(RAIZ, v['carpeta'], 'thumb.jpg'))]
    print('[ok] %s (%d visuales)%s' % (os.path.relpath(SALIDA, RAIZ), len(lista),
                                       ('  · sin foto: ' + ', '.join(sin)) if sin else ''))


if __name__ == '__main__':
    main()
