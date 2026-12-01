# lzx_vveb/ui.py -- pestana VVEB en la columna SHOW. Idempotente.
# La corre modulos.py (ui) al final de setup_ui.py.
#   - Boton de pestana VVEB (copia de CONTROLES), reparto parejo con hub / audio / piloto / led / FX globales.
#   - Preview propio arriba de la pestana, con toggle A/B (show.Vvebpreview: antes/despues)
#     para ver lo que hace el efecto sin fiarse del preview general. Patron tomado de
#     CIRCUIT B. en Little Jesus (setup_ui.py del show).
#   - Panel par_show_vveb con las paginas VVeb y VVebmodos de /project2/show.
# Requiere lzx_vveb instalado y la UI de setup_ui.py (/project2/ui_perform).

U = op('/project2/ui_perform')
C = op('/project1/lzx_vveb')
S = op('/project2/show')
SHOW_RGB = (0.08, 0.72, 0.72)
PREV_H = 300           # mismo que setup_ui.py


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    return o


if U is not None and U.op('btn_tab_show_fxg') is not None:
    print('[--] lzx_vveb/ui: VVEB va dentro de la pestana FX GLOBALES (ui_fx_globales.py)')
elif U is None or C is None or S is None or U.op('btn_tab_show_hub') is None:
    print('[--] lzx_vveb/ui: no hay UI (/project2/ui_perform) o falta lzx_vveb; nada que hacer')
else:
    # 1 · boton de pestana VVEB (copia del de CONTROLES)
    hub = U.op('btn_tab_show_hub')
    b = copia(hub, 'btn_tab_show_vveb')
    b.par.text = 'VVEB'
    b.store('tipo', 'TAB')
    b.store('dato', 'show:vveb')
    b.store('rgb', SHOW_RGB)

    # 2 · reparto parejo de todas las pestanas SHOW existentes
    orden = ['hub', 'audio', 'piloto', 'led', 'vveb']      # orden fijo; FX globales nuevos van al final
    tabs = [U.op('btn_tab_show_' + k) for k in orden if U.op('btn_tab_show_' + k) is not None]
    tabs += [c for c in U.children if c.isPanel and c.name.startswith('btn_tab_show_') and c not in tabs]
    x3 = hub.par.x.eval()
    cw = 626 if U.op('tit_show') is None else int(U.op('tit_show').par.w.eval())
    w = cw // len(tabs)
    for i, t in enumerate(tabs):
        t.par.x, t.par.w = x3 + i * w, w - 2

    # 3 · ys (origen vertical de los paneles) = debajo del preview general (mismo calculo que setup_ui.py)
    prev_show = U.op('prev_show')
    bo = U.op('btn_blackout')                             # BLACKOUT siempre a la vista: empezamos debajo de el
    ys = (bo.par.y.eval() if bo is not None else prev_show.par.y.eval()) - 6

    # 4 · preview propio arriba, con A/B: ver lo que hace el efecto (como CIRCUIT B. en LJ).
    #     "despues" = salida de VVeb (con efecto) · "antes" = entrada (dry)
    _prev = ("op('/project1/lzx_vveb/out1') if op('/project2/show').par.Vvebpreview.eval() == 'despues' "
             "else op('/project1/curcuitBending1/out1')")      # el TOP de salida, no el COMP
    alto_prev = min(PREV_H - 8, int(cw * S.par.H.eval() / max(S.par.W.eval(), 1)))
    pv = copia(prev_show, 'prev_vveb')
    ancho_prev = min(cw, int(alto_prev * S.par.W.eval() / max(S.par.H.eval(), 1)))     # misma proporcion que la salida
    for n in ('x', 'y', 'w', 'h'):                       # la copia trae las expresiones del preview general
        getattr(pv.par, n).expr = ''
        getattr(pv.par, n).mode = ParMode.CONSTANT
    pv.par.x, pv.par.y, pv.par.w, pv.par.h = x3 + (cw - ancho_prev) // 2, ys - alto_prev, ancho_prev, alto_prev
    pv.par.top.expr = _prev
    tit = copia(U.op('tit_show') or hub, 'tit_vveb_prev')
    tit.par.x, tit.par.y, tit.par.w, tit.par.h = x3, ys - alto_prev - 24, cw, 22
    tit.par.text.expr = ("'VVEB  ·  ' + ('CON el efecto' if op('/project2/show').par.Vvebpreview.eval() == 'despues'"
                        " else 'SIN el efecto (antes)')")
    for k, c in enumerate('rgb'):          # tema de setup_ui.py: superficie neutra, texto secundario
        getattr(tit.par, 'bgcolor' + c).val = (0.11, 0.11, 0.12)[k]
        if hasattr(tit.par, 'fontcolor' + c):
            getattr(tit.par, 'fontcolor' + c).val = (0.60, 0.61, 0.64)[k]
    for n in ('bottomborder', 'bottomborderi'):
        if hasattr(tit.par, n):
            getattr(tit.par, n).val = 'off'
    if hasattr(tit.par, 'fontsize'):
        tit.par.fontsize.expr = ''
        tit.par.fontsize = 12
    pv.tags.add('tab_show_vveb')
    tit.tags.add('tab_show_vveb')
    alto_prev += 28                                       # titulo + aire antes del panel de pars

    # 5 · panel de parametros con las paginas VVeb y VVebmodos. Queda debajo del preview propio.
    plantilla = U.op('par_show_hub')
    pv2 = copia(plantilla, 'par_show_vveb')
    GAP = 10
    pv2.par.x, pv2.par.y, pv2.par.w, pv2.par.h = x3, GAP, cw, ys - alto_prev - GAP
    pv2.par.op.expr = "op('/project2/show')"
    pv2.par.pagescope = 'VVeb VVebmodos'
    pv2.par.pagenames = True
    if hasattr(pv2.par, 'parscope'):
        pv2.par.parscope.expr = ''
        pv2.par.parscope = '*'
    pv2.par.builtin = False
    pv2.par.custom = True
    pv2.par.header = False
    pv2.tags.add('tab_show_vveb')

    # 6 · (las paginas VVeb no salen en CONTROLES: setup_ui.py las deja fuera del selector con HUB_FUERA)

    # 7 · deja la UI en CONTROLES, como al abrir
    ul = U.op('ui_lib')
    if ul is not None:
        ul.module.tab('show', 'hub')
    print('[ok] pestana VVEB con preview A/B | tabs SHOW:', [t.par.text.eval() for t in tabs])
