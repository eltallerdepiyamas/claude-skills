# ui_panel_gl.py — panel de parametros de la UI de perform DIBUJADO POR SHADER (2026-12-01, UI_LAB, parte 1).
# En vez del Parameter COMP gris de TD: una pasada de GLSL (shaders/ui/panel.frag) + 4 Text TOP (etiquetas,
# valores, titulos, texto sobre lo activo). Los datos salen cada cuadro de un Script CHOP (lee los mismos
# parametros que el panel viejo: ui_lib.paginas / ui_lib.todos = secciones, ocultos, menus de paleta).
# El mouse: un solo container encima (pgl_<col>) con un Panel Execute (fila picada -> slider / switch / boton / menu).
# El panel viejo (par_<col>) se queda escondido, no se borra: QUITAR = True regresa al panel de TD.
#
#   TEMA = 'apple' | 'google'   (solo cambia colores y formas: el layout es el mismo)
#   COLUMNAS = ['VISUAL']       parte 1: solo VISUAL; despues ESCENA / FX
try:
    QUITAR
except NameError:
    QUITAR = False
#   TEMA = 'clasico' -> los paneles nativos de TD (el gris de antes), como opcion.
# La eleccion se guarda en /project2/show (store 'ui_tema_paneles') para que sobreviva cuando se rehace la UI.
_S = op('/project2/show')
try:
    TEMA
except NameError:
    # 2026-12-01 (decision del usuario): la PLANTILLA nace con el panel TRADICIONAL de TD ('clasico').
    # El PLANO es su "look de VJ": se pide por show en proyecto.json -> "ui_tema": "plano" (o 'google' / 'apple').
    _tema_json = None
    try:
        import json as _j
        _tema_json = _j.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('ui_tema')
    except Exception:
        pass
    TEMA = (_S.fetch('ui_tema_paneles', None, search=False) if _S is not None else None) or _tema_json or 'clasico'
if _S is not None:
    _S.store('ui_tema_paneles', TEMA)
if TEMA == 'clasico':
    QUITAR = True
# paneles: nombre -> (panel viejo de TD, color de su columna, modo LISTA)
#   columnas (VISUAL / ESCENA / FX): las paginas del pad al aire, con pestanas
#   LISTA (EN VIVO): los parametros sueltos del hub que diga el parscope del panel viejo, sin pestanas, filas compactas
PANELES = {'VISUAL': ('par_visual', 'VISUAL', False), 'ESCENA': ('par_escena', 'ESCENA', False),
           'FX': ('par_fx', 'FX', False),
           'AUDIO_NIVEL': ('par_show_audio_nivel', 'SHOW', True), 'AUDIO_GOLPES': ('par_show_audio_golpes', 'SHOW', True)}
COLUMNAS = [c for c, (v, _a, _l) in PANELES.items() if op('/project2/ui_perform/' + v) is not None]

U = op('/project2/ui_perform')
SHADER = 'shaders/ui/panel.frag'
ROW, PADTOP, PAD, LABW, VALW = 26, 16, 20, 196, 60      # con la tarjeta: el contenido queda adentro de su borde
PAGINA = (0.07, 0.07, 0.08)                              # = BG de setup_ui.py (fondo de la app)

