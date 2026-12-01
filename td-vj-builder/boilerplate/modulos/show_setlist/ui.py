# show_setlist/ui.py — el setlist en la UI de perform. Idempotente; lo corre modulos.py al final de setup_ui.py.
#   Barra:  ● 03 / 28  LA LUNA   ·   Sigue · Golden Choice      [Setlist]
#   SHOW:   panel setlist_panel (se ve con show.Setlistver): Anterior · cancion actual · Siguiente y la lista
#           (clic = ir a esa cancion). La fila actual lleva el color de su bloque.
#   Clics:  uimod_setlist.elegir() (CANCION · CANCIONANT · CANCIONSIG · SETLISTVER).
# Si cambia el NUMERO de canciones, setlist_lib pide rehacer la UI sola.
U = op('/project2/ui_perform')
S = op('/project2/show')
L = "op('/project2/show/setlist_lib').module"
BG, SUP, CTRL = (0.07, 0.07, 0.08), (0.11, 0.11, 0.12), (0.17, 0.17, 0.18)
TXT, TXT2, ACENTO = (0.93, 0.93, 0.95), (0.60, 0.61, 0.64), (0.25, 0.78, 0.85)

ELEGIR = '''# uimod_setlist — clics del setlist (lo escribe modulos/show_setlist/ui.py; no editar aqui)
def elegir(tipo, dato):
    s = op('/project2/show')
    m = s.op('setlist_lib')
    if tipo in ('CUEGUARDAR', 'CUEPONER', 'CUEAUTO'):          # cues por cancion (builders/herramientas/setlist_cues.py)
        c = s.op('cues_lib')
        if c is None:
            return False
        if tipo == 'CUEAUTO':
            s.par.Cueauto = not s.par.Cueauto.eval()
        else:
            (c.module.guardar if tipo == 'CUEGUARDAR' else c.module.poner)()
        return True
    bl = s.op('bloques_lib')
    if tipo == 'PINCEL' and bl is not None:                     # elegir / soltar bloque para pintar canciones
        bl.module.pincel_toca(dato)
        return True
    if m is None or tipo not in ('CANCION', 'CANCIONANT', 'CANCIONSIG', 'SETLISTVER'):
        return False
    if tipo == 'SETLISTVER':
        s.par.Setlistver = not s.par.Setlistver.eval()
        if s.par.Setlistver.eval() and getattr(s.par, 'Titulosver', None) is not None:
            s.par.Titulosver = False        # titulos y setlist ocupan el mismo lugar
    elif tipo == 'CANCION':
        if bl is not None and bl.module.pincel():
            bl.module.asignar(int(dato), bl.module.pincel())  # con pincel: la cancion entra a ese bloque
        else:
            m.module.ir(int(dato))
    else:
        m.module.mover(1 if tipo == 'CANCIONSIG' else -1)
    return True
'''


