# setup_base28_manos_de_luz.py — FX "MANOS DE LUZ": el artista pinta con luz ENCIMA DE SU CAMARA (pose de la IA).
# DISPONIBLE (no de fabrica): para usarlo en un show, copiar a builders/efectos/ y correr build_all.py.
# Necesita el modulo ia_pose (modulos/ia_pose) y la IA en la compu (control/preparar_ia.py). La base lleva el tag
# usa_ia_pose: en Modo Automatico la IA de pose trabaja mientras este FX esta al aire.
#   camara (src_in) -> retraso (Cache: lo que tarda la pose) -> glsl1 (manos_de_luz.frag: camara + luz) -> out1
#   pose (pose_in: /project2/ia_pose/out1) -> estela (manos_de_luz_estela.frag, con su propio feedback) -^
# La estela va en su propio bufer (solo luz): si la camara entrara al feedback, se embarraria.
# Coordenadas: la pose viene en coordenadas de la camara que mira ia_pose; el FX pinta en el cuadro del FX. Empatan
# cuando la escena al aire es esa camara a pantalla completa (CAMARA UNICA).
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core, fx_pose
importlib.reload(rig)
importlib.reload(tdvj_core)
importlib.reload(fx_pose)
op('/project2/base28').allowCooking = True

FIVE = [
    ('Mezcla',   'uMezcla',   0.0, 1.5, 1.0, 'Cuanta luz'),            # 1 intensidad
    ('Speed',    'uSpeed',    0.0, 1.0, 0.3, 'Velocidad'),             # 2 velocidad
    ('Remolino', 'uRemolino', 0.0, 1.0, 0.4, 'Remolinos'),             # 3 distorsion
    ('Tono',     'uTono',     0.0, 1.0, 0.3, 'Tono (cruce de paleta)'),  # 4 color
    ('Estela',   'uEstela',   0.0, 1.0, 0.7, 'Largo de la estela'),    # 5 firma
]
EXTRAS = [
    ('Grosor', 'uGrosor', 0.0, 1.0, 0.5, 'Grosor del pincel'),
    ('Pinta',  'uPinta',  'menu', ['Las manos', 'Manos y pies', 'Todo el cuerpo'], 0, 'Que pinta'),
    ('Oscuro', 'uOscuro', 0.0, 1.0, 0.3, 'Oscurecer la camara detras'),
]
COLORES = [
    ('Color1', 'uColor1', (0.98, 0.35, 0.60)),
    ('Color2', 'uColor2', (0.20, 0.80, 0.95)),
]
CONFIG = dict(base='base28', shader='shaders/efectos/manos_de_luz.frag', five_slots=FIVE,
              signature_extras=EXTRAS, color_uniforms=COLORES)


def run():
    comp = tdvj_core.build_effect(**CONFIG)
    comp.tags.add('usa_ia_pose')
    comp.store('nombre_fijo', 'Manos de luz')
    pose = tdvj_core._new(comp, selectTOP, 'pose_in', -400, -300)
    pose.par.top = '/project2/ia_pose/out1'
    pix, _abs = tdvj_core._shader_dat(comp, 'estela_frag', 'shaders/efectos/manos_de_luz_estela.frag', -200, -150)
    est = tdvj_core._glsl(comp, 'estela', pix, -200, -300, custom_res=tdvj_core.RES_EXPRS)
    tdvj_core._set(est, 'format', 'rgba16float')
    est.inputConnectors[0].connect(pose)
    negro = tdvj_core._black(comp, -400, -450)
    fx_pose.limpiar_al_volver(tdvj_core._feedback(comp, est, negro, 1, 'Filter'))   # la estela se lee a si misma (Resetfb la borra)
    comp.op('glsl1').inputConnectors[1].connect(est)
    # CAMARA EN SINCRONIA: la pose llega ~2 cuadros tarde; la camara del FX se retrasa lo mismo (ia_pose.retraso(),
    # tope 5, apagado con show > Pose > Retrasar la camara) para que la luz caiga en la mano y no detras.
    rt = tdvj_core._new(comp, cacheTOP, 'retraso', -300, 150)
    rt.inputConnectors[0].connect(comp.op('src_in'))
    rt.par.cachesize = 10
    rt.par.active = True
    rt.par.outputindex.expr = fx_pose.RETRASO       # 0 al volver al aire (el cache trae cuadros viejos)
    comp.op('glsl1').inputConnectors[0].connect(rt)
    specs = [('uTime', ['absTime.seconds']), ('uResolution', tdvj_core.RES_EXPRS), ('uEnergy', ['parent().par.Energy'])]
    specs += tdvj_core._slot_specs(comp, FIVE, EXTRAS, COLORES)
    tdvj_core._bind_vectors(est, specs)
    if op('/project2/ia_pose') is None:
        tdvj_core.warn('%s: ia_pose no esta instalado: sin pose, el FX deja la camara tal cual' % comp.path)
    tdvj_core.log('%s: estela conectada (pose -> estela -> glsl1)' % comp.path)


run()
