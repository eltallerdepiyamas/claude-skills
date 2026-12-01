# gen_companion_xl.py — arma control/streamdeck_xl.companionconfig para el Stream Deck + XL como ESPEJO DE LA UI
# (2026-12-01). Cada tecla hace lo mismo que su boton en la UI de perform (OSC /td/xl/elegir "TIPO|dato" ->
# ui_lib.elegir) y se prende igual (variables xl_* que manda TD: control/instalar_xl_osc.py).
#
#   col 1-8, filas 1-2   la PAGINA: VISUAL (16 pads) · ESCENA (16) · FX de camara (16) · MEZCLA (modos + orden + luma)
#   fila 3 (fija)        FEEDBACK · CIRCUIT · VVEB · FX OFF · GOLPE VISUAL · GOLPE CCTV · GOLPE FX · RESET FEEDBACK
#   fila 4 (fija)        BLACKOUT · TAP (BPM) · AUTO · DESHACER · MODO SHOW · ABRIR UI · THUMBS · RESET (de la pagina)
#   col 9                pestanas VISUAL · ESCENA · FX · MEZCLA (la de la pagina encendida; mueve las perillas a esa columna)
#   tira y perillas 1-5  los 5 parametros de lo enfocado (tocar la pantallita = ese va con el audio) · perilla 6 Reaccion
# Las filas 3-4, las pestanas y las perillas son iguales en todas las paginas: memoria muscular.
#
# Uso:
#   1. En TD: control/xl_exportar.py (escribe control/xl_datos.json con lo que ensena la UI) y control/instalar_xl_osc.py
#      (armar.py ya lo corre).
#   2. Fuera de TD:  python control/gen_companion_xl.py      [streamdeck:XXXX para forzar el ID del XL]
#   3. Companion: importar control/streamdeck_xl.companionconfig.
# Respaldo de la version por canales del Beatstep: Backup/gen_companion_xl_por_canales_antes_2026-12-01.py.
import gzip, json, copy, os, random, string, sys, glob
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(errors='replace')

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'companion_base_export.companionconfig')
DATOS = os.path.join(HERE, 'xl_datos.json')
DST = os.path.join(HERE, 'streamdeck_xl.companionconfig')

if not os.path.exists(DATOS):
    sys.exit('Falta control/xl_datos.json: corre control/xl_exportar.py en TD.')
with open(DATOS, encoding='utf-8') as f:
    D = json.load(f)

cfg = json.loads(gzip.open(SRC).read().decode('utf-8'))
page1 = cfg['pages']['1']
template = page1['controls']['0']['1']
OSC = template['steps']['0']['action_sets']['down'][0]['connectionId']
cfg['instances'][OSC]['config']['targetPort'] = 7010      # OSC In de TD (oscin1 de escena_modular)
cfg['surfaces'] = {}

GRID_COLS, GRID_ROWS = 9, 6          # + XL en Companion: 9 x 4 teclas · fila 4 = tira (6) · fila 5 = perillas (6)
FILA_LCD, FILA_PERILLA = 4, 5
PERILLA_COLS = [0, 2, 3, 5, 6, 8]
COL_TABS = 8
FONT_SIZE, LABEL_SIZE, VALUE_SIZE = 18, 15, 18
LABEL_GRIS, BLANCO = 0xC8C8C8, 0xFFFFFF

# (apagado, encendido) — los colores de la UI: VISUAL morado · ESCENA azul · FX ambar · SHOW / MEZCLA cian
MORADO = (0x2A1233, 0xA23BC4)
AZUL = (0x0F2238, 0x0A85FF)
AMBAR = (0x33240A, 0xFF9F0A)
CIAN = (0x0E2E33, 0x40C7D9)
NARANJA = (0x331A0A, 0xFF7319)       # graves / golpe
GRIS = (0x262626, 0x5C5C5E)
ROJO = (0x3A0C0C, 0xE02424)
NEGRO = (0x000000, 0x000000)
VERDE = (0x10301E, 0x22B35A)


