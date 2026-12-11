"""
fx_pose.py — conectar un FX de camara (build_effect) con la POSE de la IA (modulo ia_pose), 2026-12-01.
Se llama en el builder DESPUES de tdvj_core.build_effect(**CONFIG):

    import fx_pose
    fx_pose.conectar(comp)            # camara retrasada -> glsl1 entrada 0 · pose -> glsl1 entrada 1
    fx_pose.conectar(comp, 'Nombre', entradas=('manos', 'cara'))   # manos -> entrada 1 · cara -> entrada 2

Que hace:
  - tag usa_ia_pose en la base: en Modo Automatico la IA de pose trabaja mientras este FX esta al aire.
  - 'retraso' (Cache TOP): la camara se retrasa lo que tarda la pose (ia_pose.retraso(), ~2 cuadros) para que el
    efecto caiga encima del artista y no detras.
  - 'pose_in' (Select TOP de /project2/ia_pose/out1: 17x1, r = u, g = v, b = confianza) en la entrada 1; o lo que
    pida 'entradas': 'manos_in' (21x2) / 'cara_in' (478x1), con sus tags usa_ia_manos / usa_ia_cara.
Los nodos llevan el tag de tdvj_core: build_effect los borra y esto los rehace en cada build.
"""
try:
    from td import *  # noqa: F401,F403
except ImportError:
    pass

import tdvj_core as core

POSE = '/project2/ia_pose'
RETRASO = ("-op('/project2/ia_pose/ia_lib').module.retraso_de(me) "
           "if op('/project2/ia_pose/ia_lib') is not None else 0")
# que puede pedir un FX: (TOP de ia_pose, tag para que la IA lo calcule en Modo Automatico)
SALIDAS = {
    'pose': ('out1', 'usa_ia_pose'),     # 17x1: r = u, g = v, b = confianza
    'manos': ('manos', 'usa_ia_manos'),  # 21x2 (renglon 0 = mano izq, 1 = der): r = u, g = v, b = confianza, a = z
    'cara': ('cara', 'usa_ia_cara'),     # 478x1 (MediaPipe Face Mesh): r = u, g = v, b = confianza, a = z
}


def conectar(comp, nombre=None, entradas=('pose',)):
    """Camara retrasada -> glsl1 entrada 0; luego cada una de 'entradas' (pose, manos, cara) en la 1, 2...
    El GLSL TOP acepta 3 entradas: hasta dos de ellas."""
    g = comp.op('glsl1')
    comp.tags.add('usa_ia_pose')
    if nombre:
        comp.store('nombre_fijo', nombre)
    rt = core._new(comp, cacheTOP, 'retraso', -300, 150)
    rt.inputConnectors[0].connect(comp.op('src_in'))
    rt.par.cachesize = 10
    rt.par.active = True
    rt.par.outputindex.expr = RETRASO              # 0 al volver al aire (el cache trae cuadros viejos), luego lo medido
    g.inputConnectors[0].connect(rt)
    sel = []
    for i, e in enumerate(entradas):
        top, tag = SALIDAS[e]
        comp.tags.add(tag)
        s = core._new(comp, selectTOP, e + '_in', -400, -300 - 150 * i)
        s.par.top = POSE + '/' + top
        g.inputConnectors[i + 1].connect(s)
        sel.append(s)
    if op(POSE) is None:
        core.warn('%s: ia_pose no esta instalado: sin pose, el FX deja la camara tal cual' % comp.path)
    elif any(op(POSE + '/' + SALIDAS[e][0]) is None for e in entradas):
        core.warn('%s: ia_pose es de antes de manos y cara: volver a correr modulos/ia_pose/instalar.py' % comp.path)
    return (rt,) + tuple(sel)


# feedback de un FX de pose: al volver al aire arranca en negro (si no, sale un instante la estela de la vez anterior)
RESET_FB = ("op('/project2/ia_pose/ia_lib').module.recien(me) < 1 "
            "if op('/project2/ia_pose/ia_lib') is not None and hasattr(op('/project2/ia_pose/ia_lib').module, 'recien') else False")


def limpiar_al_volver(fb):
    fb.par.reset.expr = RESET_FB