TEMAS = {
    # PLANO (2026-12-01, el elegido): el lenguaje propio de la UI, como la pestana MEZCLA y la barra de arriba:
    # bloques rectos a todo lo ancho, barras llenas con el nombre y el valor ADENTRO, switch = bloque que se llena,
    # menus y pestanas = botones rectos con el elegido en el color de la columna. Toda la fila es zona de toque.
    'plano': dict(estilo=2, row=32, margen=4.0, card_r=0.0, bg=(0.09, 0.09, 0.10), ctrl=(0.17, 0.17, 0.18),
                  knob=(0.96, 0.96, 0.97), txt=(0.93, 0.93, 0.95), txt2=(0.72, 0.72, 0.76), txt3=(0.60, 0.61, 0.64),
                  sobre=(1.0, 1.0, 1.0), linea=(0.26, 0.26, 0.28), tonal=None, radio=0.0, track=6.0, acento_claro=0.0,
                  fuente=13, fuente_tit=11),
    # Apple (modo oscuro): fondo neutro, color solo en lo activo, rieles delgados, tirador blanco, segmented control
    'apple': dict(estilo=0, row=26, margen=4.0, card_r=12.0, bg=(0.12, 0.12, 0.13), ctrl=(0.23, 0.23, 0.25), knob=(0.96, 0.96, 0.97),
                  txt=(0.80, 0.80, 0.84), txt2=(0.56, 0.56, 0.60), txt3=(0.50, 0.50, 0.54), sobre=(1.0, 1.0, 1.0),
                  linea=(0.20, 0.20, 0.22), tonal=(0.20, 0.20, 0.22), radio=1.0, track=6.0, acento_claro=0.0,
                  fuente=12, fuente_tit=10),
    # Google (Material 3, oscuro): riel grueso partido con tirador de barra, switch 52x32, botones segmentados con
    # contorno, rellenos tonales; el acento es la version clara del color de la columna (primary en tema oscuro)
    'google': dict(estilo=1, row=32, margen=4.0, card_r=16.0, bg=(0.13, 0.12, 0.15), ctrl=(0.25, 0.23, 0.29), knob=(0.15, 0.06, 0.30),
                   txt=(0.90, 0.88, 0.91), txt2=(0.79, 0.77, 0.82), txt3=(0.79, 0.77, 0.82), sobre=(0.92, 0.87, 0.98),
                   # radio 0 (2026-12-01, pedido del usuario): todo recto, como los botones / pestanas del resto de la UI
                   linea=(0.58, 0.56, 0.60), tonal=(0.29, 0.27, 0.35), radio=0.0, track=16.0, acento_claro=0.45,
                   fuente=13, fuente_tit=11),
}
ACENTO = {'VISUAL': (0.71, 0.37, 0.96), 'ESCENA': (0.04, 0.52, 1.0), 'FX': (0.04, 0.52, 1.0),
          'SHOW': (0.25, 0.78, 0.85)}

