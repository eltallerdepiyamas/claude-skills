# setup_base19_howler_fx.py — Howler como FX: procesa lo que le llega (camara / visual) con feedback por linea.
# Variante del base2 howler (visual generativo): aqui la seed es la LUMA del video externo.
# Contrato de FX: Bypass pasa source directo. Uniforms uTime/uResolution/uEnergy.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

CONFIG = dict(
    base='base19',
    shader='shaders/efectos/howler_fx.frag',
    source=None,                          # default: base17/switch1 (camaras o lo que pase el rig)
    feedback=True,                        # necesita el cuadro anterior en sTD2DInputs[1]
    five_slots=[
        ('Mezcla',   'uMezcla',    0.0, 1.0,  0.75),
        ('Speed',    'uSpeed',     0.0, 3.0,  1.0),
        ('Warp',     'uWarpdepth', 0.0, 0.5,  0.18),
        ('Tinte',    'uTinte',     0.0, 1.0,  0.0),    # 0 color original, 1 tinta album
        ('Warpfreq', 'uWarpfreq',  0.5, 20.0, 6.0),
    ],
    signature_extras=[
        ('Decay',      'uDecay',      0.80, 1.0, 0.97),
        ('Warpphase',  'uWarpphase',  0.0,  1.0, 0.0),
        ('Seedinject', 'uSeedinject', 0.04, 0.6, 0.08),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.98, 0.42, 0.18)),
        ('Papel', 'uPapel', (0.02, 0.02, 0.04)),
    ],
)

tdvj_core.build_effect(**CONFIG)
