# ui_barra.py — acomoda la BARRA DE ARRIBA de ui_perform de una vez, al final de setup_ui.py (2026-11-30, UI_LAB).
# Antes cada modulo ponia su boton en una x calculada por su cuenta y se enciman (GUARDAR tapaba "Sigue",
# el chip LED asomaba "ED" debajo de Titulos, el estado del Beatstep en 60 px). Aqui va todo en orden:
#
#   [● cancion / sigue] [estado: canal · master · grabando]   [Titulos Setlist ...] | [AUTO LED NDI FPS] | [GUARDAR Extras MODO SHOW Thumbs Reset]
#
# Izquierda = donde estamos (lo que se lee). Derecha, de afuera hacia adentro: acciones, estados (pastillas),
# y los botones que abren paneles de modulos. Lo que no esta en las listas (modulos nuevos) entra al grupo
# de paneles con el ancho que traiga, asi nunca se encima. Correr solo: exec desde el Textport o el MCP.
U = op('/project2/ui_perform')

ACCIONES = ['btn_preshow', 'btn_deshacer', 'btn_guardar', 'btn_candadoaj', 'btn_modoshow', 'btn_thumbs', 'btn_resetfb']   # izq -> der
ESTADOS = ['btn_ctl_mix', 'btn_ctl_xl', 'btn_ctl_bs', 'btn_fxcam', 'btn_piloto', 'btn_led_estado', 'btn_salida', 'bar_fps']   # FX CAMARA: setup_ui.py (2026-12-01)
PANELES = ['btn_titulosver', 'btn_setlistver']
IZQUIERDA = ['bar_bloque', 'bar_cancion', 'bar_sigue', 'titulo']
ANCHO = {'btn_preshow': 140, 'btn_deshacer': 140, 'btn_ctl_mix': 104, 'btn_ctl_xl': 70, 'btn_ctl_bs': 120, 'btn_fxcam': 180, 'btn_guardar': 170, 'btn_candadoaj': 150, 'btn_modoshow': 112, 'btn_thumbs': 84, 'btn_resetfb': 92,
         'btn_piloto': 86, 'btn_led_estado': 150, 'btn_salida': 185, 'bar_fps': 112,
         'btn_titulosver': 80, 'btn_setlistver': 80}
GAP, GRUPO, MARGEN = 6, 28, 16
# 2026-12-01 (pedido del usuario: "esta amontonado"): todo en UNA linea (sin partir renglones; la letra baja si no cabe),
# textos cortos y los grupos mas separados. Textos que pone la barra (los demas los pone quien crea el boton):
TEXTOS = {
    'btn_thumbs': "'Thumbs'",
    'btn_resetfb': "'Reset FB'",
    'btn_fxcam': "'●  FX CAM: ' + (op('ui_lib').module.nombre(op('ui_lib').module.fxcam()) "
                 "if op('ui_lib').module.fxcam() is not None else 'ninguno')",
}
CANCION_W = 270          # cancion arriba, "Sigue" abajo, en la misma columna
ESTADO_MIN = 110         # menos que esto: el estado (canal / master / grabando) se esconde
NOMBRE_MIN = 220         # sin setlist: lugar minimo para el nombre del show


LETRA = {'bar_cancion': 18, 'bar_sigue': 12, 'titulo': 10}     # el resto: 13 (botones y pastillas)
MINIMA = 10


def _letra(o, base):
    """Baja la letra poco a poco hasta que cabe (antes saltaba de 13 a 9 con una cuenta pesimista).
    0.55 x tamano por letra = Inter / Segoe UI reales; los espacios dobles cuentan como uno."""
    p = getattr(o.par, 'fontsizex', None) or getattr(o.par, 'fontsize', None)
    if p is None:
        return
    p.expr = ("max(%d, min(%d, (me.par.w - 16) / max(1, 0.55 * max([len(' '.join(r.split())) "
              "for r in str(me.par.text.eval()).split(chr(10))] or [1]))))" % (min(MINIMA, base), base))
    p.mode = ParMode.EXPRESSION


