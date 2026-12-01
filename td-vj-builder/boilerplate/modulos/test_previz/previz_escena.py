"""
previz_escena.py — PREVIZ desde los PLANOS del proyecto: lee previz/escena.json (lo que se saca de los planos de
produccion: PDF / imagen / modelo 3D / XML de Resolume) y da las mismas funciones que previz_geo.py.
Python puro (sin td): se puede probar fuera de TD con  python previz_escena.py <escena.json>

Ejes TD: Y arriba · X derecha · Z hacia el publico. Metros (o "unidad": "cm" / "mm").

escena.json (todo opcional menos pantallas; ver LEEME.md):
{
  "proyecto": "Ed Maverick · Auditorio",
  "fuente": "Screens iso.pdf (produccion, 2026-06-13)",
  "unidad": "m",
  "canvas": [1920, 1080],                 # salida del show en px (default: la resolucion del show)
  "slices_xml": "ASSETS/advanced.xml",    # XML de Advanced Output de Resolume: "slice" de cada pantalla
  "pantallas": [
    {"nombre": "Central", "centro": [0, 4.5, -6], "ancho": 12, "alto": 6.75, "giro": [0, 0, 0],
     "canvas": [0, 0, 1920, 1080]}        # x, y, w, h en px (arriba-izquierda, como Resolume) · o "slice": "Slice 1"
  ],
  "cajas":  [{"nombre": "escenario", "min": [-9, 0, -8], "max": [9, 1.2, 0], "tipo": "deck"}],   # deck = brilla y refleja
  "barras": [{"de": [-7, 0, -6.5], "a": [-7, 9, -6.5], "grueso": 0.3}],                         # truss, andamio, torres
  "publico": {"zona": [-14, 2.5, 14, 22], "personas": 400, "manos": 0.12},
  "vistas":  {"frente": {"ojo": [0, 1.7, 18], "mira": [0, 4.5, -6]}},
  "modelo":  {"archivo": "planos/venue.fbx", "escala": 0.01, "pantallas": ["LED", "SCREEN", "PANTALLA"]},
  "piso": true
}
"""
import json
import math
import os
import random
import xml.etree.ElementTree as ET

import previz_geo as G

_CACHE = {}
ESCALA = {'m': 1.0, 'cm': 0.01, 'mm': 0.001, 'ft': 0.3048, 'in': 0.0254}


# ---------- leer ----------

def cargar(ruta):
    """escena.json -> dict (cacheado por fecha del archivo)."""
    st = os.stat(ruta)
    t = (st.st_mtime_ns, st.st_size)
    c = _CACHE.get(ruta)
    if c and c[0] == t:
        return c[1]
    e = json.load(open(ruta, encoding='utf-8'))
    e['_carpeta'] = os.path.dirname(os.path.abspath(ruta))
    _CACHE[ruta] = (t, e)
    return e


def _ruta(e, r):
    if not r:
        return ''
    return r if os.path.isabs(r) else os.path.normpath(os.path.join(e['_carpeta'], r))


def _k(e):
    return ESCALA.get(str(e.get('unidad', 'm')).lower(), 1.0)


def _v(e, p):
    k = _k(e)
    return tuple(float(a) * k for a in p)


def slices(ruta_xml):
    """XML de Advanced Output de Resolume -> ({nombre: (x, y, w, h) en px de la composicion}, (W, H))."""
    r = ET.parse(ruta_xml).getroot()
    comp = r.find('.//CurrentCompositionTextureSize')
    W, H = (float(comp.get('width')), float(comp.get('height'))) if comp is not None else (1920.0, 1080.0)
    out = {}
    for sl in r.iter('Slice'):
        nom = next((p.get('value') for p in sl.iter('Param') if p.get('name') == 'Name'), None)
        rect = sl.find('InputRect')
        if not nom or rect is None:
            continue
        pts = [(float(v.get('x')), float(v.get('y'))) for v in rect.findall('v')]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        out[nom] = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    return out, (W, H)


def _escena(d):
    ruta = d.get('escena')
    if not ruta or not os.path.exists(ruta):
        raise IOError('no existe la escena: %s' % ruta)
    return cargar(ruta)


# ---------- geometria ----------

def _giro(p, g):
    """Gira p (x, y, z) por g = [rx, ry, rz] grados: primero Z, luego X (inclinar), luego Y (voltear)."""
    x, y, z = p
    rx, ry, rz = [math.radians(float(a)) for a in (list(g) + [0, 0, 0])[:3]]
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    return (x, y, z)


