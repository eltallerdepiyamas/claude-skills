# ui_sliders_vivo.py — VISTA EN VIVO de VISUAL, ESCENA y FX (2026-12-01, UI_LAB).
# Arriba del panel de parametros de cada columna: [PARAMETROS | EN VIVO].
#   PARAMETROS = el panel de TD de siempre (todo, para ajustar).
#   EN VIVO    = los 5 principales del que esta al aire como barras grandes (como las de audio de SHOW):
#                gris = el slider · color de la columna = lo que suma AUDIO 1 · naranja = AUDIO 2 (graves / low)
#                (AUDIO 2). Tocar / arrastrar una barra = mover ese slider (pantalla tactil). A su derecha AUDIO y LOW:
#                un toque = ese slider recibe AUDIO 1 / AUDIO 2 (graves); otro toque en el mismo = apagado.
# Las barritas al pie del preview (version anterior) se quitaron: la lectura vive en su vista.
# setup_ui.py lo corre despues de armar las columnas. Idempotente; la vista elegida se conserva (store vista_<col>).
U = op('/project2/ui_perform')
COLS = [('VISUAL', 'par_visual', COL['VISUAL']),
        ('ESCENA', 'par_escena', COL['ESCENA']),
        ('FX', 'par_fx', COL['FX'])]
GRAVES = (1.0, 0.45, 0.10)

MOD = r'''# uimod_sliders — VISTA EN VIVO de las columnas (lo escribe builders/herramientas/ui_sliders_vivo.py)
_cache = {}
PANEL = {'VISUAL': 'par_visual', 'ESCENA': 'par_escena', 'FX': 'par_fx'}
TAB = {'ESCENA': 'escena', 'FX': 'fx'}          # VISUAL no tiene pestanas


def _slots(o):
    """Los 5 parametros principales: los 5 floats despues del header Hprincipales (contrato de tdvj_core)."""
    if o is None:
        return []
    k = o.path
    if k not in _cache:
        out = []
        h = getattr(o.par, 'Hprincipales', None)
        if h is not None:
            pars = [p for p in h.page.pars if p.style != 'Header']
            out = [p.name for p in pars if p.style in ('Float', 'Int')][:5]
        _cache[k] = out
    return _cache[k]


def _base(tipo):
    try:
        return op('ui_lib').module.activo(tipo)
    except Exception:
        return None


def _par(tipo, i):
    o = _base(tipo)
    s = _slots(o)
    return (o, getattr(o.par, s[i])) if i < len(s) else (o, None)


def _graves(o):
    a = o.op('audio_smooth')
    c = a['low'] if a is not None else None
    return float(c.eval()) if c is not None else 0.0


def valores(tipo, i):
    """(slider, + Audio Target, + Bajos mueven), todo en 0-1 del rango del slot i del que esta al aire."""
    o, p = _par(tipo, i)
    if p is None:
        return 0.0, 0.0, 0.0
    rng = (p.normMax - p.normMin) or 1.0
    b = max(0.0, min(1.0, (float(p.eval()) - p.normMin) / rng))
    e = g = 0.0
    tg = getattr(o.par, 'Audiotarget', None)
    if es_audio(tipo, i) and getattr(o.par, 'Energy', None) is not None:
        e = max(0.0, min(1.0 - b, float(o.par.Energy.eval()) * 0.5))     # tdvj_core.AUDIO_ESCALA
    bt = getattr(o.par, 'Bajotarget', None)
    if bt is not None and bt.eval() == p.name:
        g = max(0.0, min(1.0 - b - e, _graves(o) * float(o.par.Bajocant.eval())))     # AUDIO 2: no depende de AUDIO 1
    return b, e, g


def base(tipo, i):
    return valores(tipo, i)[0]


def audio(tipo, i):
    return valores(tipo, i)[1]


def bajo(tipo, i):
    return valores(tipo, i)[2]


def txt(tipo, i):
    """'3  WARP    0.40   + graves' (que recibe audio, dicho en palabras)."""
    o, p = _par(tipo, i)
    if p is None:
        return ''
    nom = p.label.split(' ', 1)[-1] if p.label[:1].isdigit() else p.label
    v = p.eval()
    val = ('%d' % v) if p.style == 'Int' else ('%.2f' % v)
    va = []
    return '%d   %s   %s' % (i + 1, nom.upper(), val)        # que recibe audio lo dicen los botones AUDIO / LOW


def es_audio(tipo, i):
    """Este slider es el que mueve AUDIO 1 (y AUDIO 1 esta prendido)."""
    o, p = _par(tipo, i)
    if p is None or getattr(o.par, 'Audiotarget', None) is None:
        return False
    return o.par.Audiotarget.eval() == p.name and bool(getattr(o.par, 'Audioreact', None) is None or o.par.Audioreact.eval())


def es_low(tipo, i):
    """Este slider es el que mueve AUDIO 2 (solo graves / low)."""
    o, p = _par(tipo, i)
    return p is not None and getattr(o.par, 'Bajotarget', None) is not None and o.par.Bajotarget.eval() == p.name


def toggle_audio(tipo, i):
    """Boton AUDIO: este slider pasa a ser el de AUDIO 1; otra vez en el mismo = AUDIO 1 apagado."""
    o, p = _par(tipo, i)
    if p is None or getattr(o.par, 'Audiotarget', None) is None:
        return
    if es_audio(tipo, i):
        o.par.Audioreact = False
    else:
        o.par.Audiotarget = p.name
        o.par.Audioreact = True


def toggle_low(tipo, i):
    """Boton LOW: este slider pasa a ser el de AUDIO 2 (graves); otra vez en el mismo = 'nada'."""
    o, p = _par(tipo, i)
    if p is None or getattr(o.par, 'Bajotarget', None) is None:
        return
    o.par.Bajotarget = 'nada' if es_low(tipo, i) else p.name


def poner(tipo, i, u):
    o, p = _par(tipo, i)
    if p is None or p.readOnly or p.mode not in (ParMode.CONSTANT, ParMode.BIND):
        return
    v = p.normMin + max(0.0, min(1.0, u)) * (p.normMax - p.normMin)
    p.val = int(round(v)) if p.style == 'Int' else v


# ── la vista de cada columna ──
def vista(col):
    return parent().fetch('vista_' + col, 'param', search=False)


def aplicar(col):
    """Muestra el panel de TD o las barras EN VIVO de la columna (respetando su pestana: ESCENA / FX)."""
    t = TAB.get(col)
    abierta = t is None or parent().fetch('tab_media', 'escena', search=False) == t
    modo = vista(col)
    for c in parent().children:
        de = c.fetch('vista_de', None, search=False)
        if de is None or de[0] != col:
            continue
        on = abierta and (de[1] in ('ambas', modo))
        c.par.display = on
        c.par.enable = on and c.fetch('vista_toca', True, search=False)


def al_tab(grupo, clave):
    if grupo == 'media':
        for col in ('ESCENA', 'FX'):
            aplicar(col)


def elegir(tipo, dato):
    if tipo in ('VISTAAUDIO', 'VISTALOW'):        # botones AUDIO / LOW de cada barra (dato = 'VISUAL:2')
        col, i = dato.split(':')
        (toggle_audio if tipo == 'VISTAAUDIO' else toggle_low)(col, int(i))
        return True
    if tipo != 'VISTA':
        return False
    col, modo = dato.split(':')
    parent().store('vista_' + col, modo)
    aplicar(col)
    return True
'''

