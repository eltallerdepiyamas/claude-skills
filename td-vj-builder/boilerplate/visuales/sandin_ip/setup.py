# setup.py del paquete visuales/sandin_ip (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_sandin_ip.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] sandin_ip: corre builders/visuales/setup_baseN_sandin_ip.py, no este setup.py (falta BASE)')
# Sandin Image Processor (Dan Sandin, 1973).
# Patch "video arte 70s": rampa radial + osc FM + wavefolder + colorizer por bandas estilo Jones/Sandin.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

CONFIG = dict(
    base=BASE,
    shader='visuales/sandin_ip/sandin_ip.glsl',
    source=None,
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5,  0.9),    # S1 gain
        ('Speed',     'u_speed',     0.0, 3.0,  1.0),    # S2 scroll de la rampa
        ('Fold',      'u_fold',      0.0, 6.0,  2.0),    # S3 wavefolder (Stairs)
        ('Tono',      'u_tono',      0.05, 0.95, 0.5),   # S4 cruce de paleta
        ('Bandas',    'u_bandas',    2.0, 8.0,  5.0),    # S5 firma: bandas del colorizer
    ],
    signature_extras=[
        ('Softness',  'u_softness',  0.005, 0.2, 0.03),  # suavidad del keyer
        ('Rotspeed',  'u_rotspeed',  -1.0,  1.0, 0.2),   # rotacion del campo
        ('Warp',      'u_warp',      0.0,   1.0, 0.3),   # warp no lineal
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.95, 0.10, 0.70)),
        ('Color3', 'u_color3', (0.0,  0.0,  0.0)),
    ],
)

# INSTRUMENTO (2026-12-10): pagina Sinte, MIDI Mix, mapa que se toca y vista MIDI MIX con el motor de modulos/lzx_sinte.
# Columnas del MIDI Mix: (titulo, 3 perillas, fader, MUTE, REC ARM); mismo orden en sandin_ip_ctl.py. MASTER = Intensity.
COLS = [
    ('CAMPO', [('Fold', 'Fold'), ('Warp', 'Warp'), ('Rotspeed', 'Giro')], ('Speed', 'Velocidad'), None, None),
    ('COLORIZER', [('Bandas', 'Bandas'), ('Softness', 'Suavidad'), ('Tono', 'Tono')], None, None, None),
]
exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())
CONFIG['extra'] = instrumento_ligero('Sandin IP', 'visuales/sandin_ip/sandin_ip_ctl.py', COLS)

tdvj_core.build_visual(**CONFIG)
