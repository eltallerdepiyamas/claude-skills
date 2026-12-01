"""
previz_geo.py — geometria del PREVIZ de fabrica: escenario + pantalla LED + estructura + publico en silueta.
Python puro (sin td): lo usa modulos/test_previz (Script SOPs de /project1/previz) y se puede revisar fuera de TD.
Idea tomada del previz de Corona x Future x Ultra (booth_geo.py + setup_previz.py, 2026-10).

Ejes TD: Y arriba · X derecha · Z hacia el publico (frente del escenario = Z 0). Unidades: metros.

Un show con otra geometria (booth, varias pantallas, columnas, techo) pone su propio archivo en
proyecto.json -> previz.geo (ruta dentro de la carpeta del show) con las MISMAS funciones; las que no tenga
salen de aqui. Cada funcion recibe d (medidas de la pagina Escenario) y regresa una lista de quads:
    [((p0, p1, p2, p3), (uv0, uv1, uv2, uv3) o None), ...]   p = (x, y, z), uv = (u, v) de la salida del show
Funciones: pantallas · marco · estructura · deck · piso · publico · mira (punto al que ve la camara).
"""
import math
import random


# ---------- medidas ----------

def medidas(d):
    """Completa d con lo que se calcula: alto de la pantalla (por su relacion px), centro, etc."""
    d = dict(d)
    ancho = float(d.get('ancho', 10.0))
    pw, ph = float(d.get('pantalla_w', 1920) or 1920), float(d.get('pantalla_h', 1080) or 1080)
    d['ancho'] = ancho
    d['alto'] = ancho * ph / pw
    d.setdefault('elevacion', 1.0)
    d.setdefault('esc_alto', 1.2)
    d.setdefault('esc_prof', 8.0)
    d.setdefault('publico', 350)
    d.setdefault('manos', 0.12)
    d.setdefault('semilla', 7)
    d['z_pantalla'] = -float(d['esc_prof']) + 0.9
    d['y_pantalla'] = float(d['esc_alto']) + float(d['elevacion'])          # orilla de abajo
    d['esc_ancho'] = max(ancho * 1.5, ancho + 6.0)
    return d


def mira(d):
    d = medidas(d)
    return (0.0, d['y_pantalla'] + d['alto'] * 0.5, d['z_pantalla'])


# ---------- piezas ----------

def _quad(a, b, c, e, uv=None):
    return ((a, b, c, e), uv)


def _caja(x0, x1, y0, y1, z0, z1, sin=()):
    """Caja como 6 quads hacia afuera; sin = caras que no van ('arriba', 'abajo', 'frente', 'atras', 'izq', 'der')."""
    q = []
    caras = {
        'frente': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        'atras':  ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),
        'izq':    ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
        'der':    ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),
        'arriba': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)),
        'abajo':  ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
    }
    for k, v in caras.items():
        if k not in sin:
            q.append((v, None))
    return q


def _prisma(a, b, r):
    """Barra de seccion cuadrada (lado 2r) de a a b."""
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d)) or 1.0
    d = [c / n for c in d]
    up = (0.0, 1.0, 0.0) if abs(d[1]) < 0.9 else (1.0, 0.0, 0.0)
    s = [d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0]]
    m = math.sqrt(sum(c * c for c in s)) or 1.0
    s = [c / m * r for c in s]
    t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]
    offs = [(s[i] + t[i], -s[i] + t[i], -s[i] - t[i], s[i] - t[i]) for i in range(3)]
    ring = lambda p: [tuple(p[i] + offs[i][k] for i in range(3)) for k in range(4)]
    ra, rb = ring(a), ring(b)
    return [((ra[k], ra[(k + 1) % 4], rb[(k + 1) % 4], rb[k]), None) for k in range(4)]


