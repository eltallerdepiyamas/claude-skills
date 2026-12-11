# setup.py del paquete visuales/estela_cuerpo (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_estela_cuerpo.py (lo escribe visuales/colocar.py) con BASE='baseN'.
# ESTELA DEL CUERPO: el artista pinta con luz (manos / pies / todo el cuerpo) con la POSE de la IA. Necesita el modulo
# ia_pose instalado (sin el, la base queda con un fondo suave de la paleta). La base lleva el tag usa_ia_pose: en Modo
# Automatico la IA de pose trabaja mientras este visual esta al aire.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] estela_cuerpo: corre builders/visuales/setup_baseN_estela_cuerpo.py, no este setup.py (falta BASE)')
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

POSE = '/project2/ia_pose'


def extra(comp):
    listo = "op('%s/ia_lib').module.listo()" % POSE if op(POSE) is not None else '0'
    return [('u_pose', [listo])]


CONFIG = dict(
    base=BASE,
    shader='visuales/estela_cuerpo/estela_cuerpo.glsl',
    source=POSE + '/out1',                      # los 17 puntos -> sTD2DInputs[0]
    feedback=True,                              # el cuadro anterior -> sTD2DInputs[1]
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5, 1.0),     # S1 brillo de los trazos
        ('Speed',     'u_speed',     0.0, 1.0, 0.3),     # S2 remolinos
        ('Remolino',  'u_remolino',  0.0, 1.0, 0.4),     # S3 cuanto arrastran la estela
        ('Tono',      'u_tono',      0.0, 1.0, 0.3),     # S4 cruce de paleta
        ('Estela',    'u_estela',    0.0, 1.0, 0.7),     # S5 firma: largo de la estela
    ],
    signature_extras=[
        ('Grosor', 'u_grosor', 0.0, 1.0, 0.5, 'Grosor del pincel'),
        ('Pinta',  'u_pinta',  'menu', ['Las manos', 'Manos y pies', 'Todo el cuerpo'], 1, 'Que pinta'),
        ('Huesos', 'u_huesos', 0.0, 1.0, 0.0, 'Esqueleto (deja estela de lineas)'),
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.35, 0.60)),
        ('Color2', 'u_color2', (0.20, 0.80, 0.95)),
        ('Color3', 'u_color3', (0.06, 0.03, 0.12)),
    ],
    extra=extra,
)

comp = tdvj_core.build_visual(**CONFIG)
comp.tags.add('usa_ia_pose')
if op(POSE) is None:
    tdvj_core.warn('%s: ia_pose no esta instalado: la estela no tiene cuerpo (instalar modulos/ia_pose)' % comp.path)
