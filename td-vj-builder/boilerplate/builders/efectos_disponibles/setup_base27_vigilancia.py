# setup_base27_vigilancia.py — FX "VIGILANCIA": circuito cerrado con las MANOS (21 puntos) y la CARA (478 puntos) de la IA.
# DISPONIBLE (no de fabrica): para usarlo en un show, copiar a builders/efectos/ y correr build_all.py.
# Comparte base27 con isf_duotono: en un show va uno u otro (los 15 lugares de FX, base18-32, ya tienen disponible).
# Necesita modulos/ia_pose (con manos y cara, 2026-12-01) y la IA en la compu (control/preparar_ia.py).
# Modo (slider 5): 0 VIGILANCIA (reconocimiento facial: recuadro, malla, escaneo, manos con esqueleto)
#                  1 HILOS (cuerdas de luz entre los dedos de las dos manos; vibran con el audio)
#                  2 MASCARA (contornos de la cara en neon, iris, rayos de la boca abierta)
#                  3 CENSURA (barra negra en los ojos y la cara pixeleada; con la boca abierta se descompone)
#                  4 VENTANA (marco con los dedos de las dos manos: adentro zoom tenido; una mano = lupa)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core, fx_pose
importlib.reload(rig)
importlib.reload(tdvj_core)
importlib.reload(fx_pose)
op('/project2/base27').allowCooking = True

CONFIG = dict(
    base='base27', shader='shaders/efectos/vigilancia.frag',
    five_slots=[
        ('Mezcla', 'uMezcla', 0.0, 1.5, 1.0, 'Brillo de lo dibujado'),                        # 1 intensidad
        ('Speed',  'uSpeed',  0.0, 1.0, 0.4, 'Velocidad (escaneo · hilos · pulso)'),          # 2 velocidad
        ('Caos',   'uCaos',   0.0, 1.0, 0.4, 'Interferencia · ondulacion · rayos'),           # 3 distorsion
        ('Tono',   'uTono',   0.0, 1.0, 0.2, 'Tono (cruce de paleta)'),                       # 4 color
        ('Modo',   'uModo',   0.0, 4.0, 0.0, 'Modo (0 vigilancia · 1 hilos · 2 mascara · 3 censura · 4 ventana)'),  # 5 firma
    ],
    signature_extras=[
        ('Grosor', 'uGrosor', 0.0, 1.0, 0.3, 'Grosor de las lineas'),
        ('Oscuro', 'uOscuro', 0.0, 1.0, 0.3, 'Oscurecer la camara'),
    ],
    color_uniforms=[
        ('Color1', 'uColor1', (0.40, 1.00, 0.60)),
        ('Color2', 'uColor2', (1.00, 0.35, 0.55)),
    ],
)

comp = tdvj_core.build_effect(**CONFIG)
fx_pose.conectar(comp, 'Vigilancia', entradas=('manos', 'cara'))