def nid(n=21):
    return ''.join(random.choice(string.ascii_letters + string.digits + '_-') for _ in range(n))


def V(v):
    return {'value': v, 'isExpression': False}


def osc(path, kind, value):
    defs = {'s': ('send_string', 'string'), 'i': ('send_int', 'int'), 'f': ('send_float', 'float')}
    d, k = defs[kind]
    return {'id': nid(), 'definitionId': d, 'connectionId': OSC,
            'options': {'path': V(path), k: V(value)}, 'upgradeIndex': 3, 'type': 'action'}


def ui(tipo, dato=''):
    """Lo mismo que picar ese boton en la UI de perform."""
    return osc('/td/xl/elegir', 's', '%s|%s' % (tipo, dato))


def lit(var, value, color, op='eq'):
    return {'id': nid(), 'type': 'feedback', 'definitionId': 'variable_value', 'connectionId': 'internal',
            'options': {'variable': V('custom:' + var), 'op': V(op), 'value': V(str(value))},
            'isInverted': V(False),
            'styleOverrides': [{'overrideId': nid(), 'elementId': 'box0', 'elementProperty': 'color',
                                'override': V(color)}]}


def _text_layer(l, text, size_pct, y, h, valign, color, bold=False):
    l['text'] = V(text)
    l['x'], l['width'] = V(0), V(100)
    l['y'], l['height'] = V(y), V(h)
    l['fontsize'] = V(round(size_pct * 100.0 / h, 1))
    l['fontsizeAllowShrink'] = V(True)
    l['halign'] = V('center')
    l['valign'] = V(valign)
    l['color'] = V(color)
    l['outlineColor'] = V(color if bold else 0xFF000000)


def button(text, colors, actions, latch=None, value=None, bar=None):
    """text solo = un texto · con value = dos niveles (CATEGORIA gris arriba, VALOR grande abajo)."""
    b = copy.deepcopy(template)
    layers = b['style']['layers']
    layers[0]['decoration'] = V('none')
    txt = None
    for l in layers:
        if l['type'] == 'box':
            l['color'] = V(colors[0])
        if l['type'] == 'text' and txt is None:
            txt = l
    if value is None:
        larga = max(len(p) for p in (text or ' ').replace('\n', ' ').split(' '))
        _text_layer(txt, text, min(FONT_SIZE, FONT_SIZE * 8.0 / max(larga, 1)), 0, 100, 'center', BLANCO)
    else:
        val = copy.deepcopy(txt)
        val['id'], val['name'] = 'text1', 'Valor'
        _text_layer(txt, text + ':', LABEL_SIZE, 4, 40, 'bottom', LABEL_GRIS)
        _text_layer(val, value, VALUE_SIZE, 46, 50, 'top', BLANCO, bold=True)
        layers.append(val)
    if bar is not None:
        box = copy.deepcopy(next(l for l in layers if l['type'] == 'box'))
        box['id'], box['name'] = 'bar0', 'Barra'
        box['y'], box['height'] = V(88), V(12)
        box['color'] = V(bar)
        layers.insert(layers.index(txt), box)
    b['steps']['0']['action_sets']['down'] = actions
    lats = latch if isinstance(latch, list) else ([latch] if latch else [])
    b['feedbacks'] = [lit(v, x, colors[1]) for v, x in lats]
    return b


def goto(page, surface='self'):
    return {'id': nid(), 'definitionId': 'set_page', 'connectionId': 'internal',
            'options': {'surfaceId': V(surface), 'page': V(page)}, 'type': 'action'}


def perilla(izq, der, apretar):
    b = button('', NEGRO, apretar)
    b['options']['rotaryActions'] = True
    b['steps']['0']['action_sets']['rotate_left'] = izq
    b['steps']['0']['action_sets']['rotate_right'] = der
    return b