def _canvas(e, d):
    c = e.get('canvas') or [d.get('canvas_w') or 1920, d.get('canvas_h') or 1080]
    return float(c[0]), float(c[1])


def _region(e, d, p):
    """(u0, v0, u1, v1) de la pantalla en la salida del show."""
    W, H = _canvas(e, d)
    if p.get('slice'):
        xml = _ruta(e, e.get('slices_xml', ''))
        if xml and os.path.exists(xml):
            tabla, (cw, ch) = slices(xml)
            if p['slice'] in tabla:
                x, y, w, h = tabla[p['slice']]
                W, H = cw, ch
                return (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)
    if p.get('canvas'):
        x, y, w, h = p['canvas']
        return (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)
    # sin canvas ni slice: la salida completa SIN deformar (recorte al centro con la proporcion de la pantalla)
    rp, rc = float(p['ancho']) / float(p['alto']), W / H
    if rp < rc:
        f = rp / rc
        return (0.5 - f / 2, 0.0, 0.5 + f / 2, 1.0)
    f = rc / rp
    return (0.0, 0.5 - f / 2, 1.0, 0.5 + f / 2)


def _esquinas(e, p, prof=0.0):
    k = _k(e)
    cx, cy, cz = _v(e, p['centro'])
    w, h = float(p['ancho']) * k / 2, float(p['alto']) * k / 2
    g = p.get('giro', [0, 0, 0])
    loc = [(-w, -h, prof), (w, -h, prof), (w, h, prof), (-w, h, prof)]
    return [tuple(a + b for a, b in zip(_giro(q, g), (cx, cy, cz))) for q in loc]


def _usadas(e, d):
    """Pantallas que se usan: 'usar': false en el json las quita; d['usar'] = [1, 3] (numeros de izquierda a derecha)."""
    ps = [p for p in e.get('pantallas', []) if p.get('usar', True)]
    if d.get('usar'):
        ps = [p for i, p in enumerate(ps, 1) if i in d['usar']]
    return ps


def pantallas(d):
    e = _escena(d)
    q = []
    for p in _usadas(e, d):
        u0, v0, u1, v1 = _region(e, d, p)
        q.append((tuple(_esquinas(e, p)), ((u0, v0), (u1, v0), (u1, v1), (u0, v1))))
    return q


def marco(d):
    """Caja negra detras de cada pantalla (de lado se ve solida) + barras (truss, andamio)."""
    e = _escena(d)
    q = []
    for p in _usadas(e, d):
        a = _esquinas(e, p, -0.02)
        b = _esquinas(e, p, -0.18)
        for i in range(4):
            j = (i + 1) % 4
            q.append(((a[i], b[i], b[j], a[j]), None))
        q.append(((b[1], b[0], b[3], b[2]), None))
    for br in e.get('barras', []):
        q += G._prisma(_v(e, br['de']), _v(e, br['a']), float(br.get('grueso', 0.3)) * _k(e) / 2)
    return q


def _cajas(d, deck):
    e = _escena(d)
    q = []
    for c in e.get('cajas', []):
        (x0, y0, z0), (x1, y1, z1) = _v(e, c['min']), _v(e, c['max'])
        if c.get('tipo') == 'deck':
            if deck:
                q.append(((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)))
                q[-1] = (q[-1], None)
            else:
                q += G._caja(x0, x1, y0, y1 - 0.005, z0, z1, sin=('arriba', 'abajo'))
        elif not deck:
            q += G._caja(x0, x1, y0, y1, z0, z1)
    return q


def estructura(d):
    return _cajas(d, False)


def deck(d):
    return _cajas(d, True)


def altura_deck(d):
    e = _escena(d)
    ys = [_v(e, c['max'])[1] for c in e.get('cajas', []) if c.get('tipo') == 'deck']
    return max(ys) if ys else 0.0


def _caja_total(d):
    e = _escena(d)
    pts = [v for p in _usadas(e, d) for v in _esquinas(e, p)]
    for c in e.get('cajas', []):
        pts += [_v(e, c['min']), _v(e, c['max'])]
    if not pts:
        return (-5, 0, -8), (5, 6, 0)
    return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))


def piso(d):
    e = _escena(d)
    if e.get('piso', True) is False:
        return []
    lo, hi = _caja_total(d)
    zf = lo[2] - 1.0
    return [((( -90.0, 0.0, 90.0), (90.0, 0.0, 90.0), (90.0, 0.0, zf), (-90.0, 0.0, zf)), None),
            (((-90.0, 0.0, zf), (90.0, 0.0, zf), (90.0, 40.0, zf), (-90.0, 40.0, zf)), None)]


