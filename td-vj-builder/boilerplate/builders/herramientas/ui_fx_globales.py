# ui_fx_globales.py — pestana FX GLOBALES de la columna SHOW (la corre setup_ui.py al final; usa sus helpers).
# 2026-12-01 (UI_LAB, "un toque, un efecto"; pensado para pantalla tactil):
#   CANTIDAD DE FX   barra arriba = cuanto efecto en total (blend_vis_esc.Fxglobales = fader 3 del MIDI Mix), si existe
#   TARJETAS         una por FX (Feedback · Circuit B. · VVeb): tocar el nombre o la imagen = AL AIRE / APAGADO;
#                    la imagen siempre ensena el efecto; una barra = cuanto se nota (el parametro principal);
#                    AJUSTES abre sus parametros abajo (LO PRINCIPAL; MAS PARAMETROS = todo)
#   MEZCLA           BLEND ya no va en la cadena (no es un efecto: es la mezcla visual + escena): boton propio
#   Fuera: A/B (la tarjeta ya ensena el efecto) y la casilla ENTRADA. Respaldo: Backup/ui_fx_globales_antes_tarjetas_*.py
# Necesita builders/herramientas/setup_fx_globales.py (On de cada FX y feedback_bypass).
MOD = r'''# uimod_fxglobales — pestana FX GLOBALES (lo escribe builders/herramientas/ui_fx_globales.py)
S = '/project2/show'
FX = {
    'bl': dict(comp='/project1/blend_vis_esc', on='/project1/blend_vis_esc:On', despues='/project1/blend_vis_esc/out1',
               scope='"En show"'),
    'fb': dict(comp='/project1/feedback_HSV1', on='/project1/feedback_HSV1:On', despues='/project1/feedback_HSV1/out1',
               scope='"En show" Custom Audio'),
    'cb': dict(comp='/project1/curcuitBending1', on='/project1/curcuitBending1:On', despues='/project1/curcuitBending1/out1',
               scope='"En show" Controls Audio'),
    'vveb': dict(comp=S, on=S + ':Vvebon', despues='/project1/lzx_vveb/vveb/out1', scope='VVeb VVebmodos VVebaudio'),
}
NOMBRE = {'bl': 'MEZCLA', 'fb': 'FEEDBACK', 'cb': 'CIRCUIT B.', 'vveb': 'VVEB'}
# la barra de cada tarjeta: el parametro que dice "cuanto se nota"
UNO = {'fb': ('/project1/feedback_HSV1', 'Alphamult', 'ESTELA'),
       'cb': ('/project1/curcuitBending1', 'Amount', 'CANTIDAD'),
       'vveb': (S, 'Vvebdelaytime', 'ESTELA'),
       'total': ('/project1/blend_vis_esc', 'Fxglobales', 'CANTIDAD DE FX')}
# LO PRINCIPAL de cada FX en AJUSTES (las perillas de siempre + su audio); MAS PARAMETROS = todo
PRINCIPAL = {
    'bl': 'Nivelvisual Opacidad Lumamin Lumamax Soft Que* Modo* Luma*',
    'fb': 'Valuemult Alphamult Huerange Hueoffset Reset Audioh Audioon Audiocant',
    'cb': 'Amount Tx Ty Amount2 Vstep Period Fx1 Fx2 Fx3 Fx4 Fx5 Audioh Audioon Audiocant',
    'vveb': 'Vvebhue Vvebsat Vvebcontrast Vvebwidth Vvebcenter Vvebsoftness Vvebdelaytime Vvebrotation Vvebx Vveby Vvebaudioh Vvebaudioon Vvebaudiocant',
}
NO_TOCAR = {'On', 'Preview', 'Vvebon', 'Vvebpreview', 'Vvebmidimix'}


def _par(ref):
    ruta, nombre = ref.split(':')
    o = op(ruta)
    return getattr(o.par, nombre, None) if o is not None else None


def _uno(k):
    ruta, nombre, _l = UNO[k]
    o = op(ruta)
    return getattr(o.par, nombre, None) if o is not None else None


def esta_on(k):
    p = _par(FX[k]['on'])
    return bool(p.eval()) if p is not None else False


def al_aire_n():
    return sum(1 for k in FX if k != 'bl' and esta_on(k))


def titulo():
    n = al_aire_n()
    return 'FX GLOBALES  ·  ' + ('ninguno al aire' if n == 0 else '%d al aire' % n)


def cuadro(k):
    return FX[k]['despues']          # la imagen SIEMPRE ensena el efecto (aunque este apagado)


def tarjeta_txt(k):
    return NOMBRE[k] + ('  ·  AL AIRE' if esta_on(k) else '  ·  APAGADO')


def norm(k):
    p = _uno(k)
    if p is None or p.normMax == p.normMin:
        return 0.0
    return max(0.0, min(1.0, (float(p.eval()) - p.normMin) / (p.normMax - p.normMin)))


def uno_txt(k):
    return '%s  %d %%' % (UNO[k][2], round(norm(k) * 100)) if _uno(k) is not None else ''


def todo():
    return bool(parent().fetch('fxg_todo', False, search=False))


def sel():
    return parent().fetch('fxg_sel', 'fb', search=False)


def ajustes_txt():
    return 'AJUSTES  ·  ' + NOMBRE.get(sel(), '')


def seleccionar(k):
    f = FX[k]
    p = parent().op('par_fxg')
    if p is None:
        return
    p.par.op.expr = "op('%s')" % f['comp']
    p.par.pagescope = f['scope']
    p.par.parscope = ('* ^' + ' ^'.join(sorted(NO_TOCAR))) if todo() else PRINCIPAL.get(k, '*')
    p.par.pagenames = todo()
    parent().store('fxg_sel', k)


def apagar_todos():
    for k in FX:
        if k == 'bl':
            continue
        p = _par(FX[k]['on'])
        if p is not None:
            p.val = False


def resetear(k):
    """Params del FX a su default. NO toca On (no te apaga el FX en medio del show)."""
    c = op(FX[k]['comp'])
    if c is None:
        return
    pags = [g for g in c.customPages if g.name not in ('Dispositivos', 'Resolucion', 'Salida', 'Audio',
            'MIDI', 'Ensayo', 'Pantallas', 'Correccion de color', 'Logo', 'Candado', 'Switcher',
            'Piloto', 'Repertorio', 'Vigia')]       # de VVEB (show es el hub) se filtran paginas ajenas
    if c.path == S:
        pags = [g for g in pags if g.name in ('VVeb', 'VVebmodos')]
    for pg in pags:
        for p in pg.pars:
            if p.name in NO_TOCAR or p.isPulse or p.style == 'Header' or p.mode != ParMode.CONSTANT:
                continue
            try:
                p.val = p.default
            except Exception:
                pass


def poner(k, u):
    """Barra (tarjeta o CANTIDAD DE FX): donde esta el dedo (u 0-1) = el valor."""
    p = _uno(k)
    if p is None or p.readOnly or p.mode not in (ParMode.CONSTANT, ParMode.BIND):
        return
    p.val = p.normMin + max(0.0, min(1.0, u)) * (p.normMax - p.normMin)


def vista(modo):
    """FX GLOBALES tiene dos vistas (2026-12-01, como una app de Apple): 'lista' = tarjetas; 'ajustes' = los parametros
    del elegido ocupan toda la columna, con '< FX GLOBALES' para regresar. Cada pieza trae store 'fxg_de'."""
    parent().store('fxg_vista', modo)
    if parent().fetch('tab_show', '', search=False) != 'fxg':
        return
    for c in parent().children:
        de = c.fetch('fxg_de', None, search=False) if 'tab_show_fxg' in c.tags else None
        if de is not None:
            c.par.display = c.par.enable = (de == modo)


def al_tab(grupo, clave):
    """Al entrar a FX GLOBALES (o volver a picar la pestana) se ven las tarjetas."""
    if grupo == 'show' and clave == 'fxg':
        vista('lista')


def nombre_sel():
    return NOMBRE.get(sel(), '')


def elegir(tipo, dato):
    if tipo == 'FXGON':
        p = _par(FX[sel() if dato == '@SEL' else dato]['on'])
        if p is not None:
            p.val = not p.eval()
    elif tipo == 'FXGVISTA':
        vista(dato)
    elif tipo == 'FXGAJUSTES':
        seleccionar(dato)
        vista('ajustes')
    elif tipo == 'FXGTODO':
        parent().store('fxg_todo', not todo())
        seleccionar(sel())
    elif tipo == 'FXGOFF':
        apagar_todos()
    elif tipo == 'FXGRESET':
        if not dato:
            for k in FX:
                resetear(k)
        else:
            resetear(sel() if dato == '@SELECCIONADO' else dato)
    else:
        return False
    return True
'''