def _streamdeck_id():
    for a in sys.argv[1:]:
        if a.startswith('streamdeck:'):
            return a
    try:
        import sqlite3, shutil, tempfile
        dbs = glob.glob(os.path.join(os.environ.get('APPDATA', ''), 'companion', 'v*', 'db.sqlite'))
        dbs.sort(key=lambda p: [int(x) for x in os.path.basename(os.path.dirname(p))[1:].split('.') if x.isdigit()])
        db = dbs[-1] if dbs else ''
        tmp = tempfile.mkdtemp()
        for s in ('', '-wal', '-shm'):
            if os.path.exists(db + s):
                shutil.copy(db + s, os.path.join(tmp, 'db.sqlite' + s))
        c = sqlite3.connect(os.path.join(tmp, 'db.sqlite'))
        filas = [(r[0], str(r[1])) for r in c.execute('select id, value from surfaces')]
        c.close()
        decks = [(i, v) for i, v in filas if i.startswith('streamdeck:')]
        xl = [i for i, v in decks if 'XL' in v.upper()]
        if xl:
            return xl[0]
        if decks:
            return decks[0][0]
    except Exception as e:
        print('[aviso] no pude leer los Stream Deck de Companion:', e)
    return 'self'


STREAMDECK = _streamdeck_id()


def nombre(t):
    """'SANDIN IP' -> 'SANDIN\\nIP' (cabe en la tecla)."""
    return t.upper().replace(' ', '\n')


# ---------------------------------------------------------------- paginas
FOCO = {'VISUAL': 'visual', 'ESCENA': 'layout', 'FX': 'fx'}
COLOR = {'VISUAL': MORADO, 'ESCENA': AZUL, 'FX': AMBAR, 'MEZCLA': CIAN}
PAGINAS = ['VISUAL', 'ESCENA'] + (['FX'] if len(D['fx']) > 1 else []) + (['MEZCLA'] if D['mezcla'] else [])


def pads(tipo):
    lista = {'VISUAL': D['visuales'], 'ESCENA': D['escenas'], 'FX': D['fx']}[tipo][:16]
    var = {'VISUAL': 'xl_visual', 'ESCENA': 'xl_escena', 'FX': 'xl_fx'}[tipo]
    out = [button(nombre(p['nombre']), COLOR[tipo], [ui(tipo, p['dato'])], latch=(var, p['dato'])) for p in lista]
    return out + [None] * (16 - len(out))


def mezcla():
    fila1 = [button(nombre(m['etiqueta']), CIAN, [ui('MEZCLA', m['clave'])], latch=('xl_mezcla', m['clave']))
             for m in D['mezcla'][:8]]
    fila1 += [None] * (8 - len(fila1))
    fila2 = [button('CCTV\nARRIBA', AZUL, [ui('MEZCLAORDEN', 'escena')], latch=('xl_orden', 'escena')),
             button('VISUAL\nARRIBA', MORADO, [ui('MEZCLAORDEN', 'visual')], latch=('xl_orden', 'visual')),
             button('LUMA\nKEY', CIAN, [ui('MEZCLALUMA', '')], latch=('xl_luma', 'key')),
             button('LUMA\nINV', CIAN, [ui('MEZCLALUMA', 'inv')], latch=('xl_luma', 'inv')),
             button('RESET\nLUMA', ROJO, [ui('MEZCLALUMARESET', '')]),
             None, None, None]
    return fila1 + fila2


def fila3():
    f = []
    for k, lab in (('fb', 'FEEDBACK'), ('cb', 'CIRCUIT\nB.'), ('vveb', 'VVEB')):
        f.append(button(lab, CIAN, [ui('FXGON', k)], latch=('xl_' + k, 'ON')) if k in D['fxg'] else None)
    f.append(button('FX\nOFF', GRIS, [ui('FXGOFF', '')]))
    if D.get('golpe'):
        f += [button('GOLPE\nVISUAL', NARANJA, [ui('MEZCLAGOLPE', 'Golpevisual')], latch=('xl_golpevisual', 'ON')),
              button('GOLPE\nCCTV', NARANJA, [ui('MEZCLAGOLPE', 'Golpecctv')], latch=('xl_golpecctv', 'ON')),
              button('GOLPE\nFX', NARANJA, [ui('MEZCLAGOLPE', 'Golpefx')], latch=('xl_golpefx', 'ON'))]
    else:
        f += [None, None, None]
    f.append(button('RESET\nFEEDBACK', ROJO, [osc('/td/resetfb', 'i', 1)]))
    return f