LIB = r'''# pgl_lib — panel de parametros por shader (lo escribe builders/herramientas/ui_panel_gl.py; no editar aqui)
TIPOS = {'Header': 1, 'Float': 2, 'Int': 2, 'Toggle': 3, 'Pulse': 4, 'Momentary': 4, 'Menu': 5, 'StrMenu': 5}
OCULTA_PAGINA = {'Salida', 'Secuencia'}
# lo que dice la pestaña (en la UI se dice ESCENA: "Layout" es termino interno)
NOMBRE_PAGINA = {'Layout': 'Escena', 'Filter': 'Efecto', 'Visual': 'Visual', 'Audio': 'Audio'}


def _ui():
    return parent()


def _lista(col):
    """Modo LISTA (paneles sueltos del hub, p. ej. EN VIVO): (ruta del operador, patrones de parametros) o None."""
    c = _ui().op('pgl_' + col.lower())
    return c.fetch('lista', None, search=False) if c is not None else None


def _base(col):
    l = _lista(col)
    if l:
        return op(l[0])
    return _ui().op('ui_lib').module.activo(col)


def _pagina_rol(col):
    return {'VISUAL': 'Visual', 'ESCENA': 'Layout', 'FX': 'Filter'}[col]


def filas(col):
    """[(tipo, nombre, par, etiqueta)] de la pagina elegida del pad al aire + la fila de pestanas.
    En modo LISTA: los parametros que digan los patrones, en el orden de su pagina, sin pestanas."""
    o = _base(col)
    if o is None:
        return [], [], None
    l = _lista(col)
    if l:
        out = []
        for p in o.pars(*l[1].split()):
            if not p.isCustom or p.name != p.tuplet[0].name:
                continue
            t = TIPOS.get(p.style)
            if t is not None:
                out.append((t, p.name, p, p.label))
        orden = {p.name: i for i, p in enumerate(o.customPars)}
        out.sort(key=lambda f: orden.get(f[1], 0))
        return out, [], None
    lib = _ui().op('ui_lib').module
    pags = [p for p in lib.paginas(o, _pagina_rol(col)).split() if p not in OCULTA_PAGINA]
    pags = [p for p in pags if any(g.name == p for g in o.customPages)]
    c = _ui().op('pgl_' + col.lower())
    elegida = c.fetch('pagina', pags[0] if pags else '', search=False) if c is not None else ''
    if elegida not in pags and pags:
        elegida = pags[0]
    visibles = set(lib.todos(o, _pagina_rol(col)).split())
    out = [(6, 'TABS', None, '')]
    pg = next((g for g in o.customPages if g.name == elegida), None)
    for p in (pg.pars if pg is not None else []):
        if p.tupletName not in visibles or p.name != p.tuplet[0].name:
            continue
        t = TIPOS.get(p.style)
        if t is None:
            continue
        out.append((t, p.name, p, p.label))
    return out, pags, elegida


def _norm(p):
    lo, hi = p.normMin, p.normMax
    if hi == lo:
        return 0.0
    return max(0.0, min(1.0, (float(p.eval()) - lo) / (hi - lo)))


def _empuje(o, p):
    """Cuanto suma el audio a este slider (0-1 del rango): solo el slot que es Audiotarget."""
    try:
        if o.par.Audiotarget.eval() == p.name and o.par.Audioreact.eval():
            return max(0.0, min(1.0, float(o.par.Energy.eval())))
    except Exception:
        pass
    return 0.0


def _txt_valor(p):
    v = p.eval()
    if p.style == 'Int':
        return str(int(v))
    if p.style == 'Float':
        return ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) < 1000 else '%d' % v
    return ''


def _spec(d, filas_txt):
    """Reescribe la tabla del Text TOP solo si cambio (asi el texto no se re-rinde cada cuadro)."""
    clave = repr(filas_txt)
    if d.fetch('clave', None, search=False) == clave:
        return
    d.store('clave', clave)
    d.clear()
    d.appendRow(['x', 'y', 'text'])
    for x, y, t in filas_txt:
        d.appendRow([int(x), int(y), t])


def cook(s, col):
    c = _ui().op('pgl_' + col.lower())
    g = c.fetch('geo', None, search=False) if c is not None else None
    s.clear()
    if g is None:
        return
    W, H, ROW, PADTOP, PAD, TX0, TX1, FS, FST = g
    PL = c.fetch('estilo', 1, search=False) == 2          # PLANO: nombre y valor van ADENTRO de la barra
    o = _base(col)
    fl, pags, elegida = filas(col)
    c.store('filas', [(t, n) for t, n, _p, _l in fl])
    s.numSamples = max(1, len(fl))
    ch = [s.appendChan(n) for n in ('tipo', 'val', 'aud', 'opc')]
    lab, val, tit, sob = [], [], [], []
    for i, (t, n, p, l) in enumerate(fl):
        yb = H - (PADTOP + i * ROW + ROW * 0.5) - FS * 0.36       # linea base del texto, centrado en la fila
        v = a = o_ = 0.0
        if t == 6:                                                 # pestanas de pagina
            o_ = len(pags)
            v = pags.index(elegida) if elegida in pags else 0
            w = (W - 2 * PAD) / max(1, o_)
            for k, pg in enumerate(pags):
                pg = NOMBRE_PAGINA.get(pg, pg)
                (sob if k == v else lab).append((PAD + w * k + w * 0.5 - len(pg) * FS * 0.29, yb, pg))
        elif t == 1:
            tit.append((PAD, yb - 2, l.upper()))
        else:
            adentro = PL and t in (2, 3, 4)                        # PLANO: el nombre va dentro del bloque
            xl = PAD + 12 if adentro else PAD
            cabe = int(((W - 2 * PAD - 90) if adentro else (TX0 - PAD - 10)) / (FS * 0.66))   # (medido: ~0.65 x tamano)
            lab.append((xl, yb, l if len(l) <= cabe else l[:max(3, cabe - 1)].rstrip() + '…'))
            if t == 2:
                v, a = _norm(p), _empuje(o, p)
                tv = _txt_valor(p)
                val.append((W - PAD - (12 if PL else 0) - len(tv) * FS * 0.62, yb, tv))
            elif t == 3:
                v = 1.0 if p.eval() else 0.0
                if PL:
                    tv = 'ON' if v else 'OFF'
                    (sob if v else val).append((W - PAD - 12 - len(tv) * FS * 0.62, yb, tv))
            elif t == 4 and not PL:
                lab.append((TX0 + 60 - len(l) * FS * 0.28, yb, l))
            elif t == 5:
                opciones = list(p.menuLabels)
                o_ = len(opciones)
                v = p.menuIndex
                if o_ <= 5:
                    w = (TX1 - TX0) / max(1, o_)
                    for k, txt in enumerate(opciones):
                        cab = int((w - 10) / (FS * 0.66))           # medido: ~0.65 x tamano por letra
                        txt = txt if len(txt) <= cab else txt[:max(2, cab - 1)].rstrip() + '…'
                        (sob if k == v else lab).append((TX0 + w * k + w * 0.5 - len(txt) * FS * 0.33, yb, txt))
                else:                                              # muchos: un campo con el elegido (clic = siguiente)
                    o_, v = 1, 0
                    sob.append((TX0 + 10, yb, '%s  ›' % opciones[p.menuIndex]))
        for cc, x in zip(ch, (t, v, a, o_)):
            cc[i] = x
    _spec(_ui().op('pgl_%s_lab_d' % col.lower()), lab)
    _spec(_ui().op('pgl_%s_val_d' % col.lower()), val)
    _spec(_ui().op('pgl_%s_tit_d' % col.lower()), tit)
    _spec(_ui().op('pgl_%s_sob_d' % col.lower()), sob)


# ── mouse ──
def _fila(c, v):
    W, H, ROW, PADTOP, PAD, TX0, TX1, FS, FST = c.fetch('geo')
    i = int(((1.0 - v) * H - PADTOP) // ROW)
    fl = c.fetch('filas', [], search=False)
    return (i, fl[i]) if 0 <= i < len(fl) else (None, None)


def picar(c, col):
    W, H, ROW, PADTOP, PAD, TX0, TX1, FS, FST = c.fetch('geo')
    i, f = _fila(c, c.panel.v.val)
    c.store('arrastra', None)
    if f is None:
        return
    t, n = f
    x = c.panel.u.val * W
    o = _base(col)
    if t == 6:
        fl, pags, elegida = filas(col)
        if pags:
            k = int((x - PAD) / ((W - 2 * PAD) / len(pags)))
            c.store('pagina', pags[max(0, min(len(pags) - 1, k))])
        return
    p = getattr(o.par, n, None) if o is not None else None
    if p is None:
        return
    if t == 2:
        c.store('arrastra', n)
        arrastrar(c, col)
    elif t == 3:
        p.val = not p.eval()
    elif t == 4:
        p.pulse()
    elif t == 5:
        nn = len(p.menuNames)
        if nn <= 5:
            k = int((x - TX0) / ((TX1 - TX0) / nn))
            if 0 <= k < nn:
                p.menuIndex = k
        else:
            p.menuIndex = (p.menuIndex + 1) % nn


def arrastrar(c, col):
    n = c.fetch('arrastra', None, search=False)
    if not n or not c.panel.lselect.val:
        return
    W, H, ROW, PADTOP, PAD, TX0, TX1, FS, FST = c.fetch('geo')
    o = _base(col)
    p = getattr(o.par, n, None) if o is not None else None
    if p is None or p.readOnly or p.mode != ParMode.CONSTANT:
        return
    x0, x1 = (PAD, W - PAD) if c.fetch('estilo', 1, search=False) == 2 else (TX0, TX1)   # PLANO: barra a todo lo ancho
    f = max(0.0, min(1.0, (c.panel.u.val * W - x0) / (x1 - x0)))
    v = p.normMin + f * (p.normMax - p.normMin)
    p.val = int(round(v)) if p.style == 'Int' else v
'''