import json as _json
_cfg = project.folder + '/control/fx_globales.json'
CLAVES = [f['clave'] for f in _json.load(open(_cfg, encoding='utf-8'))['fx']] if os.path.exists(_cfg) else ['fb', 'cb']
CLAVES = [k for k in CLAVES if k != 'vveb' or op('/project1/lzx_vveb') is not None]
HAY_MEZCLA = 'bl' in CLAVES and op('/project1/blend_vis_esc') is not None
TARJETAS = [k for k in CLAVES if k != 'bl']
NOMBRE_T = {'fb': 'FEEDBACK', 'cb': 'CIRCUIT B.', 'vveb': 'VVEB'}

# piezas de la version anterior (cadena + A/B): fuera si la UI no se rehizo desde cero
for _n in ['fxg_tit', 'fxg_ab_txt', 'btn_fxgab', 'btn_fxgreset', 'btn_fxgreset_all', 'btn_fxgtodo', 'fxg_nom_in',
           'fxg_img_in', 'fxg_on_in'] + ['btn_fxg%s_%s' % (a, k) for a in ('sel', 'img', 'on') for k in ('bl', 'fb', 'cb', 'vveb')]:
    if ui.op(_n) is not None:
        ui.op(_n).destroy()


def barra(nombre, x, y, w, h, k, acento):
    """Barra tactil (setup_ui.barra_tactil): relleno = valor, texto 'ESTELA 60 %'; tocar / arrastrar la mueve."""
    lib = "op('/project2/ui_perform/uimod_fxglobales').module"     # absoluta: el relleno vive DENTRO de su fondo
    viejo = ui.op(nombre)
    if viejo is not None and viejo.op('relleno') is not None:       # version anterior (con hijos: no se movia)
        viejo.destroy()
    return barra_tactil(ui, nombre, x, y, w, h, "%s.norm('%s')" % (lib, k), "%s.uno_txt('%s')" % (lib, k),
                        tuple(v * 0.55 for v in acento), TXT, "%s.poner('%s', u)" % (lib, k))


