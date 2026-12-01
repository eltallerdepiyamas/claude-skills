# setup_base23_isf_aberracion.py — FX "Aberracion cromatica" del pack ISF de Vidvox (Chromatic Aberration.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base23').allowCooking = True

CONFIG = dict(
    base='base23',
    shader='shaders/efectos/isf_aberracion.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 4.0, 0.0, 'Velocidad'),
        ('Distorsion', 'amount', 0.0, 0.2, 0.02, 'Separacion'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'falloff', 1.0, 4.0, 2.0, 'Caida al borde'),
    ],
    signature_extras=[
        ('Balance', 'balance', -1.0, 1.0, 0.0, 'Balance rojo / azul'),
        ('Direction', 'direction_f', 0.0, 1.0, 0.0, 'Hacia adentro'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base23').store('nombre_fijo', 'Aberracion cromatica')    # nombre en la UI (si no, saldria "Isf ...")

run()