def publico(d):
    e = _escena(d)
    pb = e.get('publico') or {}
    n = int(pb.get('personas', d.get('publico', 300)))
    if n <= 0:
        return []
    lo, hi = _caja_total(d)
    zona = pb.get('zona')
    if zona:
        x0, z0, x1, z1 = [float(a) * _k(e) for a in zona]
    else:
        x0, x1, z0 = lo[0] - 2, hi[0] + 2, hi[2] + 2.5
        z1 = z0 + 14
    z1 = min(z1, vistas(d)['frente'][0][2] - 6.0)          # nadie pegado a la camara de frente
    manos = float(pb.get('manos', d.get('manos', 0.12)))
    rnd = random.Random(int(d.get('semilla', 7)))
    huecos = [(o[0], o[2]) for o, m in [vistas(d)['frente']]] + ([tuple(d['hueco'])] if d.get('hueco') else [])
    q = []
    area = max(1.0, (x1 - x0) * (z1 - z0))
    paso = math.sqrt(area / n)
    z = z0
    puestos = 0
    while z < z1 and puestos < n:
        x = x0 + rnd.random() * paso * 0.5
        while x < x1 and puestos < n:
            if not any((x - hx) ** 2 + (z - hz) ** 2 < 2.6 ** 2 for hx, hz in huecos):
                q += G._persona(x + rnd.uniform(-0.12, 0.12) * paso, z + rnd.uniform(-0.2, 0.2) * paso,
                                rnd.uniform(0.92, 1.08), rnd.uniform(-0.35, 0.35), rnd.random() < manos, rnd)
                puestos += 1
            x += paso * rnd.uniform(0.8, 1.2)
        z += paso * rnd.uniform(0.85, 1.15)
    return q


def mira(d):
    e = _escena(d)
    ps = _usadas(e, d)
    if not ps:
        lo, hi = _caja_total(d)
        return tuple((a + b) / 2 for a, b in zip(lo, hi))
    pts = [_v(e, p['centro']) for p in ps]
    return tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))


def vistas(d):
    e = _escena(d)
    lo, hi = _caja_total(d)
    m = mira(d)
    ancho = max(4.0, hi[0] - lo[0])
    lejos = max(18.0, ancho * 1.5)
    zf = hi[2]
    v = {
        'frente': ((m[0], 1.7, zf + lejos), m),
        'foh':    ((m[0], 4.0, zf + lejos * 1.6), m),
        'iso':    ((m[0] + ancho * 1.1, 7.5, zf + lejos * 0.9), (m[0], m[1] * 0.7, m[2] + 2.0)),
        'dron':   ((m[0], max(15.0, hi[1] * 2), zf + lejos * 1.3), (m[0], m[1] * 0.4, m[2] + 4.0)),
        'lado':   ((hi[0] + 6.0, 2.2, zf + 3.0), (m[0], m[1], m[2] + 1.0)),
    }
    for nombre, c in (e.get('vistas') or {}).items():
        v[nombre] = (_v(e, c['ojo']), _v(e, c.get('mira', m)) if c.get('mira') else m)
    return v


def resumen(ruta):
    """Para revisar el json fuera de TD: pantallas con su medida y su pedazo de la salida."""
    d = {'escena': ruta}
    e = _escena(d)
    lineas = ['%s  ·  %d pantallas · %d cajas · %d barras%s' % (
        e.get('proyecto', os.path.basename(ruta)), len(e.get('pantallas', [])), len(e.get('cajas', [])),
        len(e.get('barras', [])), ' · modelo ' + e['modelo']['archivo'] if e.get('modelo') else '')]
    W, H = _canvas(e, d)
    for p in e.get('pantallas', []):
        u0, v0, u1, v1 = _region(e, d, p)
        lineas.append('  %-18s %5.2f x %5.2f m  centro %s  ->  salida x %d-%d%% y %d-%d%%%s' % (
            p.get('nombre', '?'), float(p['ancho']) * _k(e), float(p['alto']) * _k(e), _v(e, p['centro']),
            u0 * 100, u1 * 100, (1 - v1) * 100, (1 - v0) * 100, '  (slice %s)' % p['slice'] if p.get('slice') else ''))
    return '\n'.join(lineas)


if __name__ == '__main__':
    import sys
    print(resumen(sys.argv[1]))
    d = {'escena': sys.argv[1]}
    for f in ('pantallas', 'marco', 'estructura', 'deck', 'piso', 'publico'):
        print('  %-10s %d quads' % (f, len(globals()[f](d))))