CALLBACKS_SCRIPT = '''# pgl: datos del panel por shader (pgl_lib.cook)
def onCook(scriptOp):
    op('pgl_lib').module.cook(scriptOp, %r)
    return
'''

CALLBACKS_PANEL = '''# pgl: mouse del panel por shader (pgl_lib.picar / arrastrar)
def onOffToOn(panelValue):
    if panelValue.name == 'lselect':
        op('pgl_lib').module.picar(panelValue.owner, %r)
    return

def onValueChange(panelValue, prev):
    if panelValue.name == 'u':
        op('pgl_lib').module.arrastrar(panelValue.owner, %r)
    return
'''


def _fuente(t):
    fp = getattr(t.par, 'font', None)
    if fp is not None:
        fp.val = 'Inter' if 'Inter' in fp.menuNames else 'Segoe UI'


def _texto(nombre, w, h, fs, d, x, y):
    t = U.op(nombre) or U.create(textTOP, nombre)
    t.par.outputresolution = 'custom'
    t.par.resolutionw, t.par.resolutionh = w, h
    t.par.specdat = d
    t.par.fontsizex = fs
    _fuente(t)
    t.par.fontcolorr = t.par.fontcolorg = t.par.fontcolorb = 1.0
    t.par.fontalpha = 1.0
    t.par.bgalpha = 0.0
    t.nodeX, t.nodeY = x, y
    return t