BLOQUES = r'''# bloques_lib — bloques de color del setlist: pincel desde la UI (lo escribe modulos/show_setlist/ui.py)
SIN = '-'                     # pincel QUITAR


def L():
    return op('setlist_lib').module


def lista():
    # bloques en orden de aparicion (+ el que se esta creando con NUEVO)
    out = []
    for i in range(1, L().total() + 1):
        b = L().bloque(i)
        if b and b not in out:
            out.append(b)
    p = pincel()
    if p and p != SIN and p not in out:
        out.append(p)
    return out


def color_de(b):
    if not b:
        return L().SIN_BLOQUE
    return L().PALETA[lista().index(b) % len(L().PALETA)] if b in lista() else L().SIN_BLOQUE


def pincel():
    return parent().fetch('pincel', '', search=False)


def pincel_toca(dato):
    # dato: 'slot:i' (chip i: su bloque, o + NUEVO) · '-' quitar. Picar el mismo otra vez suelta el pincel.
    if str(dato).startswith('slot:'):
        dato = chip(int(str(dato)[5:])) or '+'
    if dato == '+':
        k = len([b for b in lista() if b != pincel()]) + 1
        dato = 'bloque%d' % k
        while dato in lista():
            k += 1
            dato = 'bloque%d' % k
    parent().store('pincel', '' if pincel() == dato else dato)


def asignar(n, bloque):
    t = op('setlist_txt')
    lineas = t.text.split(chr(10))
    k = 0
    for i, ln in enumerate(lineas):
        x = ln.strip()
        if not x or x.startswith('#'):
            continue
        k += 1
        if k == int(n):
            nombre = x.split('|')[0].strip()
            lineas[i] = nombre if bloque in ('', SIN) else '%s | %s' % (nombre, bloque)
            break
    t.text = chr(10).join(lineas)      # syncfile: se escribe en control/setlist.txt
    L().cargar()


def fondo(n, k):
    # actual: color lleno de su bloque · las demas: tinte de su bloque (gris si no tienen)
    c = color_de(L().bloque(n))
    if L().actual() == int(n):
        return c[k]
    g = (0.17, 0.17, 0.18)[k]
    return g + (c[k] - g) * (0.32 if L().bloque(n) else 0.0)


def chip(i):
    b = lista()
    return b[i] if i < len(b) else ''


def chip_txt(i):
    b = chip(i)
    if b:
        return b.upper()
    return '+ NUEVO' if i == len(lista()) else ''


def chip_fondo(i, k):
    b = chip(i)
    if not b:
        return (0.17, 0.17, 0.18)[k]
    c = color_de(b)
    return c[k] if pincel() == b else (0.17, 0.17, 0.18)[k] + (c[k] - (0.17, 0.17, 0.18)[k]) * 0.35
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


if U is None or S is None or S.op('setlist_lib') is None or U.op('titulo') is None:
    print('[--] show_setlist/ui: falta la UI de perform o el modulo; nada que hacer')
elif U.op('bar_cancion') is not None:
    # ya corrio sobre esta UI (el titulo ya se recorrio): se rehace toda, y setup_ui.py vuelve a llamar a este
    _u = project.folder + '/builders/herramientas/setup_ui.py'
    exec(compile(open(_u, encoding='utf-8').read(), _u, 'exec'), dict(globals(), __file__=_u))
else:
    lib = S.op('setlist_lib').module
    d = U.op('uimod_setlist') or U.create(textDAT, 'uimod_setlist')
    d.text = ELEGIR
    d.nodeX, d.nodeY = -600, 0

    # ── barra: cancion actual + la que sigue a la izquierda, boton Setlist junto a los chips ──
    tit = U.op('titulo')
    th = tit.par.h.eval()
    yb, hb = tit.par.y.eval() + 8, th - 16
    bx = U.fetch('barra_x', tit.par.x.eval() + tit.par.w.eval() + 28, search=False)
    b = txt(U, 'btn_setlistver', bx - 104, yb, 96, hb, 'Setlist', CTRL, 13)
    for k, c in enumerate('rgb'):
        getattr(b.par, 'bgcolor' + c).expr = "%g if op('/project2/show').par.Setlistver else %g" % (ACENTO[k], CTRL[k])
        getattr(b.par, 'fontcolor' + c).expr = "%g if op('/project2/show').par.Setlistver else %g" % ((1.0, 1.0, 1.0)[k], TXT[k])
    b.store('tipo', 'SETLISTVER'); b.store('dato', '')
    U.store('barra_x', bx - 112)
    x0 = tit.par.x.eval()
    dot = txt(U, 'bar_bloque', x0, tit.par.y.eval(), 22, th, '●', BG, 16)
    colores(dot, None, L + '.color(' + L + '.actual())[%d]')
    can = txt(U, 'bar_cancion', x0 + 24, tit.par.y.eval(), 300, th, L + '.barra()', BG, 18, negrita=True, expr=True, izq=True)
    sig = txt(U, 'bar_sigue', x0 + 330, tit.par.y.eval(), 210, th, L + '.sigue()', BG, 12, tinta=TXT2, expr=True, izq=True)
    for o in (can, sig):                 # picarle a la cancion abre / cierra el panel del Setlist (como el boton)
        o.store('tipo', 'SETLISTVER'); o.store('dato', '')
    # el resto del titulo se recorre y queda chico, sin el nombre del proyecto (la cancion ocupa su lugar):
    # un renglon por cosa (canal del Beatstep, master, grabando), solo si aplica
    viejo = tit.par.text.expr
    nombre = "'%s'" % project.name.replace('.toe', '')
    if viejo.startswith(nombre):
        tit.par.text.expr = "(%s).strip(' ·').replace('   ·   ', chr(10))" % ("''" + viejo[len(nombre):])
    tit.par.fontsize.expr = ''
    tit.par.fontsize = 10
    tit.par.bold = False
    for k, ch in enumerate('rgb'):
        getattr(tit.par, 'fontcolor' + ch).val = TXT2[k]
    tit.par.x = x0 + 552
    tit.par.w = max(60, bx - 112 - 8 - tit.par.x.eval())

    # ── panel del setlist en la columna SHOW (debajo de BLACKOUT, encima de los controles) ──
    ax, ay, aw, ah = U.fetch('show_area', [U.op('tit_show').par.x.eval(), 10, U.op('tit_show').par.w.eval(), 600], search=False)
    c = U.create(containerCOMP, 'setlist_panel')
    c.par.x, c.par.y, c.par.w, c.par.h = ax, ay, aw, ah
    for k, ch in enumerate('rgb'):
        getattr(c.par, 'bgcolor' + ch).val = BG[k]
    c.par.bgalpha = 1
    c.par.display.expr = "bool(op('/project2/show').par.Setlistver)"
    c.par.layer = 10                                       # encima del panel de parametros del hub
    cab = 50
    b = txt(c, 'btn_setant', 0, ah - cab, 120, cab - 8, '‹  Anterior', CTRL, 13)
    b.store('tipo', 'CANCIONANT'); b.store('dato', '')
    b = txt(c, 'btn_setsig', aw - 120, ah - cab, 120, cab - 8, 'Siguiente  ›', ACENTO, 13, tinta=(1.0, 1.0, 1.0), negrita=True)
    b.store('tipo', 'CANCIONSIG'); b.store('dato', '')
    txt(c, 'set_actual', 126, ah - cab, aw - 252, cab - 8, L + '.barra()', SUP, 16, negrita=True, expr=True)
    n = lib.total()
    # pie: cues por cancion (si estan instaladas): GUARDAR CUE · PONER · AUTO
    pie = 0
    if S.op('cues_lib') is not None:
        pie = 46
        CL = "op('/project2/show/cues_lib').module"
        wb = (aw - 8) // 4
        b = txt(c, 'btn_cueguardar', 0, 0, wb * 2, 40, CL + '.texto_guardar() if absTime.frame >= 0 else ""', ACENTO, 13,
                tinta=(1.0, 1.0, 1.0), negrita=True, expr=True)
        b.store('tipo', 'CUEGUARDAR'); b.store('dato', '')
        b = txt(c, 'btn_cueponer', wb * 2 + 4, 0, wb, 40, 'PONER CUE', CTRL, 13)
        b.store('tipo', 'CUEPONER'); b.store('dato', '')
        b = txt(c, 'btn_cueauto', wb * 3 + 8, 0, wb, 40, "'AUTO  ' + ('ON' if op('/project2/show').par.Cueauto else 'OFF')", CTRL, 13, expr=True)
        colores(b, "(%s if op('/project2/show').par.Cueauto else %s)[%%d]" % (str(ACENTO), str(CTRL)), None)
        b.store('tipo', 'CUEAUTO'); b.store('dato', '')
    # PINCEL de bloques (arriba de las cues): elegir bloque y picar canciones; QUITAR = sin bloque; + NUEVO = otro color
    bdat = S.op('bloques_lib') or S.create(textDAT, 'bloques_lib')
    bdat.text = BLOQUES
    bdat.nodeX, bdat.nodeY = -400, -1450
    BLM = "op('/project2/show/bloques_lib').module"
    yb = pie
    ncol = 7
    wb = (aw - (ncol - 1) * 4) // ncol
    txt(c, 'lab_pincel', 0, yb + 34, aw, 18, "'BLOQUES  ·  elige uno y pica canciones (otra vez = soltar)' if not %s.pincel() else 'PINTANDO: ' + %s.pincel().upper() + '   ·   pica canciones'" % (BLM, BLM),
        BG, 11, tinta=(0.60, 0.61, 0.64), expr=True, izq=True)
    for i in range(ncol - 1):
        ch = txt(c, 'btn_pincel_%d' % i, i * (wb + 4), yb, wb, 32, BLM + '.chip_txt(%d)' % i, CTRL, 11, expr=True)
        colores(ch, BLM + '.chip_fondo(%d, %%d)' % i, None)
        ch.par.display.expr = "%s.chip_txt(%d) != ''" % (BLM, i)
        ch.store('tipo', 'PINCEL')
        ch.par.text.expr = BLM + '.chip_txt(%d)' % i
        ch.store('dato', 'slot:%d' % i)
    q = txt(c, 'btn_pincel_quitar', (ncol - 1) * (wb + 4), yb, wb, 32, 'QUITAR', CTRL, 11)
    colores(q, "((0.55, 0.12, 0.12) if %s.pincel() == '-' else (0.17, 0.17, 0.18))[%%d]" % BLM, None)
    q.store('tipo', 'PINCEL'); q.store('dato', '-')
    pie += 56
    # lugares de sobra (las canciones que se agreguen despues aparecen solas, sin rehacer la UI);
    # cada boton solo se ve si existe su cancion
    lugares = max(n + 8, 16)
    filas = (lugares + 1) // 2
    alto = max(18, min(38, (ah - cab - 6 - pie) // filas))
    marca = (" + (op('/project2/show/cues_lib').module.marca(%d) if op('/project2/show/cues_lib') is not None else '')"
             if pie else '')
    wc = (aw - 4) // 2
    for i in range(1, lugares + 1):
        col, fila = (i - 1) // filas, (i - 1) % filas
        b = txt(c, 'btn_set_%d' % i, col * (wc + 4), ah - cab - 4 - (fila + 1) * alto, wc, alto - 3,
                "'   %02d    ' + %s.nombre(%d)" % (i, L, i) + (marca % i if marca else ''), CTRL, 12 if alto < 30 else 13, expr=True, izq=True)
        colores(b, "op('/project2/show/bloques_lib').module.fondo(%d, %%d)" % i, L + '.tinta(%d, %%d)' % i)
        b.par.display.expr = '%d <= %s.total()' % (i, L)
        b.store('tipo', 'CANCION'); b.store('dato', str(i))
    print('[ok] setlist en la UI: %d canciones · barra y panel (Setlist)' % n)
