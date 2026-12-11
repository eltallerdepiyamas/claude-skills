"""
ia_escena.py — conecta una ESCENA (layout_* de escena_modular) con los modulos de IA de camara (2026-12-01).
Se llama en el builder DESPUES de layout_core.build_layout(**CONFIG):

    import ia_escena
    ia_escena.conectar(comp, mascara=True, profundidad=False)

Que hace:
  - agrega al GLSL del layout las entradas de la IA, en este orden despues de las camaras:
      mascara      -> /project2/ia_recorte/out1      (blanco = persona)
      profundidad  -> /project2/ia_profundidad/out1  (blanco = cerca)
      pintura      -> /project2/ia_pintura/out1      (la camara pintada, 640x360 estirada: mismas coordenadas)
      pose         -> /project2/ia_pose/out1         (17x1 rgba32float: r = u, g = v, b = confianza; texelFetch)
    Con una camara: sTD2DInputs[0] = camara, [1] = mascara (o profundidad), [2] = profundidad (si van las dos).
  - uniforms uIaMascara / uIaProf = 1 cuando la IA ya tiene imagen fresca, 0 si no (modulo apagado, cargando
    o no instalado): el shader enseña la camara normal en vez de negro.
  - tag usa_ia_recorte / usa_ia_profundidad en el layout: con el modo AUTOMATICO del modulo, la IA solo trabaja
    mientras una escena con ese tag esta AL AIRE (el resto del tiempo el modelo espera cargado sin gastar GPU).
  - si el modulo no esta instalado, la entrada es negra (Constant TOP) y lo avisa.
Los nodos llevan el tag 'tdvj': build_layout los borra y este modulo los rehace en cada build.
"""
try:
    from td import *  # noqa: F401,F403
except ImportError:
    pass

import tdvj_core as core

MODULOS = {'mascara': ('ia_recorte', 'uIaMascara', 'usa_ia_recorte'),
           'profundidad': ('ia_profundidad', 'uIaProf', 'usa_ia_profundidad'),
           'pintura': ('ia_pintura', 'uIaPintura', 'usa_ia_pintura'),
           'pose': ('ia_pose', 'uIaPose', 'usa_ia_pose')}


ESCENA = '/project2/base17/escena_modular'
LEER = {'float': 'c.par.%s.eval()', 'int': 'int(c.par.%s.eval())',
        'bool': 'bool(c.par.%s.menuIndex)', 'menu': 'c.par.%s.menuIndex'}


def ligar(ligas):
    """Parametros de la IA A LA MANO en la escena (pedido del usuario, 2026-12-01): cada parametro del show
    (show > Recorte / Profundidad / Pintura) toma el valor de la ESCENA AL AIRE que lo tenga; si la escena al aire
    no lo tiene, su default. Asi SILUETA y NIEBLA no se pelean por la misma dureza del recorte.
    ligas = [(parametro del show, parametro de la escena, 'float' | 'int' | 'bool' | 'menu')]. Los 'bool' y 'menu'
    en la escena son extras tipo menu (tdvj_core: (Par, uniform, 'menu', [etiquetas], indice))."""
    S = op('/project2/show')
    for sp, ep, tipo in ligas:
        p = getattr(S.par, sp, None) if S is not None else None
        if p is None:
            continue
        p.expr = ("(lambda c: %s if c is not None and hasattr(c.par, %r) else %r)"
                  "(op(%r).op(str(op(%r).par.Modoescena.eval())))" % (LEER[tipo] % ep, ep, p.default, ESCENA, ESCENA))