def _barra(U):
    W, H = U.width, U.height
    hijos = [c for c in U.children if c.isPanel]
    top = {c.name: c for c in hijos if H - (c.par.y.eval() + c.par.h.eval()) < 60 and c.par.h.eval() <= 60
           and (c.name == 'titulo' or c.par.display.eval())}     # lo escondido (chip de un modulo apagado) no ocupa lugar
    if 'titulo' not in top:
        print('[--] ui_barra: no hay barra (falta titulo)')
        return
    tit = top['titulo']
    th = 56
    y0 = H - th                       # base de la barra (TD cuenta y desde abajo)
    yb, hb = y0 + 8, th - 16          # botones y pastillas: con aire arriba y abajo

    # ── izquierda primero: donde estamos ──
    xi = MARGEN
    if 'bar_cancion' in top:
        if 'bar_bloque' in top:
            top['bar_bloque'].par.x, top['bar_bloque'].par.y, top['bar_bloque'].par.h = xi, y0, th
            top['bar_bloque'].par.w = 22
            xi += 24
        can = top['bar_cancion']
        if 'bar_sigue' in top:
            sig = top['bar_sigue']
            can.par.x, can.par.y, can.par.w, can.par.h = xi, y0 + 22, CANCION_W, 32
            sig.par.x, sig.par.y, sig.par.w, sig.par.h = xi + 2, y0 + 4, CANCION_W, 20
        else:
            can.par.x, can.par.y, can.par.w, can.par.h = xi, y0, CANCION_W, th
        xi += CANCION_W + GRUPO
    reserva = 0 if 'bar_cancion' in top else NOMBRE_MIN     # sin setlist: el nombre del show necesita su lugar

    # ── derecha, de afuera hacia adentro. Si no cabe, TODO se encoge parejo (la letra baja sola con _letra) ──
    otros = [n for n in top if n not in ACCIONES + ESTADOS + PANELES + IZQUIERDA]
    grupos = [[n for n in g if n in top] for g in (ACCIONES, ESTADOS, PANELES + sorted(otros))]
    grupos = [g for g in grupos if g]
    anchos = {n: ANCHO.get(n, int(top[n].par.w.eval())) for g in grupos for n in g}
    huecos = sum(len(g) - 1 for g in grupos) * GAP + len(grupos) * GRUPO
    disponible = W - MARGEN - xi - reserva - huecos
    escala = min(1.0, disponible / float(max(1, sum(anchos.values()))))
    x = W - MARGEN
    for g in grupos:
        for n in reversed(g):
            o = top[n]
            w = max(40, int(anchos[n] * escala))
            x -= w
            o.par.x, o.par.w, o.par.y, o.par.h = x, w, yb, hb
            x -= GAP
        x -= GRUPO - GAP
    borde = x                         # todo lo de la izquierda termina antes de aqui
    w = borde - xi
    tit.par.x, tit.par.y, tit.par.h = xi, y0, th
    tit.par.w = max(1, w)
    tit.par.display = w >= ESTADO_MIN
    sin_setlist = 'bar_cancion' not in top
    for n, o in top.items():
        if n in TEXTOS and getattr(o.par, 'text', None) is not None:
            o.par.text.expr = TEXTOS[n]
            o.par.text.mode = ParMode.EXPRESSION
        if n not in IZQUIERDA and getattr(o.par, 'wordwrap', None) is not None:
            o.par.wordwrap = False                       # una sola linea: se lee de un vistazo
    for n, o in top.items():
        if n != 'bar_bloque':
            # sin setlist el 'titulo' es el NOMBRE del show (grande y en negritas); con setlist es la linea de estado chica
            _letra(o, 18 if (n == 'titulo' and sin_setlist) else LETRA.get(n, 13))
    if sin_setlist:
        for nb in ('fontbold', 'bold'):
            if hasattr(tit.par, nb):
                setattr(tit.par, nb, True)
                break
    print('[ok] barra: %d botones a la derecha (escala %.2f), estado %s (%d px)' % (
        len([n for n in top if n not in IZQUIERDA]), escala, 'visible' if w >= ESTADO_MIN else 'escondido', w))


if U is not None:
    _barra(U)
