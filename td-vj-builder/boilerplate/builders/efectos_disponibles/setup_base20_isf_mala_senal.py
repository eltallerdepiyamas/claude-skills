# setup_base20_isf_mala_senal.py — FX "Mala senal (TV vieja)" del pack ISF de Vidvox (Bad TV.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base20').allowCooking = True

CONFIG = dict(
    base='base20',
    shader='shaders/efectos/isf_mala_senal.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'speed', 0.0, 1.0, 0.3, 'Velocidad'),
        ('Distorsion', 'distortion1', 0.0, 5.0, 1.0, 'Distorsion'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'scanLineIntensity', 0.0, 1.0, 0.5, 'Rayas'),
    ],
    signature_extras=[
        ('Noiselevel', 'noiseLevel', 0.0, 1.0, 0.5, 'Ruido'),
        ('Distortion2', 'distortion2', 0.0, 5.0, 5.0, 'Distorsion fina'),
        ('Scroll', 'scroll', 0.0, 1.0, 0.0, 'Rodar la imagen'),
        ('Scanlinethickness', 'scanLineThickness', 1.0, 50.0, 25.0, 'Grosor de las rayas'),
        ('Scanlineoffset', 'scanLineOffset', 0.0, 1.0, 0.0, 'Mover las rayas'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base20').store('nombre_fijo', 'Mala senal')    # nombre en la UI (si no, saldria "Isf ...")

run()