def montar(col):
    k = col.lower()
    nom_viejo, col_acento, es_lista = PANELES[col]
    viejo = U.op(nom_viejo)
    if viejo is None:
        print('[--] ui_panel_gl: no hay %s' % nom_viejo)
        return
    T = TEMAS[TEMA]
    x, y, w, h = int(viejo.par.x.eval()), int(viejo.par.y.eval()), int(viejo.par.w.eval()), int(viejo.par.h.eval())
    lista, padtop, labw = None, PADTOP, LABW
    if es_lista:                     # EN VIVO: panel chico con parametros sueltos del hub
        o = viejo.par.op.eval()
        lista = (o.path, viejo.par.parscope.eval())
        n = max(1, len([p for p in o.pars(*lista[1].split()) if p.isCustom and p.name == p.tuplet[0].name]))
        padtop, labw = 10, 345
        # filas de tamaño normal (tactil): el panel crece hacia ABAJO y lo que esta debajo en EN VIVO se recorre
        h_nuevo = 2 * padtop + n * T['row']
        delta = h_nuevo - h
        if delta > 0:
            abajo = y                                   # TD cuenta y desde abajo: lo de debajo tiene y + h <= y
            for o2 in U.children:
                if (o2.isPanel and o2 is not viejo and o2.par.y.mode == ParMode.CONSTANT
                        and ('tab_show_audio' in o2.tags or o2.name.startswith('par_show_audio'))
                        and o2.par.y.eval() + o2.par.h.eval() <= abajo + 1):
                    o2.par.y = o2.par.y.eval() - delta
            y -= delta
            h = h_nuevo
            viejo.par.y, viejo.par.h = y, h             # al volver a correr: delta 0 (no crece dos veces)
    X0, Y0 = -1600, -300 - 600 * COLUMNAS.index(col)
    lib = U.op('pgl_lib') or U.create(textDAT, 'pgl_lib')
    lib.text = LIB
    lib.nodeX, lib.nodeY = X0 - 200, Y0
    # datos (Script CHOP cada cuadro) -> textura N x 1
    sc = U.op('pgl_%s_datos' % k) or U.create(scriptCHOP, 'pgl_%s_datos' % k)
    cb = U.op('pgl_%s_datos_cb' % k) or U.create(textDAT, 'pgl_%s_datos_cb' % k)
    cb.text = CALLBACKS_SCRIPT % col
    sc.par.callbacks = cb
    if hasattr(sc.par, 'timeslice'):
        sc.par.timeslice = False
    sc.nodeX, sc.nodeY, cb.nodeX, cb.nodeY = X0, Y0, X0, Y0 - 120
    ct = U.op('pgl_%s_tex' % k) or U.create(choptoTOP, 'pgl_%s_tex' % k)
    ct.par.chop = sc
    for pn, pv in (('dataformat', 'rgba'), ('format', 'rgba32float')):
        try:
            setattr(ct.par, pn, pv)
        except Exception as e:
            print('[aviso] pgl %s.%s: %s' % (ct.name, pn, e))
    ct.nodeX, ct.nodeY = X0 + 200, Y0
    # que cocine cada cuadro aunque nadie le pida (los valores cambian por MIDI / audio)
    ex = U.op('pgl_%s_tick' % k) or U.create(executeDAT, 'pgl_%s_tick' % k)
    # solo si el panel se ve (ESCENA / FX comparten lugar: el de la pestaña escondida no gasta)
    ex.text = ("def onFrameStart(frame):\n    if op(%r).par.display.eval():\n        op(%r).cook(force=True)\n    return\n"
               % ('pgl_' + k, sc.name))
    ex.par.framestart = True
    ex.par.active = True
    ex.nodeX, ex.nodeY = X0, Y0 - 240
    # texto
    tops = []
    for parte, fs in (('lab', T['fuente']), ('val', T['fuente']), ('tit', T['fuente_tit']), ('sob', T['fuente'])):
        d = U.op('pgl_%s_%s_d' % (k, parte)) or U.create(tableDAT, 'pgl_%s_%s_d' % (k, parte))
        d.nodeX, d.nodeY = X0 + 200, Y0 - 120 - 100 * len(tops)
        tops.append(_texto('pgl_%s_%s' % (k, parte), w, h, fs, d, X0 + 400, Y0 - 120 - 100 * len(tops)))
    # shader
    g = U.op('pgl_%s_glsl' % k) or U.create(glslTOP, 'pgl_%s_glsl' % k)
    fd = U.op('pgl_frag') or U.create(textDAT, 'pgl_frag')
    fd.text = open(project.folder + '/' + SHADER, encoding='utf-8').read()
    fd.nodeX, fd.nodeY = X0 - 200, Y0 - 120
    g.par.pixeldat = fd
    g.par.outputresolution = 'custom'
    g.par.resolutionw, g.par.resolutionh = w, h
    # el GLSL TOP de TD 2023 acepta 3 entradas: los 4 textos van empacados en una sola imagen (un canal cada uno)
    rp = U.op('pgl_%s_textos' % k) or U.create(reorderTOP, 'pgl_%s_textos' % k)
    rp.setInputs(tops)
    for canal, n in zip(('red', 'green', 'blue', 'alpha'), (1, 2, 3, 4)):
        setattr(rp.par, 'output' + canal, 'input%d' % n)        # R etiquetas · G valores · B titulos · A sobre acento
        setattr(rp.par, 'output%schan' % canal, 'alpha')
    rp.nodeX, rp.nodeY = X0 + 400, Y0
    g.setInputs([ct, rp])                      # 0 datos · 1 textos empacados
    g.nodeX, g.nodeY = X0 + 600, Y0
    tx0, tx1 = PAD + labw, w - PAD - (0 if T['estilo'] == 2 else VALW)    # PLANO: el valor va adentro de la barra
    row = T['row']
    acento = tuple(c + (1.0 - c) * T['acento_claro'] for c in ACENTO[col_acento])
    uni = [('uRes', (w, h)), ('uN', ("op('%s').numSamples" % sc.name,)), ('uRow', (row,)), ('uPadTop', (padtop,)),
           ('uPad', (PAD,)), ('uTX0', (tx0,)), ('uTX1', (tx1,)), ('uTime', ('absTime.seconds',)),
           ('uRadio', (T['radio'],)), ('uTrackH', (T['track'],)), ('uBg', T['bg']), ('uCtrl', T['ctrl']),
           ('uAcento', acento), ('uAudio', tuple(c * 0.85 for c in acento) if T['estilo'] == 2 else tuple(min(1.0, c * 0.5 + 0.5) for c in acento)),   # PLANO: tono medio (la letra blanca se sigue leyendo)
           ('uKnob', T['knob']), ('uTxt', T['txt']), ('uTxt2', T['txt2']), ('uTxt3', T['txt3']), ('uSobre', T['sobre']),
           ('uEstilo', (T['estilo'],)), ('uLinea', T['linea']),
           ('uTonal', T['tonal'] or tuple(v * 0.55 for v in ACENTO[col_acento])),     # PLANO: relleno = acento oscuro (MEZCLA)
           ('uPagina', PAGINA), ('uMargen', (T['margen'],)), ('uCardR', (T['card_r'],))]
    try:
        g.seq.vec.numBlocks = len(uni)         # TD nuevo; en 2023 los bloques vec0..vecN ya vienen fijos
    except Exception:
        pass
    for i, (n, vals) in enumerate(uni):
        getattr(g.par, 'vec%dname' % i).val = n
        for j, comp in enumerate('xyzw'):
            p = getattr(g.par, 'vec%dvalue%s' % (i, comp))
            if j < len(vals):
                if isinstance(vals[j], str):
                    p.expr = vals[j]
                else:
                    p.expr = ''
                    p.val = vals[j]
    # el panel que se ve y recibe el mouse
    c = U.op('pgl_' + k) or U.create(containerCOMP, 'pgl_' + k)
    c.par.x, c.par.y, c.par.w, c.par.h = x, y, w, h
    c.par.top = g
    # las etiquetas de pestaña (tab_media_escena / tab_media_fx) pasan al panel nuevo: tab() lo prende / apaga a el,
    # y el viejo ya no se vuelve a prender al cambiar de pestaña (se guardan para QUITAR)
    tags = sorted(set(viejo.tags) | set(viejo.fetch('pgl_tags', [], search=False)))
    viejo.store('pgl_tags', tags)
    for t in tags:
        c.tags.add(t)
        if t in viejo.tags:
            viejo.tags.remove(t)
    if tags:                         # se ve si su pestaña esta abierta (tab_<grupo>_<clave>: media / show)
        grupo = tags[0].split('_')[1]
        abierta = U.fetch('tab_' + grupo, None, search=False)
        c.par.display = c.par.enable = (any(t == 'tab_%s_%s' % (grupo, abierta) for t in tags) if abierta
                                        else viejo.par.display.eval())
    c.store('lista', lista)
    c.store('geo', (w, h, row, padtop, PAD, tx0, tx1, T['fuente'], T['fuente_tit']))
    c.store('tema', TEMA)
    c.store('estilo', T['estilo'])
    for d in U.findChildren(name='pgl_%s_*_d' % k, depth=1):
        d.unstore('clave')                     # el texto se vuelve a acomodar con la nueva altura de fila
    c.nodeX, c.nodeY = X0 + 800, Y0
    pe = U.op('pgl_%s_mouse' % k) or U.create(panelexecuteDAT, 'pgl_%s_mouse' % k)
    pe.text = CALLBACKS_PANEL % (col, col)
    pe.par.panels = c.name
    pe.par.panelvalue = '*'          # los callbacks filtran: lselect (picar) y u (arrastrar)
    pe.par.offtoon = True
    pe.par.valuechange = True
    pe.nodeX, pe.nodeY = X0 + 800, Y0 - 120
    viejo.par.display = False
    viejo.store('pgl_escondido', True)
    print('[ok] panel por shader %s · %dx%d · tema %s' % (col, w, h, TEMA))


def quitar(col):
    k = col.lower()
    m = U.op('pgl_%s_mouse' % k)    # primero el del mouse: si no, "siente" que se borra su panel y avisa
    if m is not None:
        m.destroy()
    for o in U.findChildren(name='pgl_%s*' % k, depth=1):
        if o.valid:                 # al borrar el Script CHOP, TD borra tambien su DAT de callbacks pegado
            o.destroy()
    if not U.findChildren(name='pgl_*', type=containerCOMP, depth=1):
        for n in ('pgl_lib', 'pgl_frag'):      # ya no queda ningun panel por shader: fuera lo compartido
            if U.op(n) is not None:
                U.op(n).destroy()
    v = U.op(PANELES[col][0])
    if v is not None:
        for t in v.fetch('pgl_tags', [], search=False):
            v.tags.add(t)
        v.unstore('pgl_tags')
        v.par.display = True
    print('[ok] %s regresa al panel de TD' % col)


R = op('/project2')
for n in ('_prueba_spec', '_prueba_txt'):          # limpieza de la prueba del Text TOP
    if R.op(n) is not None:
        R.op(n).destroy()
if U is not None:
    for col in COLUMNAS:
        quitar(col) if QUITAR else montar(col)
