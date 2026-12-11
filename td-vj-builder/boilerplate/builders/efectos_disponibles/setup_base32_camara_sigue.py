# setup_base32_camara_sigue.py — FX "CAMARA QUE SIGUE": un camarografo virtual con la pose de la IA.
# DISPONIBLE (no de fabrica): para usarlo en un show, copiar a builders/efectos/ y correr build_all.py.
# Necesita modulos/ia_pose y la IA en la compu (control/preparar_ia.py). Conexion con la pose: _lib/fx_pose.py.
# Modo (slider 5): 0 SEGUIR (zoom al artista) · 1 RECUADRO (la cara en un recuadro) · 2 DIVIDIDA (cuerpo | cara).
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core, fx_pose
importlib.reload(rig)
importlib.reload(tdvj_core)
importlib.reload(fx_pose)
op('/project2/base32').allowCooking = True

CONFIG = dict(
    base='base32', shader='shaders/efectos/camara_sigue.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Cuanto efecto'),                              # 1 intensidad
        ('Speed',  'uSpeed',  0.0, 1.0, 0.3, 'Velocidad del balanceo'),                     # 2 velocidad
        ('Zoom',   'uZoom',   0.0, 1.0, 0.5, 'Que tan cerca'),                              # 3 distorsion
        ('Tinte',  'uTinte',  0.0, 1.0, 0.4, 'Marco (grosor)'),                             # 4 color
        ('Modo',   'uModo',   0.0, 2.0, 0.0, 'Modo (0 seguir · 1 recuadro · 2 dividida)'),  # 5 firma
    ],
    signature_extras=[
        ('Golpe',    'uGolpe',    0.0, 1.0, 0.5, 'Acercarse en cada golpe'),
        ('Balanceo', 'uBalanceo', 0.0, 1.0, 0.3, 'Inclinacion de la camara'),
    ],
    color_uniforms=[
        ('Color1', 'uColor1', (0.98, 0.75, 0.30)),
    ],
)

comp = tdvj_core.build_effect(**CONFIG)
fx_pose.conectar(comp, 'Camara que sigue')
