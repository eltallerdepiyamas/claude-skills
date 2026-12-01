# setup_base27_isf_duotono.py — FX "Duotono" del pack ISF de Vidvox (Duotone.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by zoidberg · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base27').allowCooking = True

CONFIG = dict(
    base='base27',
    shader='shaders/efectos/isf_duotono.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 2.0, 0.0, 'Velocidad'),
        ('Distorsion', 'softness', 0.0, 1.0, 0.0, 'Suavidad'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'threshold', 0.0, 1.0, 0.5, 'Corte'),
    ],
    signature_extras=[

    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
        ('Claro', 'brightColor_rgb', (1.0, 1.0, 1.0)),
        ('Oscuro', 'darkColor_rgb', (0.0, 0.0, 0.0)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base27').store('nombre_fijo', 'Duotono')    # nombre en la UI (si no, saldria "Isf ...")

run()