def _esfera(cx, cy, cz, r, nu=8, nv=5):
    q = []
    for j in range(nv):
        v0, v1 = math.pi * j / nv - math.pi / 2, math.pi * (j + 1) / nv - math.pi / 2
        for i in range(nu):
            u0, u1 = 2 * math.pi * i / nu, 2 * math.pi * (i + 1) / nu
            p = lambda u, v: (cx + r * math.cos(v) * math.cos(u), cy + r * math.sin(v), cz + r * math.cos(v) * math.sin(u))
            q.append(((p(u0, v0), p(u1, v0), p(u1, v1), p(u0, v1)), None))
    return q


# ---------- funciones que usa el modulo ----------

def pantallas(d):
    """La pantalla LED: la salida del show completa (uv 0-1)."""
    d = medidas(d)
    a, h, y0, z = d['ancho'], d['alto'], d['y_pantalla'], d['z_pantalla']
    return [_quad((-a / 2, y0, z), (a / 2, y0, z), (a / 2, y0 + h, z), (-a / 2, y0 + h, z),
                  ((0, 0), (1, 0), (1, 1), (0, 1)))]


def marco(d):
    """Caja de la pantalla (de lado se ve solida) + torres y truss que la cuelgan."""
    d = medidas(d)
    a, h, y0, z = d['ancho'], d['alto'], d['y_pantalla'], d['z_pantalla']
    q = _caja(-a / 2 - 0.06, a / 2 + 0.06, y0 - 0.06, y0 + h + 0.06, z - 0.25, z - 0.01, sin=('frente',))
    top = y0 + h + 0.9
    xs = a / 2 + 0.6
    for sx in (-1, 1):
        x = sx * xs
        for dx in (-0.2, 0.2):
            for dz in (-0.2, 0.2):
                q += _prisma((x + dx, d['esc_alto'], z - 0.1 + dz), (x + dx, top, z - 0.1 + dz), 0.025)
        # travesanos de la torre
        y = d['esc_alto'] + 0.5
        while y < top:
            q += _prisma((x - 0.2, y, z - 0.3), (x + 0.2, y, z - 0.3), 0.015)
            q += _prisma((x - 0.2, y, z + 0.1), (x + 0.2, y, z + 0.1), 0.015)
            y += 0.6
    for dy in (0.0, 0.4):
        for dz in (-0.3, 0.1):
            q += _prisma((-xs - 0.2, top - dy, z + dz), (xs + 0.2, top - dy, z + dz), 0.025)
    return q


def estructura(d):
    """Cuerpo del escenario (sin tapa: la tapa es el deck brillante)."""
    d = medidas(d)
    w, hh, p = d['esc_ancho'], d['esc_alto'], d['esc_prof']
    q = _caja(-w / 2, w / 2, 0.0, hh - 0.005, -p, 0.0, sin=('arriba', 'abajo'))
    # barricada frente al publico
    zb = 1.6
    for x0 in range(int(-w / 2), int(w / 2), 2):
        q += _caja(x0 + 0.05, x0 + 1.95, 0.0, 1.1, zb, zb + 0.08)
    return q


def deck(d):
    d = medidas(d)
    w, hh, p = d['esc_ancho'], d['esc_alto'], d['esc_prof']
    return [_quad((-w / 2, hh, 0.0), (w / 2, hh, 0.0), (w / 2, hh, -p), (-w / 2, hh, -p))]


def piso(d):
    """Piso del publico y muro negro detras del escenario (el fondo no se ve iluminado)."""
    d = medidas(d)
    zf = -float(d['esc_prof']) - 1.0
    return [_quad((-70.0, 0.0, 70.0), (70.0, 0.0, 70.0), (70.0, 0.0, zf), (-70.0, 0.0, zf)),
            _quad((-70.0, 0.0, zf), (70.0, 0.0, zf), (70.0, 30.0, zf), (-70.0, 30.0, zf))]


