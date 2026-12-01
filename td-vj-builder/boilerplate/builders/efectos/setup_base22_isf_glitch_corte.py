# setup_base22_isf_glitch_corte.py — FX "Glitch de cortes" del pack ISF de Vidvox (Glitch Shifter.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base22').allowCooking = True

CONFIG = dict(
    base='base22',
    shader='shaders/efectos/isf_glitch_corte.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 4.0, 1.0, 'Velocidad'),
        ('Distorsion', 'glitch_horizontal', 0.0, 1.0, 0.2, 'Corrimiento'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'glitch_size', 0.0, 0.5, 0.1, 'Tamano del corte'),
    ],
    signature_extras=[
        ('Glitchvertical', 'glitch_vertical', 0.0, 1.0, 0.0, 'Corrimiento vertical'),
        ('Randomizesize', 'randomize_size_f', 0.0, 1.0, 1.0, 'Tamano al azar'),
        ('Randomizezoom', 'randomize_zoom_f', 0.0, 1.0, 0.0, 'Zoom al azar'),
        ('Usealtimage', 'use_alt_image_f', 0.0, 1.0, 0.0, 'Segunda imagen (= la misma)'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base22').store('nombre_fijo', 'Glitch de cortes')    # nombre en la UI (si no, saldria "Isf ...")

run()
