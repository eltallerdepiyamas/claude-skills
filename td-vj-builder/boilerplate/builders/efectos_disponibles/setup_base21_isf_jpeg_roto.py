# setup_base21_isf_jpeg_roto.py — FX "JPEG roto" del pack ISF de Vidvox (JPEG Block Corruption.fs).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: by VIDVOX · Licencia: MIT (pack Vidvox/ISF-Files)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/base21').allowCooking = True

CONFIG = dict(
    base='base21',
    shader='shaders/efectos/isf_jpeg_roto.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'),
        ('Speed', 'uSpeed', 0.0, 4.0, 1.0, 'Velocidad'),
        ('Distorsion', 'blockDisplace', 0.0, 1.0, 0.35, 'Desplazar bloques'),
        ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'),
        ('Firma', 'blockSize', 2.0, 64.0, 8.0, 'Tamano de bloque'),
    ],
    signature_extras=[
        ('Quantize', 'quantize', 0.0, 1.0, 0.5, 'Compresion'),
        ('Chromasubsample', 'chromaSubsample', 1.0, 4.0, 2.0, 'Color en bloques'),
        ('Dccorrupt', 'dcCorrupt', 0.0, 0.5, 0.0, 'Bloques corruptos'),
        ('Seed', 'seed', 0.0, 100.0, 0.0, 'Semilla'),
    ],
    color_uniforms=[
        ('Tinta', 'uTinta', (0.95, 0.35, 0.55)),
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/base21').store('nombre_fijo', 'JPEG roto')    # nombre en la UI (si no, saldria "Isf ...")

run()