if op('/project1/feedback_bypass') is None:
    print('[aviso] ui_fx_globales: falta correr builders/herramientas/setup_fx_globales.py')
else:
    m = ui.op('uimod_fxglobales') or ui.create(textDAT, 'uimod_fxglobales')
    m.text = MOD
    m.nodeX, m.nodeY = -600, 0
    x, gap, cw, alto = ui.fetch('show_area')
    y = gap + alto                 # se va bajando de arriba hacia abajo
    tag = 'tab_show_fxg'
    hechos, barras = [], []
    acento = COL['SHOW']
    lib = "op('uimod_fxglobales').module"
    S_ = op('/project2/show')

    # 1 · titulo (cuantos al aire) + APAGAR TODOS + RESET TODO
    y -= 32
    hechos.append(texto(ui, 'fxg_titulo', x, y, cw - 250, 32, lib + '.titulo()', SUP, 13, tinta=TXT2, expr=True, negrita=True))
    b = texto(ui, 'btn_fxgoff', x + cw - 246, y, 130, 32, 'Apagar todos', CTRL, 12)
    b.store('tipo', 'FXGOFF'); b.store('dato', '')
    r = texto(ui, 'btn_fxgresetall', x + cw - 112, y, 112, 32, 'Reset todo', CTRL, 12, tinta=ROJO)
    r.store('tipo', 'FXGRESET'); r.store('dato', '')
    hechos += [b, r]

    # 2 · CANTIDAD DE FX (fader 3): si es 0, prender un FX no se ve
    bl = op('/project1/blend_vis_esc')
    if bl is not None and hasattr(bl.par, 'Fxglobales'):
        y -= 6 + 40
        barras += barra('fxgbar_total', x, y, cw, 40, 'total', acento)

    # 3 · TARJETAS: nombre / estado (toque = al aire) · imagen (toque = al aire) · barra · AJUSTES
    n = max(1, len(TARJETAS))
    w = (cw - (n - 1) * 8) // n
    hi = int(w * S_.par.H.eval() / max(S_.par.W.eval(), 1))
    y -= 8
    for i, k in enumerate(TARJETAS):
        px = x + i * (w + 8)
        yy = y - 40
        b = texto(ui, 'btn_fxgtarj_' + k, px, yy, w, 40, "%s.tarjeta_txt('%s')" % (lib, k), CTRL, 12, expr=True, negrita=True)
        pintar(b, "%s.esta_on('%s')" % (lib, k), acento, tinta_on=(1.0, 1.0, 1.0))
        b.store('tipo', 'FXGON'); b.store('dato', k)
        yy -= 2 + hi
        im = imagen(ui, 'btn_fxgimg_' + k, px, yy, w, hi, "op(%s.cuadro('%s'))" % (lib, k))
        im.store('tipo', 'FXGON'); im.store('dato', k)
        yy -= 4 + 36
        barras += barra('fxgbar_' + k, px, yy, w, 36, k, acento)
        yy -= 4 + 36
        a = texto(ui, 'btn_fxgaj_' + k, px, yy, w, 36, 'Ajustes', CTRL, 12)
        pintar(a, "%s.sel() == '%s'" % (lib, k), SUP, tinta_on=TXT, tinta_off=TXT2)
        a.store('tipo', 'FXGAJUSTES'); a.store('dato', k)
        hechos += [b, im, a]
    lista = hechos + barras                     # vista 'lista' (tarjetas)

    # la MEZCLA visual + escena ya no va aqui: vive completa en la pestana MEZCLA (2026-12-01)
    for _n in ('btn_fxgaj_bl', 'fxg_ajtit'):
        if ui.op(_n) is not None:
            ui.op(_n).destroy()

    # 4 · vista AJUSTES: los parametros del elegido ocupan toda la columna (abajo de la salida, BLACKOUT y MASTER)
    #   [< FX GLOBALES] [CIRCUIT B. · AL AIRE (toque = on/off)] [Mas parametros] [Reset]
    ya = gap + alto - 40
    v = texto(ui, 'btn_fxgvolver', x, ya, 168, 40, '‹  FX GLOBALES', CTRL, 13, negrita=True)
    v.store('tipo', 'FXGVISTA'); v.store('dato', 'lista')
    wo = cw - 168 - 4 - 170 - 4 - 110 - 4
    on = texto(ui, 'btn_fxgajon', x + 172, ya, wo, 40, "%s.tarjeta_txt(%s.sel())" % (lib, lib), CTRL, 12, expr=True, negrita=True)
    pintar(on, "%s.esta_on(%s.sel())" % (lib, lib), acento, tinta_on=(1.0, 1.0, 1.0))
    on.store('tipo', 'FXGON'); on.store('dato', '@SEL')
    tb = texto(ui, 'btn_fxgtodo', x + 176 + wo, ya, 170, 40, "('Solo lo principal' if %s.todo() else 'Mas parametros')" % lib, CTRL, 12, expr=True)
    tb.store('tipo', 'FXGTODO'); tb.store('dato', '')
    rb = texto(ui, 'btn_fxgresetsel', x + cw - 110, ya, 110, 40, 'Reset', CTRL, 12, tinta=ROJO)
    rb.store('tipo', 'FXGRESET'); rb.store('dato', '@SELECCIONADO')
    pc = panel(ui, parameterCOMP, 'par_fxg', x, gap, cw, max(60, ya - 6 - gap))
    setp(pc, ['op'], "op('/project1/feedback_HSV1')", expr=True)
    setp(pc, ['pagescope'], '*')
    setp(pc, ['builtin'], False)
    setp(pc, ['custom'], True)
    setp(pc, ['header'], False)
    ajustes = [v, on, tb, rb, pc]

    if ui.op('fxg_drag') is not None:          # version anterior: ahora cada barra trae su propio arrastre
        ui.op('fxg_drag').destroy()
    for o in lista:
        o.store('fxg_de', 'lista')
    for o in ajustes:
        o.store('fxg_de', 'ajustes')
    tagear(tag, lista + ajustes)
    m.module.seleccionar(TARJETAS[0] if TARJETAS else 'bl')
    print('[ok] pestana FX GLOBALES (tarjetas): %s%s' % (' · '.join(NOMBRE_T.get(k, k) for k in TARJETAS),
                                                         ' + MEZCLA' if HAY_MEZCLA else ''))
