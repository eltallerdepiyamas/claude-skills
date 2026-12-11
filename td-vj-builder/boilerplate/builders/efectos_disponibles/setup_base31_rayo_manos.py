# setup_base31_rayo_manos.py — FX "RAYO ENTRE MANOS": arcos electricos entre las manos del artista (pose de la IA).
# DISPONIBLE (no de fabrica): para usarlo en un show, copiar a builders/efectos/ y correr build_all.py.
# Necesita modulos/ia_pose y la IA en la compu (control/preparar_ia.py). Conexion con la pose: _lib/fx_pose.py.
# Modo (slider 5): 0 entre las manos · 1 manos y cabeza · 2 de las manos a todo el cuerpo. Manos juntas = bola de energia.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core, fx_pose
importlib.reload(rig)
importlib.reload(tdvj_core)
importlib.reload(fx_pose)
op('/project2/base31').allowCooking = True

CONFIG = dict(
    base='base31', shader='shaders/efectos/rayo_manos.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.5, 1.0, 'Brillo del rayo'),                       # 1 intensidad
        ('Speed',  'uSpeed',  0.0, 1.0, 0.4, 'Velocidad (parpadeo)'),                  # 2 velocidad
        ('Caos',   'uCaos',   0.0, 1.0, 0.5, 'Que tanto se tuerce'),                   # 3 distorsion
        ('Tono',   'uTono',   0.0, 1.0, 0.2, 'Tono (cruce de paleta)'),                # 4 color
        ('Modo',   'uModo',   0.0, 2.0, 0.0, 'Modo (0 manos · 1 cabeza · 2 cuerpo)'),  # 5 firma
    ],
    signature_extras=[
        ('Grosor', 'uGrosor', 0.0, 1.0, 0.4, 'Grosor del rayo'),
        ('Oscuro', 'uOscuro', 0.0, 1.0, 0.4, 'Oscurecer la camara'),
    ],
    color_uniforms=[
        ('Color1', 'uColor1', (0.55, 0.75, 1.00)),
        ('Color2', 'uColor2', (0.85, 0.40, 1.00)),
    ],
)

comp = tdvj_core.build_effect(**CONFIG)
fx_pose.conectar(comp, 'Rayo entre manos')