def fila4(pagina):
    reset = {'VISUAL': ui('RESET', 'VISUAL'), 'ESCENA': ui('RESET', 'ESCENA'), 'FX': ui('RESET', 'FX'),
             'MEZCLA': ui('MEZCLALUMARESET', '')}[pagina]
    f = [button('BLACKOUT', ROJO, [osc('/td/xl/blackout', 'i', 1)], latch=('blackout', 'ON'))]
    if D.get('tempo'):
        f += [button('TAP', VERDE, [ui('TAP', '')], value='$(custom:xl_bpm)'),
              button('BPM\nAUTO', VERDE, [ui('TAPAUTO', '')], latch=('xl_bpmmodo', 'AUTO'))]
    else:
        f += [None, None]
    f += [button('DESHACER', GRIS, [ui('DESHACER', '')], value='$(custom:xl_deshacer)'),
          button('MODO\nSHOW', (0x1A1A1A, ROJO[1]), [osc('/td/xl/modoshow', 'i', 1)], latch=('modoshow', 'ON')),
          button('ABRIR\nUI', GRIS, [osc('/td/ui', 'i', 1)]),
          button('THUMBS', GRIS, [ui('THUMBS', '')]),
          button('RESET\n' + pagina, ROJO, [reset])]
    return f


def tab(p, aqui):
    c = COLOR[p][1] if p == aqui else COLOR[p][0]
    acc = [goto(p)] + ([osc('/td/foco', 's', FOCO[p])] if p in FOCO else [])
    return button(p, (c, c), acc, bar=0xFFFFFF if p == aqui else None)


def tira_y_perillas():
    lcd, per = [], []
    for i in range(1, 6):
        b = button('$(custom:mix_p%dn)' % i, GRIS, [osc('/td/audio', 'i', i)], value='$(custom:mix_p%dv)' % i)
        b['feedbacks'] = [lit('mix_audio', i, VERDE[1])]          # verde = ese parametro va con el audio
        lcd.append(b)
        per.append(perilla([osc('/td/xl/dial%d' % i, 'i', -1)], [osc('/td/xl/dial%d' % i, 'i', 1)],
                           [osc('/td/xl/reset%d' % i, 'i', 1)]))
    lcd.append(button('REACCION', VERDE, [osc('/td/xl/reaccion', 'i', 0)], value='$(custom:reaccion)'))
    per.append(perilla([osc('/td/xl/reaccion', 'i', -1)], [osc('/td/xl/reaccion', 'i', 1)],
                       [osc('/td/xl/reaccion', 'i', 0)]))
    return lcd, per


