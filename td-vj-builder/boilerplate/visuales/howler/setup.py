# setup.py del paquete visuales/howler (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_howler.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] howler: corre builders/visuales/setup_baseN_howler.py, no este setup.py (falta BASE)')
# Howler (LZX Videomancer), feedback por linea traducido a TD.
# El shader lee el cuadro anterior en sTD2DInputs[0] y muestrea linea - 1, uv.x + warp.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

CONFIG = dict(
    base=BASE,
    shader='visuales/howler/howler.glsl',
    source=None,
    feedback=True,                              # el shader lee el cuadro anterior en sTD2DInputs[0]
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.0, 0.75),    # S1 mezcla con el feedback
        ('Speed',     'u_speed',     0.0, 3.0, 1.0),     # S2 scroll de la seed
        ('Warp',      'u_warpdepth', 0.0, 0.5, 0.18),    # S3 profundidad warp
        ('Tono',      'u_tono',      0.05, 0.95, 0.5),   # S4 cruce de paleta
        ('Warpfreq',  'u_warpfreq',  0.5, 20.0, 6.0),    # S5 firma: frecuencia del warp (P1 Howler)
    ],
    signature_extras=[
        ('Decay',      'u_decay',      0.80, 1.0,  0.97),  # retencion del feedback
        ('Bandas',     'u_bands',      2.0,  12.0, 5.0),   # topogram de la seed (P3)
        ('Warpphase',  'u_warpphase',  0.0,  1.0,  0.0),   # fase del warp (P4)
        ('Seedinject', 'u_seedinject', 0.04, 0.6,  0.08),  # ancho de entrada de seed
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.18, 0.74, 0.90)),
        ('Color3', 'u_color3', (0.0,  0.0,  0.0)),
    ],
)

# INSTRUMENTO (2026-12-10): pagina Sinte, MIDI Mix, mapa que se toca y vista MIDI MIX con el motor de modulos/lzx_sinte.
# Columnas del MIDI Mix: (titulo, 3 perillas, fader, MUTE, REC ARM); mismo orden en howler_ctl.py. MASTER = Intensity.
COLS = [
    ('WARP', [('Warpfreq', 'Frecuencia'), ('Warpphase', 'Fase'), ('Warp', 'Profundidad')], ('Decay', 'Retencion'), None, 'Resetfb'),
    ('SEED', [('Bandas', 'Bandas'), ('Seedinject', 'Entrada'), ('Tono', 'Tono')], ('Speed', 'Velocidad'), None, None),
]
exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())
CONFIG['extra'] = instrumento_ligero('Howler', 'visuales/howler/howler_ctl.py', COLS)

tdvj_core.build_visual(**CONFIG)
