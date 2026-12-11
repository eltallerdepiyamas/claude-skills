# setup_base30_fantasmas.py — FX "FANTASMAS" (feedback, 2026-12-01): el cuerpo del artista deja una estela de video
# que se desvanece, flota como humo y se tuerce, tenida con la paleta (pedido del usuario: "es como un feedback, hay
# que orientarlo hacia alla"). Antes eran 3 copias fijas sacadas de una historia de 40 cuadros (~80 MB de video).
# DISPONIBLE (no de fabrica): para usarlo en un show, copiar a builders/efectos/ y correr build_all.py.
# Necesita modulos/ia_pose y la IA en la compu (control/preparar_ia.py). Conexion con la pose: _lib/fx_pose.py.
# Solo el CUERPO entra al loop (silueta de la pose); el fondo queda quieto y el artista de ahora va encima.
#   loop: fb (Feedback TOP) -> estela (fantasmas_estela.frag: camara + pose + lo de antes) -> fb
#   glsl1 (fantasmas.frag): 0 camara retrasada · 1 pose · 2 estela
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core, fx_pose
importlib.reload(rig)
importlib.reload(tdvj_core)
importlib.reload(fx_pose)
op('/project2/base30').allowCooking = True

CONFIG = dict(
    base='base30', shader='shaders/efectos/fantasmas.frag',
    five_slots=[
        ('Mezcla',  'uMezcla',  0.0, 1.5, 1.0, 'Estela visible'),                             # 1 intensidad
        ('Estrobo', 'uEstrobo', 0.0, 1.0, 0.0, 'Estrobo (0 estela continua · 1 copias sueltas)'),  # 2 velocidad
        ('Caos',    'uCaos',    0.0, 1.0, 0.4, 'Deriva (flota, se abre y se tuerce)'),        # 3 distorsion
        ('Tono',    'uTono',    0.0, 1.0, 0.6, 'Tono (0 colores de la camara · 1 paleta)'),   # 4 color
        ('Largo',   'uLargo',   0.0, 1.0, 0.6, 'Cuanto dura la estela'),                      # 5 firma
    ],
    signature_extras=[
        ('Grosor', 'uGrosor', 0.0, 1.0, 0.5, 'Grosor del cuerpo'),
        ('Oscuro', 'uOscuro', 0.0, 1.0, 0.3, 'Oscurecer el fondo'),
    ],
    color_uniforms=[
        ('Color1', 'uColor1', (0.98, 0.35, 0.60)),
        ('Color2', 'uColor2', (0.20, 0.55, 0.95)),
    ],
)

comp = tdvj_core.build_effect(**CONFIG)
rt, pose = fx_pose.conectar(comp, 'Fantasmas')
g = comp.op('glsl1')

# el loop de feedback, a la resolucion de la salida
pix, abspath = tdvj_core.shader_dat(comp, 'estela_frag', 'shaders/efectos/fantasmas_estela.frag', 100, 500)
est = tdvj_core.glsl_top(comp, 'estela', pix, 100, 350, custom_res=tdvj_core.RES_EXPRS)
fb = tdvj_core._new(comp, feedbackTOP, 'fb', -100, 350)
negro = tdvj_core._black(comp, -300, 350)
fb.inputConnectors[0].connect(negro)                 # reset = negro (sin estela)
fb.par.top = est.name
fb.par.format = 'rgba16float'
fx_pose.limpiar_al_volver(fb)                        # al volver al aire, sin la estela de la vez anterior
est.inputConnectors[0].connect(rt)
est.inputConnectors[1].connect(pose)
est.inputConnectors[2].connect(fb)
specs = [('uTime', ['absTime.seconds']), ('uResolution', tdvj_core.RES_EXPRS), ('uEnergy', ['parent().par.Energy']),
         ('uCuadro', ['absTime.frame'])]
specs += tdvj_core._slot_specs(comp, CONFIG['five_slots'], CONFIG['signature_extras'], CONFIG['color_uniforms'])
tdvj_core.check_uniforms(abspath, tdvj_core.bind_vectors(est, specs))
g.inputConnectors[2].connect(est)
tdvj_core.log('%s: fantasmas con feedback (fb -> estela -> fb), cuerpo de la pose' % comp.path)