def _persona(x, z, s, ry, manos, rnd):
    q = []
    c, si = math.cos(ry), math.sin(ry)

    def T(p):
        px, py, pz = p
        return (x + (px * c - pz * si) * s, py * s, z + (px * si + pz * c) * s)

    def caja(x0, x1, y0, y1, z0, z1, x0b=None, x1b=None):
        # caja con la parte de arriba mas ancha (hombros)
        x0b = x0 if x0b is None else x0b
        x1b = x1 if x1b is None else x1b
        b = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
        t = [(x0b, y1, z0), (x1b, y1, z0), (x1b, y1, z1), (x0b, y1, z1)]
        b, t = [T(p) for p in b], [T(p) for p in t]
        out = []
        for k in range(4):
            j = (k + 1) % 4
            out.append(((b[k], b[j], t[j], t[k]), None))
        out.append(((t[0], t[1], t[2], t[3]), None))
        return out

    q += caja(-0.17, 0.17, 0.0, 0.92, -0.1, 0.1)                        # piernas
    q += caja(-0.17, 0.17, 0.92, 1.45, -0.12, 0.12, -0.23, 0.23)        # torso -> hombros
    q += caja(-0.05, 0.05, 1.45, 1.55, -0.05, 0.05)                      # cuello
    hx, hy, hz = T((0.0, 1.66, 0.0))
    q += _esfera(hx, hy, hz, 0.115 * s, 10, 6)
    if manos:
        for sx in (-1, 1):
            a = T((sx * 0.2, 1.42, 0.0))
            b = T((sx * (0.26 + rnd.random() * 0.12), 2.05 + rnd.random() * 0.12, 0.05))
            q += _prisma(a, b, 0.028 * s)
            q += _esfera(b[0], b[1] + 0.04 * s, b[2], 0.05 * s, 5, 3)          # mano
    return q


def publico(d):
    """Gente en silueta frente al escenario, filas que se abren hacia atras."""
    d = medidas(d)
    n = int(d['publico'])
    rnd = random.Random(int(d['semilla']))
    q = []
    fila, z, puestos = 0, 2.4, 0
    fr = vistas(d)['frente'][0]
    huecos = [(fr[0], fr[2])] + ([tuple(d['hueco'])] if d.get('hueco') else [])
    while puestos < n:
        media = d['esc_ancho'] / 2 + 1.0 + fila * 0.45
        x = -media + rnd.random() * 0.4
        while x < media and puestos < n:
            if any((x - hx) ** 2 + (z - hz) ** 2 < 2.6 ** 2 for hx, hz in huecos):   # nadie pegado a la camara
                x += 0.7
                continue
            q += _persona(x + rnd.uniform(-0.12, 0.12), z + rnd.uniform(-0.18, 0.18), rnd.uniform(0.92, 1.08),
                          rnd.uniform(-0.35, 0.35), rnd.random() < float(d['manos']), rnd)
            puestos += 1
            x += rnd.uniform(0.55, 0.85)
        fila += 1
        z += rnd.uniform(0.6, 0.8)
    return q


# ---------- camara ----------

def vistas(d):
    """Vistas fijas: nombre -> (ojo, mira). La orbita y 'publico' se calculan en el modulo."""
    d = medidas(d)
    m = mira(d)
    zs = d['z_pantalla']
    lejos = max(18.0, d['ancho'] * 1.9)
    return {
        'frente': ((0.0, 1.7, zs + lejos), m),
        'foh':    ((0.0, 4.0, zs + lejos * 1.6), m),
        'iso':    ((d['ancho'] * 1.4, 7.5, zs + lejos * 0.9), (m[0], m[1] * 0.7, m[2] + 2.0)),
        'dron':   ((0.0, 15.0, zs + lejos * 1.3), (m[0], m[1] * 0.4, m[2] + 4.0)),
        'lado':   ((d['esc_ancho'] / 2 + 5.0, 2.2, 3.0), (m[0], m[1], m[2] + 1.0)),
    }