m = U.op('uimod_sliders') or U.create(textDAT, 'uimod_sliders')
m.text = MOD
m.nodeX, m.nodeY = -600, -750
L = "op('/project2/ui_perform/uimod_sliders').module"

# version anterior: barritas al pie de los previews
for n in ('sl_visual', 'sl_escena', 'sl_fx'):
    if U.op(n) is not None:
        U.op(n).destroy()
for c in [c for c in U.children if c.name.startswith(('vv_', 'btn_vista_'))]:
    if c.valid:
        c.destroy()


def marcar(o, col, modo, toca=True):
    o.store('vista_de', (col, modo))
    o.store('vista_toca', toca)


hechos = 0
for tipo, pnom, acento in COLS:
    pc = U.op(pnom)
    if pc is None:
        continue
    k = tipo.lower()
    x, y, w, h = int(pc.par.x.eval()), int(pc.par.y.eval()), int(pc.par.w.eval()), int(pc.par.h.eval())
    tags = list(pc.tags)
    # selector arriba del panel; el panel baja 38 px
    sy = y + h - 32
    pc.par.h = h - 38
    piezas = []
    for j, (modo, lab) in enumerate((('param', 'PARAMETROS'), ('vivo', 'EN VIVO'))):
        b = texto(U, 'btn_vista_%s_%s' % (k, modo), x + j * (w // 2), sy, w // 2 - (2 if j == 0 else 0), 32, lab, CTRL, 12, negrita=True)
        activo = "%s.vista('%s') == '%s'" % (L, tipo, modo)
        pintar(b, activo, SEL, tinta_on=(1.0, 1.0, 1.0))
        for i3, ch in enumerate('rgb'):          # linea fina de la columna en la elegida (como MEZCLA)
            setp(b, ['bordera' + ch], '(%g) if %s else %g' % (acento[i3], activo, CTRL[i3]), expr=True)
        setp(b, ['bottomborder'], 'bordera')
        setp(b, ['bottomborderi'], 'bordera')
        b.store('tipo', 'VISTA'); b.store('dato', '%s:%s' % (tipo, modo))
        marcar(b, tipo, 'ambas')
        piezas.append(b)
    marcar(pc, tipo, 'param')
    # EN VIVO: 5 barras grandes en el lugar del panel
    top = sy - 6
    gap = 8
    rh = min(76, (top - y - 4 * gap) // 5)
    bw = 84                                        # botones AUDIO / LOW a la derecha de cada barra
    wb = w - 2 * (bw + 4)
    for i in range(5):
        ry = top - (i + 1) * rh - i * gap
        n = 'vv_%s_%d' % (k, i)
        f = panel(U, containerCOMP, n + '_fondo', x, ry, wb, rh)
        color(f, CTRL)
        for nom, xexpr, wexpr, rgb, alpha in (
                ('base', '0', "%s.base('%s', %d)" % (L, tipo, i), (0.42, 0.42, 0.45), 1.0),
                ('audio', "%s.base('%s', %d)" % (L, tipo, i), "%s.audio('%s', %d)" % (L, tipo, i), tuple(v * 0.85 for v in acento), 1.0),
                ('bajo', "(%s.base('%s', %d) + %s.audio('%s', %d))" % (L, tipo, i, L, tipo, i), "%s.bajo('%s', %d)" % (L, tipo, i), GRAVES, 1.0)):
            r = panel(f, containerCOMP, nom, 0, 0, wb, rh)
            r.par.x.expr = "int((%s if absTime.frame >= 0 else 0) * %d)" % (xexpr, wb)
            r.par.w.expr = "max(0, int((%s if absTime.frame >= 0 else 0) * %d))" % (wexpr, wb)
            color(r, rgb)
            setp(r, ['bgalpha'], alpha)
            setp(r, ['enable'], False)
        t = texto(U, n + '_txt', x + 14, ry, wb - 28, rh, "%s.txt('%s', %d) if absTime.frame >= 0 else ''" % (L, tipo, i),
                  CTRL, 15, expr=True, negrita=True)
        setp(t, ['bgalpha'], 0.0)
        setp(t, ['alignx'], 'left')
        hit = panel(U, containerCOMP, n, x, ry, wb, rh)            # zona de toque vacia encima (como barra_tactil)
        setp(hit, ['bgalpha'], 0.0)
        f.par.layer, t.par.layer, hit.par.layer = 1, 2, 3
        px = U.op(n + '_drag') or U.create(panelexecuteDAT, n + '_drag')
        px.par.panels = hit.name
        px.par.panelvalue = '*'
        px.par.offtoon = True
        px.par.valuechange = True
        px.text = chr(10).join(['# EN VIVO %s slot %d (ui_sliders_vivo.py): tocar / arrastrar = mover el slider' % (tipo, i + 1),
                                'def _vivo(pv):', '    # al rehacer la UI el panel se destruye y TD avisa con un panelValue ya invalido: se ignora (llenaba el textport)', '    try:', '        return pv.name', '    except Exception:', '        return None', '',
                                'def onOffToOn(panelValue):',
                                "    if _vivo(panelValue) == 'lselect':",
                                "        op('uimod_sliders').module.poner('%s', %d, panelValue.owner.panel.u.val)" % (tipo, i),
                                '    return', '',
                                'def onValueChange(panelValue, prev):',
                                "    if _vivo(panelValue) == 'u' and panelValue.owner.panel.lselect.val:",
                                "        op('uimod_sliders').module.poner('%s', %d, panelValue.val)" % (tipo, i),
                                '    return', ''])
        marcar(f, tipo, 'vivo', toca=False)
        marcar(t, tipo, 'vivo', toca=False)
        marcar(hit, tipo, 'vivo')
        piezas += [f, t, hit]
        # AUDIO (AUDIO 1 mueve este slider) · LOW (AUDIO 2, solo graves). Un toque = aqui; otro en el mismo = apagado.
        for j, (bt, lab, col, fn) in enumerate((('audio', 'AUDIO', acento, 'es_audio'), ('low', 'LOW', GRAVES, 'es_low'))):
            bb = texto(U, 'btn_vista_%s_%s_%d' % (bt, k, i), x + wb + 4 + j * (bw + 4), ry, bw, rh, lab, CTRL, 12, negrita=True)
            pintar(bb, "%s.%s('%s', %d)" % (L, fn, tipo, i), tuple(v * 0.75 for v in col), tinta_on=(1.0, 1.0, 1.0))
            bb.store('tipo', 'VISTAAUDIO' if bt == 'audio' else 'VISTALOW')
            bb.store('dato', '%s:%d' % (tipo, i))
            marcar(bb, tipo, 'vivo')
            piezas.append(bb)
    for o in piezas:
        for tg in tags:
            o.tags.add(tg)
    m.module.aplicar(tipo)
    hechos += 1
print('[ok] VISTA EN VIVO: %d columnas (PARAMETROS | EN VIVO)' % hechos)