todas = []
for p in PAGINAS:
    arriba = mezcla() if p == 'MEZCLA' else pads(p)
    celdas = {}
    for k, b in enumerate(arriba + fila3() + fila4(p)):
        celdas[(k // 8, k % 8)] = b
    for r, p2 in enumerate(PAGINAS[:4]):
        celdas[(r, COL_TABS)] = tab(p2, p)
    lcd, per = tira_y_perillas()
    for c, x, y in zip(PERILLA_COLS, lcd, per):
        celdas[(FILA_LCD, c)], celdas[(FILA_PERILLA, c)] = x, y
    todas.append((p, celdas))

page_id = {name: (page1['id'] if i == 1 else nid()) for i, (name, _c) in enumerate(todas, start=1)}
page_no = {name: i for i, (name, _c) in enumerate(todas, start=1)}
for _n, celdas in todas:
    for b in celdas.values():
        for lista in (b['steps']['0']['action_sets'].values() if b else []):
            for a in lista:
                if a.get('definitionId') == 'set_page' and a['options']['page']['value'] in page_no:
                    a['options']['page'] = V(page_no[a['options']['page']['value']])

out_pages = {}
for i, (name, celdas) in enumerate(todas, start=1):
    controls = {str(r): {} for r in range(GRID_ROWS)}
    for (r, c), b in celdas.items():
        if b is not None:
            controls[str(r)][str(c)] = b
    pg = copy.deepcopy(page1)
    pg['id'] = page_id[name]
    pg['name'] = name
    pg['gridSize'] = {'minRow': 0, 'maxRow': GRID_ROWS - 1, 'minColumn': 0, 'maxColumn': GRID_COLS - 1}
    pg['controls'] = controls
    out_pages[str(i)] = pg
cfg['pages'] = out_pages

# ---------------------------------------------------------------- variables (las manda TD)
VARS = [('mix_foco', 'AJUSTES: que se muestra', '-'), ('mix_foconombre', 'AJUSTES: nombre de lo activo', '-')]
VARS += [('mix_p%dn' % i, 'Nombre del parametro %d de lo enfocado' % i, '-') for i in range(1, 6)]
VARS += [('mix_p%dv' % i, 'Valor del parametro %d (%%)' % i, '') for i in range(1, 6)]
VARS += [('mix_audio', 'Parametro que va con el audio (1-5, 0 = apagado)', '0'), ('mix_audioon', 'Audio ON / OFF', '-'),
         ('mix_audiomult', 'Sensibilidad del audio', '-')]
VARS += [('blackout', 'BLACKOUT ON/vacio', ''), ('modoshow', 'MODO SHOW ON/vacio', ''), ('reaccion', 'Reaccion global (%)', '100%')]
VARS += [('xl_visual', 'Visual al aire (indice)', '0'), ('xl_escena', 'Escena al aire (nombre)', ''), ('xl_fx', 'FX de camara (indice)', '0'),
         ('xl_mezcla', 'Modo de MEZCLA', ''), ('xl_orden', 'Quien va arriba (escena / visual)', 'escena'),
         ('xl_luma', 'Luma (key / inv / vacio)', ''), ('xl_golpevisual', 'Visual AL GOLPE', ''),
         ('xl_golpecctv', 'CCTV AL GOLPE', ''), ('xl_golpefx', 'FX AL GOLPE', ''), ('xl_fb', 'Feedback al aire', ''),
         ('xl_cb', 'Circuit B. al aire', ''), ('xl_vveb', 'VVEB al aire', ''), ('xl_bpm', 'BPM', '-'),
         ('xl_bpmmodo', 'BPM AUTO / TAP', 'AUTO'), ('xl_deshacer', 'Lo que deshace Deshacer', '-')]
cfg['custom_variables'] = {
    n: {'description': d, 'defaultValue': dv, 'persistCurrentValue': False, 'sortOrder': k}
    for k, (n, d, dv) in enumerate(VARS)}

with gzip.open(DST, 'wb') as f:
    f.write(json.dumps(cfg, separators=(',', ':')).encode('utf-8'))

chk = json.loads(gzip.open(DST).read())
for k, pg in chk['pages'].items():
    print('%s %s' % (k, pg['name']))
    for r in range(GRID_ROWS):
        fila = []
        for c in range(GRID_COLS):
            b = pg['controls'].get(str(r), {}).get(str(c))
            t = [l['text']['value'].replace('\n', ' ') for l in b['style']['layers'] if l['type'] == 'text'] if b else []
            fila.append((t[0].rstrip(':') if t and t[0] else ('(perilla)' if b else '.')))
        print('   ' + ' | '.join('%-10s' % x[:10] for x in fila))
print('Stream Deck:', STREAMDECK, '· datos de', D.get('proyecto'))
print('ok ->', DST)
print('IMPORTAR en Companion: destildar "Surfaces" (si no, reinicia el XL y no lee sus teclas) y TERMINAR el asistente')
print('  que se abre (OSC 12321 palomeado, SIN password / PIN). Si las teclas no mandan: desconectar y conectar el USB.')