def conectar(comp, mascara=False, profundidad=False, pintura=False, pose=False):
    g = comp.op('glsl_layout')
    if g is None:
        raise ValueError('%s no tiene glsl_layout (correr build_layout antes)' % comp.path)
    for t in [t for t in comp.tags if t.startswith('usa_ia_')]:
        comp.tags.remove(t)
    pedidas = [k for k, quiero in (('mascara', mascara), ('profundidad', profundidad), ('pintura', pintura), ('pose', pose)) if quiero]
    specs = []
    y = -130 * len(g.inputs) - 100
    for k in pedidas:
        modulo, uni, tag = MODULOS[k]
        R = op('/project2')
        m = R.op(modulo)
        if m is not None and m.op('out1') is not None:
            s = core._new(comp, selectTOP, 'ia_' + k, -500, y)
            s.par.top = m.op('out1').path
            listo = "op('/project2/%s/ia_lib').module.listo()" % modulo
        else:
            s = core._new(comp, constantTOP, 'ia_' + k, -500, y)
            s.par.colorr = s.par.colorg = s.par.colorb = 0
            core._set(s, 'resolutionw', 64)
            core._set(s, 'resolutionh', 36)
            listo = '0'
            core.warn('%s no esta instalado: la escena %s enseña la camara sin %s (instalar modulos/%s)'
                      % (modulo, comp.name, k, modulo))
        s.outputConnectors[0].connect(g)       # siguiente entrada libre del GLSL Multi
        comp.tags.add(tag)
        specs.append((uni, [listo]))
        y -= 130
    # CAMARA EN SINCRONIA (Issue #6): con mascara, la camara de la escena sale de ia_recorte/out3 (retrasada lo que
    # tarda la mascara) para que no quede halo; solo si el recorte mira la MISMA camara que la escena.
    if mascara:
        rec = op('/project2/ia_recorte')
        cam = comp.op('cam_in_1')
        show = op('/project2/show')
        fuente_ia = str(show.par.Iarecfuente.eval()) if show is not None and hasattr(show.par, 'Iarecfuente') else ''
        if rec is not None and rec.op('out3') is not None and cam is not None:
            fuente_esc = cam.par.top.eval()
            fuente_esc = fuente_esc.path if hasattr(fuente_esc, 'path') else str(fuente_esc)
            if fuente_ia and op(fuente_ia) is not None and op(fuente_ia).path == fuente_esc:
                cam.par.top = rec.op('out3').path
                core.log('%s: camara en sincronia con la mascara (ia_recorte/out3)' % comp.name)
            else:
                core.warn('%s: el recorte mira %s y la escena %s: sin sincronia (puede verse halo)' % (
                    comp.name, fuente_ia or '-', fuente_esc))

    # lo mismo con la POSE (2026-12-01): camara retrasada lo que tarda el esqueleto (ia_pose/out3)
    if pose and not mascara:
        pm = op('/project2/ia_pose')
        cam = comp.op('cam_in_1')
        show = op('/project2/show')
        fuente_ia = str(show.par.Iaposfuente.eval()) if show is not None and hasattr(show.par, 'Iaposfuente') else ''
        if pm is not None and pm.op('out3') is not None and cam is not None:
            fuente_esc = cam.par.top.eval()
            fuente_esc = fuente_esc.path if hasattr(fuente_esc, 'path') else str(fuente_esc)
            if fuente_ia and op(fuente_ia) is not None and op(fuente_ia).path == fuente_esc:
                cam.par.top = pm.op('out3').path
                core.log('%s: camara en sincronia con la pose (ia_pose/out3)' % comp.name)
            else:
                core.warn('%s: la pose mira %s y la escena %s: sin sincronia' % (comp.name, fuente_ia or '-', fuente_esc))

    # bloques de uniforms extra despues de los que puso build_layout
    n0 = 0
    while getattr(g.par, 'vec%dname' % n0, None) is not None and str(getattr(g.par, 'vec%dname' % n0).eval()):
        n0 += 1
    try:
        g.seq.vec.numBlocks = n0 + len(specs)
    except Exception:
        pass
    for i, (uni, vals) in enumerate(specs):
        getattr(g.par, 'vec%dname' % (n0 + i)).val = uni
        getattr(g.par, 'vec%dvaluex' % (n0 + i)).expr = vals[0]
    core.log('%s: IA conectada (%s) · los avisos "%s SIN asignar" de arriba ya quedaron resueltos aqui' % (
        comp.name, ', '.join(pedidas) or 'nada', ' / '.join(s[0] for s in specs)))
    return comp
