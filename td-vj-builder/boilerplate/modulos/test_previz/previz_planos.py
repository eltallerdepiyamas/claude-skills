"""
previz_planos.py — CARGAR PLANOS: revisa la carpeta de planos del show y arma previz/escena.json con lo que haya.
Python puro (sin td). Fuera de TD:  python previz_planos.py <carpeta_planos> [pitch_mm]

Lo que se reconoce en la carpeta (y subcarpetas):
  escena.json           ya armada (a mano o por Claude desde un PDF): se usa tal cual
  .fbx .obj .dae .3ds   modelo 3D: se carga en TD; las pantallas se reconocen por nombre (LED, SCREEN, PANTALLA)
  .xml                  Advanced Output de Resolume: cada pantalla toma su pedazo de la salida (InputRect).
                        Sin modelo ni escena: las pantallas se acomodan por su OutputRect x pitch del LED
  .pdf .jpg .png        planos 2D: TD no los lee solo. Se le piden a Claude ("arma el previz con los planos"):
                        lee el plano y escribe escena.json en esta carpeta
Nunca pisa un escena.json que no hizo el (los que arma llevan "auto": true).
"""
import json
import os
import xml.etree.ElementTree as ET

MODELOS = ('.fbx', '.obj', '.dae', '.3ds', '.dxf')
PLANOS_2D = ('.pdf', '.jpg', '.jpeg', '.png', '.tif', '.tiff', '.svg')
NOMBRES_PANTALLA = ['LED', 'SCREEN', 'PANTALLA', 'PANTALLAS', 'VIDEO', 'WALL']


def escanear(carpeta):
    r = {'escena': None, 'modelos': [], 'xml': [], 'planos_2d': [], 'otros': []}
    if not carpeta or not os.path.isdir(carpeta):
        return r
    for raiz, dirs, archivos in os.walk(carpeta):
        dirs[:] = [x for x in dirs if not x.lower().endswith('.fbm') and x.lower() not in ('textures', 'texturas', 'maps')]
        for a in sorted(archivos):
            p = os.path.join(raiz, a)
            ext = os.path.splitext(a)[1].lower()
            if a.lower() == 'escena.json':
                r['escena'] = p
            elif ext in MODELOS:
                r['modelos'].append(p)
            elif ext == '.xml' and _es_resolume(p):
                r['xml'].append(p)
            elif ext in PLANOS_2D:
                r['planos_2d'].append(p)
            elif not a.startswith('.') and a.lower() != 'desktop.ini':
                r['otros'].append(p)
    return r


def _es_resolume(p):
    try:
        return any(True for _ in ET.parse(p).getroot().iter('Slice'))
    except Exception:
        return False


def _slices_salida(xml):
    """[(nombre, out_x, out_y, out_w, out_h)] en px de la salida (OutputRect) + tamano de la composicion."""
    r = ET.parse(xml).getroot()
    out = []
    for sl in r.iter('Slice'):
        nom = next((p.get('value') for p in sl.iter('Param') if p.get('name') == 'Name'), None)
        o = sl.find('OutputRect')
        if not nom or o is None:
            continue
        pts = [(float(v.get('x')), float(v.get('y'))) for v in o.findall('v')]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        out.append((nom, min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
    comp = r.find('.//CurrentCompositionTextureSize')
    W, H = (int(float(comp.get('width'))), int(float(comp.get('height')))) if comp is not None else (1920, 1080)
    return out, (W, H)


def _rel(carpeta, p):
    return os.path.relpath(p, carpeta).replace('\\', '/')


def armar(carpeta, canvas=(1920, 1080), pitch_mm=3.9, escenario_alto=1.2):
    """Escribe <carpeta>/escena.json con lo que haya (si no existe uno hecho a mano). Regresa (ruta, mensaje)."""
    s = escanear(carpeta)
    ruta = os.path.join(carpeta, 'escena.json')
    if s['escena'] and not _auto(s['escena']):
        return s['escena'], 'escena.json hecha a mano / por Claude: se usa tal cual'
    e = {'auto': True, '_nota': 'La armo CARGAR PLANOS (test_previz). Si la editas a mano, quita "auto" para que no se reescriba.',
         'proyecto': os.path.basename(os.path.dirname(os.path.abspath(carpeta))) or 'show',
         'unidad': 'm', 'canvas': list(canvas), 'pantallas': [], 'cajas': [], 'barras': []}
    partes = []
    if s['xml']:
        e['slices_xml'] = _rel(carpeta, s['xml'][0])
    if s['modelos']:
        e['modelo'] = {'archivo': _rel(carpeta, s['modelos'][0]), 'escala': 'auto', 'pantallas': NOMBRES_PANTALLA}
        partes.append('modelo %s' % os.path.basename(s['modelos'][0]))
        e['piso'] = True
    elif s['xml']:
        sl, (W, H) = _slices_salida(s['xml'][0])
        k = float(pitch_mm) / 1000.0
        if sl:
            x0 = min(a[1] for a in sl)
            x1 = max(a[1] + a[3] for a in sl)
            y1 = max(a[2] + a[4] for a in sl)
            cx = (x0 + x1) / 2.0
            base = escenario_alto + 1.0
            for nom, x, y, w, h in sl:
                e['pantallas'].append({'nombre': nom, 'slice': nom,
                                       'centro': [round((x + w / 2 - cx) * k, 3), round(base + (y1 - y - h / 2) * k, 3), -6.0],
                                       'ancho': round(w * k, 3), 'alto': round(h * k, 3)})
            ancho = (x1 - x0) * k
            e['cajas'].append({'nombre': 'escenario', 'min': [round(-ancho / 2 - 3, 2), 0, -9], 'max': [round(ancho / 2 + 3, 2), escenario_alto, 0],
                               'tipo': 'deck'})
            partes.append('%d pantallas del XML (OutputRect x pitch %.1f mm, %.1f m de ancho)' % (len(sl), pitch_mm, ancho))
    else:
        if s['planos_2d']:
            return None, ('hay %d planos en PDF / imagen (%s): TD no los lee solo. Pidele a Claude "arma el previz con los planos" '
                          'y deja escena.json en esta carpeta' % (len(s['planos_2d']),
                                                                 ', '.join(os.path.basename(p) for p in s['planos_2d'][:3])))
        return None, 'la carpeta de planos esta vacia: se queda el escenario de fabrica'
    e['publico'] = {'personas': 400, 'manos': 0.12}
    if s['planos_2d']:
        e['planos_2d'] = [_rel(carpeta, p) for p in s['planos_2d']]
        partes.append('%d planos 2D sin usar (Claude los puede leer para afinar)' % len(s['planos_2d']))
    json.dump(e, open(ruta, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    return ruta, 'escena.json armada: ' + ' · '.join(partes)


def _auto(ruta):
    try:
        return bool(json.load(open(ruta, encoding='utf-8')).get('auto'))
    except Exception:
        return False


if __name__ == '__main__':
    import sys
    c = sys.argv[1]
    print(json.dumps(escanear(c), indent=1, ensure_ascii=False))
    print(armar(c, pitch_mm=float(sys.argv[2]) if len(sys.argv) > 2 else 3.9))
