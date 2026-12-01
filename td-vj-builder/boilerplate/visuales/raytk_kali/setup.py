# setup.py del paquete visuales/raytk_kali (catalogo de visuales, visuales/LEEME.md). Issue #16.
# No se corre solo: lo corre builders/visuales/setup_baseN_raytk_kali.py (lo escribe visuales/colocar.py) con BASE='baseN'.
# RAYTK KALI: fractal 3D (kaliGeneratorSdf) con torsion y giro, renderizado por RayTK (t3kt/raytk, CC BY 4.0: dar
# credito). Necesita RayTK cargado en /raytk: este setup lo carga del .tox (RAYTK_TOX) si no esta.
#   base: raytk (COMP, red de RayTK: forma -> giro -> rotar -> escala -> render) -> src_in -> glsl1 (paleta, intensidad, audio) -> out1
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] raytk_kali: corre builders/visuales/setup_baseN_raytk_kali.py, no este setup.py (falta BASE)')
import os, sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

# RayTK 0.41 = la version de TD 2023.11600 (la 0.46 pide TD 2025). Se busca junto a _recursos_td o en D:/td_ia.
TOX = 'RayTK-0.41.tox'


def raytk():
    r = op('/raytk')
    if r is not None:
        return r
    cand = []
    d = project.folder
    for _ in range(4):
        cand.append(os.path.join(d, '_recursos_td', 'raytk', TOX))
        d = os.path.dirname(d)
    cand.append('D:/td_ia/raytk/' + TOX)
    for c in cand:
        if os.path.exists(c):
            r = op('/').loadTox(c.replace(chr(92), '/'))
            r.name = 'raytk'
            r.nodeX, r.nodeY = 0, -400
            tdvj_core.log('RayTK cargado de %s' % c)
            return r
    raise SystemExit('[alto] raytk_kali: no encuentro %s (_recursos_td/raytk o D:/td_ia/raytk)' % TOX)


L = raytk().op('operators')

CONFIG = dict(
    base=BASE,
    shader='visuales/raytk_kali/raytk_kali.glsl',
    source=op('/project2/' + BASE).path + '/raytk/render/color_out',
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5, 1.0),     # S1 exposicion
        ('Speed',     'u_speed',     0.0, 0.06, 0.015),  # S2 vueltas por segundo (tope 0.06: mas rapido marea, pedido del usuario)
        ('Twist',     'u_twist',     0.0, 1.0, 0.25),    # S3 torsion
        ('Tono',      'u_tono',      0.0, 1.0, 0.8),     # S4 0 = material de RayTK, 1 = la paleta
        ('Angulo',    'u_angulo',    0.0, 1.0, 0.0),     # S5 firma: angulo del fractal (cambia la forma entera)
    ],
    signature_extras=[
        ('Escala', 'u_escala', 0.2, 1.5, 1.0),           # tamano del fractal: chico = textura fina, grande = piezas
        ('Pasos',  'u_pasos',  1.0, 8.0, 4.0),           # vueltas del fractal: pocos = formas simples, muchos = detalle
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.10, 0.05, 0.25)),
        ('Color2', 'u_color2', (0.98, 0.55, 0.25)),
    ],
)

comp = tdvj_core.build_visual(**CONFIG)

# red de RayTK: SIN el tag de tdvj_core y se REUSA si ya esta. Borrarla y rehacerla en cada build dejaba a RayTK
# con cientos de llamadas pendientes a nodos borrados (TD bajo a 0.5 fps un momento, 2026-12-01).
R = comp.op('raytk') or comp.create(baseCOMP, 'raytk')
if tdvj_core.TAG in R.tags:
    R.tags.remove(tdvj_core.TAG)
R.nodeX, R.nodeY = -600, 0


def nodo(nombre, crear):
    return R.op(nombre) or crear(nombre)


vel = nodo('vel', lambda n: R.create(constantCHOP, n))
vel.par.name0 = 'v'
vel.par.value0.expr = 'parent(2).par.Speed'
fase = nodo('fase', lambda n: R.create(speedCHOP, n))
fase.inputConnectors[0].connect(vel)
forma = nodo('forma', lambda n: R.copy(L.op('sdf/kaliGeneratorSdf'), name=n))
giro = nodo('giro', lambda n: R.copy(L.op('filter/twist'), name=n))
rotar = nodo('rotar', lambda n: R.copy(L.op('filter/rotate'), name=n))
escala = nodo('escala', lambda n: R.copy(L.op('filter/scale'), name=n))
render = nodo('render', lambda n: R.copy(L.op('output/raymarchRender3D'), name=n))
forma.outputConnectors[0].connect(giro.inputConnectors[0])
giro.outputConnectors[0].connect(rotar.inputConnectors[0])
rotar.outputConnectors[0].connect(escala.inputConnectors[0])
escala.outputConnectors[0].connect(render.inputConnectors[0])
escala.par.Uniformscale.expr = 'parent(2).par.Escala'
for i, o in enumerate((vel, fase, forma, giro, rotar, escala, render)):
    o.nodeX, o.nodeY = i * 200, 0
forma.par.Fractalangle.expr = 'parent(2).par.Angulo * 90'
forma.par.Steps.expr = 'int(parent(2).par.Pasos)'
giro.par.Amount.expr = 'parent(2).par.Twist'
rotar.par.Rotatemode = 'axis'
rotar.par.Axisx, rotar.par.Axisy, rotar.par.Axisz = 0.2, 1.0, 0.1
rotar.par.Rotate.expr = "op('fase')['v'] * 360"
render.par.Resx.expr = 'parent(2).par.Resw'
render.par.Resy.expr = 'parent(2).par.Resh'
render.par.Format = 'rgba16float'
tdvj_core.log('%s: RayTK conectado (forma -> giro -> rotar -> escala -> render)' % comp.path)
