# setup_base25_isf_onda_choque.py — FX "Onda de choque" del pack ISF de Vidvox (Shockwave.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base25').allowCooking = True

CONFIG = dict(
    base='base25',
    shader='shaders/efectos/isf_onda_choque.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 2.0, 0.5, 'Velocidad'),
        ('Distorsion', 'magnitude', 0.0, 0.2, 0.08, 'Fuerza'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'distortion', 1.0, 20.0, 10.0, 'Anillo'),
    ],
    signature_extras=[
        ('Positionval', 'positionVal', 0.0, 1.0, 0.0, 'Posicion del anillo (con Velocidad en 0)'),
        ('Background', 'background_f', 0.0, 1.0, 1.0, 'Mostrar la imagen de fondo'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base25').store('nombre_fijo', 'Onda de choque')    # nombre en la UI (si no, saldria "Isf ...")

run()
