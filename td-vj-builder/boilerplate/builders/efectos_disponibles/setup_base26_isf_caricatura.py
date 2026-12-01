# setup_base26_isf_caricatura.py — FX "Caricatura" del pack ISF de Vidvox (Toon.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base26').allowCooking = True

CONFIG = dict(
    base='base26',
    shader='shaders/efectos/isf_caricatura.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 4.0, 0.0, 'Velocidad'),
        ('Distorsion', 'normalEdgeThreshold', 0.0, 0.1, 0.03, 'Bordes'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'qLevel', 2.0, 64.0, 32.0, 'Niveles'),
    ],
    signature_extras=[

    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base26').store('nombre_fijo', 'Caricatura')    # nombre en la UI (si no, saldria "Isf ...")

run()
