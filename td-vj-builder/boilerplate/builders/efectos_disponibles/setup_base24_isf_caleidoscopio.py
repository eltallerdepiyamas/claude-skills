# setup_base24_isf_caleidoscopio.py — FX "Caleidoscopio" del pack ISF de Vidvox (Kaleidoscope.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base24').allowCooking = True

CONFIG = dict(
    base='base24',
    shader='shaders/efectos/isf_caleidoscopio.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', -1.0, 1.0, 0.1, 'Velocidad'),
        ('Distorsion', 'slidex', 0.0, 1.0, 0.0, 'Corrimiento horizontal'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'sides', 1.0, 32.0, 6.0, 'Lados'),
    ],
    signature_extras=[
        ('Angle', 'angle', -1.0, 1.0, 0.0, 'Angulo'),
        ('Slidey', 'slidey', 0.0, 1.0, 0.0, 'Corrimiento vertical'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base24').store('nombre_fijo', 'Caleidoscopio')    # nombre en la UI (si no, saldria "Isf ...")

run()
