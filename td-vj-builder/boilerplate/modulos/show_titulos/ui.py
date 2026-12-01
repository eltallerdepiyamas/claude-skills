# show_titulos/ui.py — titulos en la UI de perform. Idempotente; lo corre modulos.py al final de setup_ui.py.
#   Barra:  boton Titulos (gris · acento con el panel abierto · rojo "Al aire" con un titulo saliendo)
#   SHOW:   titulos_panel (se ve con show.Titulosver): preview de lo PREPARADO · AL AIRE · Cancion / Texto
#           libre / Creditos · texto libre · lista (control/titulos.txt, 12 a la vista) · ajustes rapidos.
#   Verde = preparado · rojo = al aire. Elegir solo PREPARA; AL AIRE lo mete y otro toque lo saca.
#   Clics:  uimod_titulos.elegir() (TITULOSVER · TITULO · TITAIRE).
U = op('/project2/ui_perform')
S = op('/project2/show')
L = "op('/project2/show/titulos/titulos_lib').module"
M = "op('/project2/ui_perform/uimod_titulos').module"      # absoluta: los botones viven dentro de titulos_panel
A = "(op('/project2/show/titulos/estado')['activo'] > 0)"
BG, SUP, CTRL = (0.07, 0.07, 0.08), (0.11, 0.11, 0.12), (0.17, 0.17, 0.18)
TXT, TXT2, ACENTO = (0.93, 0.93, 0.95), (0.60, 0.61, 0.64), (0.25, 0.78, 0.85)
ROJO = (1.0, 0.27, 0.23)
FILAS = 6                   # la lista: 2 columnas x 6 (del 13 en adelante, en el menu del hub)

ELEGIR = '''# uimod_titulos — clics y colores de titulos (lo escribe modulos/show_titulos/ui.py; no editar aqui)
VERDE, ROJO, CTRL = (0.19, 0.82, 0.35), (1.0, 0.27, 0.23), (0.17, 0.17, 0.18)


def elegir(tipo, dato):
    s = op('/project2/show')
    if s.op('titulos') is None or tipo not in ('TITULOSVER', 'TITULO', 'TITAIRE'):
        return False
    if tipo == 'TITULOSVER':
        s.par.Titulosver = not s.par.Titulosver.eval()
        if s.par.Titulosver.eval() and getattr(s.par, 'Setlistver', None) is not None:
            s.par.Setlistver = False        # setlist y titulos ocupan el mismo lugar
    elif tipo == 'TITULO':
        s.par.Titulo = dato                 # solo lo PREPARA
    else:
        s.par.Tituloaire = not s.par.Tituloaire.eval()
    return True


def _estado(clave):
    s = op('/project2/show')
    e = s.op('titulos/estado')
    nombres = list(s.par.Titulo.menuNames)
    i = nombres.index(clave) if clave in nombres else -2
    if e is not None and e['activo'] > 0 and int(e['clave']) == i:
        return 2                            # al aire
    return 1 if s.par.Titulo.eval() == clave else 0


def fondo(clave, k):
    return (CTRL, VERDE, ROJO)[_estado(clave)][k]


def tinta(clave, k):
    return ((0.60, 0.61, 0.64), (0.07, 0.07, 0.08), (1.0, 1.0, 1.0))[_estado(clave)][k]
'''


def txt(padre, nombre, x, y, w, h, texto, bg, size=14, tinta=TXT, negrita=False, expr=False, izq=False):
    t = padre.op(nombre)
    if t is not None:
        t.destroy()
    t = padre.create(textCOMP, nombre)
    t.par.x, t.par.y, t.par.w, t.par.h = x, y, w, h
    if expr:
        t.par.text.expr = texto
    else:
        t.par.text = texto
    if 'Inter' in t.par.font.menuNames:
        t.par.font = 'Inter'
    t.par.type = 'multiline'
    t.par.wordwrap = True
    t.par.fontsize.expr = ("%d if max([len(r) for r in str(me.par.text.eval()).split(chr(10))] or [0]) * %g <= me.par.w - 14 else %d"
                           % (size, size * 0.62, max(9, int(size * 0.72))))
    t.par.bold = negrita
    for k, c in enumerate('rgb'):
        getattr(t.par, 'bgcolor' + c).val = bg[k]
        getattr(t.par, 'fontcolor' + c).val = tinta[k]
    t.par.bgalpha = 1
    if izq:
        t.par.alignx = 'left'
    return t


def colores(o, fondo_expr=None, tinta_expr=None):
    for k, c in enumerate('rgb'):
        if fondo_expr:
            getattr(o.par, 'bgcolor' + c).expr = fondo_expr % k
        if tinta_expr:
            getattr(o.par, 'fontcolor' + c).expr = tinta_expr % k


def pars(padre, nombre, x, y, w, filas, scope):
    hp = filas * 23 + 8
    pc = padre.create(parameterCOMP, nombre)
    pc.par.x, pc.par.y, pc.par.w, pc.par.h = x, y - hp, w, hp
    pc.par.op.expr = "op('/project2/show')"
    pc.par.pagescope = 'Titulos'
    pc.par.parscope = scope
    pc.par.pagenames = False
    pc.par.builtin = False
    pc.par.custom = True
    pc.par.header = False
    return hp


if U is None or S is None or S.op('titulos') is None or U.op('titulo') is None:
    print('[--] show_titulos/ui: falta la UI de perform o el modulo; nada que hacer')
elif U.op('btn_titulosver') is not None:
    # ya corrio sobre esta UI (ya tomo su lugar en la barra): se rehace toda, y setup_ui.py vuelve a llamar a este
    _u = project.folder + '/builders/herramientas/setup_ui.py'
    exec(compile(open(_u, encoding='utf-8').read(), _u, 'exec'), dict(globals(), __file__=_u))
else:
    d = U.op('uimod_titulos') or U.create(textDAT, 'uimod_titulos')
    d.text = ELEGIR
    d.nodeX, d.nodeY = -600, -150

    # ── barra: boton Titulos junto a los chips ──
    tit = U.op('titulo')
    yb, hb = tit.par.y.eval() + 8, tit.par.h.eval() - 16
    bx = U.fetch('barra_x', tit.par.x.eval() + tit.par.w.eval() + 28, search=False)
    b = txt(U, 'btn_titulosver', bx - 104, yb, 96, hb, "'●  Al aire' if %s else 'Titulos'" % A, CTRL, 13, expr=True)
    tv = "bool(op('/project2/show').par.Titulosver)"
    for k, c in enumerate('rgb'):
        getattr(b.par, 'bgcolor' + c).expr = '%g if %s else (%g if %s else %g)' % (ROJO[k], A, ACENTO[k], tv, CTRL[k])
        getattr(b.par, 'fontcolor' + c).expr = '%g if (%s or %s) else %g' % ((1.0, 1.0, 1.0)[k], A, tv, TXT[k])
    b.store('tipo', 'TITULOSVER'); b.store('dato', '')
    U.store('barra_x', bx - 112)
    tit.par.w = max(60, bx - 112 - 8 - tit.par.x.eval())

    # ── panel en la columna SHOW ──
    ax, ay, aw, ah = U.fetch('show_area', [U.op('tit_show').par.x.eval(), 10, U.op('tit_show').par.w.eval(), 600], search=False)
    c = U.create(containerCOMP, 'titulos_panel')
    c.par.x, c.par.y, c.par.w, c.par.h = ax, ay, aw, ah
    for k, ch in enumerate('rgb'):
        getattr(c.par, 'bgcolor' + ch).val = BG[k]
    c.par.bgalpha = 1
    c.par.display.expr = tv
    c.par.layer = 10
    ph = 112
    pw = min(aw, int(ph * S.par.W.eval() / max(S.par.H.eval(), 1)))
    pv = c.create(containerCOMP, 'prev_titulo')
    pv.par.x, pv.par.y, pv.par.w, pv.par.h = (aw - pw) // 2, ah - ph, pw, ph
    pv.par.top.expr = "op('/project2/show/titulos/prev')"
    yy = ah - ph - 4
    txt(c, 'tit_listo', 0, yy - 26, aw, 26, "'Preparado  ·  ' + op('/project2/show').par.Titulopreparado.eval()", SUP, 12,
        tinta=TXT2, expr=True)
    yy -= 30
    wa = aw // 2
    b = txt(c, 'btn_tit_aire', 0, yy - 52, wa - 4, 52,
            "('Al aire  ·  ' + op('/project2/show').par.Tituloenaire.eval() + chr(10) + 'toca para quitar') if %s else 'AL AIRE'" % A,
            CTRL, 17, negrita=True, expr=True)
    for k, ch in enumerate('rgb'):
        getattr(b.par, 'bgcolor' + ch).expr = '%g if %s else %g' % (ROJO[k], A, (0.26, 0.09, 0.08)[k])
        getattr(b.par, 'fontcolor' + ch).expr = '%g if %s else %g' % ((1.0, 1.0, 1.0)[k], A, ROJO[k])
    b.store('tipo', 'TITAIRE'); b.store('dato', '')
    wb = (aw - wa) // 3
    for k, (clave, rot) in enumerate((('cancion', 'Cancion'), ('libre', 'Texto libre'), ('creditos', 'Creditos'))):
        b = txt(c, 'btn_tit_' + clave, wa + k * wb, yy - 52, wb - (4 if k < 2 else 0), 52, rot, CTRL, 13)
        colores(b, M + ".fondo('%s', %%d)" % clave, M + ".tinta('%s', %%d)" % clave)
        b.store('tipo', 'TITULO'); b.store('dato', clave)
    yy -= 56
    yy -= pars(c, 'par_tit_libre', 0, yy, aw, 1, 'Titulolibre') + 4
    rapido = 7 * 23 + 8
    alto = max(18, min(30, (yy - rapido - 8) // FILAS))
    wc = (aw - 4) // 2
    for i in range(1, 2 * FILAS + 1):
        col, fila = (i - 1) // FILAS, (i - 1) % FILAS
        b = txt(c, 'btn_tit_%d' % i, col * (wc + 4), yy - (fila + 1) * alto, wc, alto - 3,
                "'   %02d    ' + %s.etiqueta(%d)" % (i, L, i), CTRL, 12, expr=True, izq=True)
        colores(b, M + ".fondo('t%d', %%d)" % i, M + ".tinta('t%d', %%d)" % i)
        b.par.display.expr = '%d <= %s.total()' % (i, L)
        b.store('tipo', 'TITULO'); b.store('dato', 't%d' % i)
    yy -= FILAS * alto + 4
    pars(c, 'par_tit_rapido', 0, yy, aw, 7, 'Titanim Titduracion Titposicion Tittamano Titfuente Titpeso Titfuentearchivo')
    print('[ok] titulos en la UI: boton Titulos y panel (lista de %d)' % S.op('titulos/titulos_lib').module.total())
