# gen_companion_gostream.py — agrega el switcher OSEE GoStream (Duet / Deck / Duet 8 ISO) al Stream Deck XL.
#   1. Una conexion de Companion con el modulo oficial "osee-gostream-series" (IP de proyecto.json -> gostream.ip;
#      puerto 19010, el del protocolo GoStream; el switcher tiene que estar en red, por USB no se controla).
#   2. Una pagina SWITCHER al final:
#        fila 1   PGM IN1..INn · PGM NEGRO          (rojo = esa fuente esta al aire)
#        fila 2   PVW IN1..INn · PVW NEGRO          (verde = esa fuente esta en preview)
#        fila 3   CUT · AUTO · MIX · DIP · WIPE · FTB · PREV
#        fila 4   AUTOCORTE (TD) · SIGUIENTE (TD) · CADA - · CADA · CADA + · AL AIRE
#        col 9    VOLVER (pagina 1)
#        VIDEO MAP (que manda cada salida, como en la ventana Video Map del GoStream):
#                 filas 1-2, col 6-8: HDMI 1 / HDMI 2 -> PGM · PVW · MULTI · fila 4, col 7-9: STREAM (Streaming/Rec/UVC)
#   3. control/gostream.json: en que pagina / fila / columna quedo cada boton. El modulo ctl_gostream de TD lo lee
#      para "apretar" esos botones por OSC (/location/<pag>/<fila>/<col>/press) cuando corta solo.
#
# Uso (fuera de TD, desde la carpeta del show), DESPUES de gen_companion_xl.py (que rehace el archivo):
#   python control/gen_companion_gostream.py                 -> agrega a control/streamdeck_xl.companionconfig
#   python control/gen_companion_gostream.py otro.companionconfig
# Si todavia no hay streamdeck_xl.companionconfig (p. ej. en la plantilla, sin pads), parte de la base y la
# pagina SWITCHER queda como pagina 1. Idempotente: si ya tenia SWITCHER, la reemplaza.
import copy, gzip, json, os, random, string, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'companion_base_export.companionconfig')
XL = os.path.join(HERE, 'streamdeck_xl.companionconfig')
MAPA = os.path.join(HERE, 'gostream.json')
PROYECTO = os.path.join(os.path.dirname(HERE), 'proyecto.json')

GS_MODULO, GS_VERSION = 'osee-gostream-series', '2.0.0'     # bitfocus/companion-module-osee-gostream-series
PAGINA = 'SWITCHER'
GRID_COLS, GRID_ROWS = 9, 6
FUENTES = {'IN1': 1, 'IN2': 2, 'IN3': 3, 'IN4': 4}          # sourceID del protocolo (Black = 0)
NEGRO_ID = 0
# VIDEO MAP (accion 'outSource' = "Outputs: set video map"): que manda cada salida. Sin feedback en el modulo:
# el boton elegido se marca con la variable gs_map_<salida>. (fila, columna inicial) de cada salida en la pagina.
SALIDAS = [('HDMI 1', 21001, 0, 5), ('HDMI 2', 21002, 1, 5), ('STREAM', 25001, 3, 6)]   # STREAM = Streaming/Rec/UVC
MAPA_FUENTES = [('PGM', 10010), ('PVW', 10011), ('MULTI', 9001)]

ROJO = (0x3A0C0C, 0xE02424)
VERDE = (0x10301E, 0x22B35A)
GRIS = (0x262626, 0x3A3A3A)
AZUL = (0x14243A, 0x2F7DE1)
NARANJA = (0x3A2408, 0xFF9F0A)
TURQUESA = (0x10302E, 0x14B8B8)
BLANCO, LABEL_GRIS = 0xFFFFFF, 0xC8C8C8


def nid(n=21):
    return ''.join(random.choice(string.ascii_letters + string.digits + '_-') for _ in range(n))


def V(v):
    return {'value': v, 'isExpression': False}


fuente = sys.argv[1] if len(sys.argv) > 1 else (XL if os.path.exists(XL) else BASE)
DST = sys.argv[2] if len(sys.argv) > 2 else XL          # 2o argumento opcional: otro archivo de salida
MAPA = sys.argv[3] if len(sys.argv) > 3 else MAPA
cfg = json.loads(gzip.open(fuente).read().decode('utf-8'))
proy = json.load(open(PROYECTO, encoding='utf-8')) if os.path.exists(PROYECTO) else {}
gs = proy.get('gostream', {})
IP = gs.get('ip', '192.168.1.80')
N_IN = max(1, min(4, int(gs.get('entradas', 4))))

# plantilla de boton y conexion OSC (la misma que usan gen_companion*.py)
base = json.loads(gzip.open(BASE).read().decode('utf-8'))
template = base['pages']['1']['controls']['0']['1']
OSC = next((k for k, v in cfg['instances'].items() if v.get('moduleId') == 'generic-osc'), None)
if OSC is None:
    OSC = template['steps']['0']['action_sets']['down'][0]['connectionId']
    cfg['instances'][OSC] = copy.deepcopy(base['instances'][OSC])
cfg['instances'][OSC]['config']['targetPort'] = 7010          # OSC In de TD

def _ids_companion():
    """{moduleId: id de conexion} del Companion de ESTA compu (copia de su base de datos, no la toca): asi los
    botones importados usan las conexiones que ya existen y Companion no crea otra 'gostream' u 'osc'."""
    out = {}
    try:
        import glob, shutil, sqlite3, tempfile
        dbs = sorted(glob.glob(os.path.join(os.environ.get('APPDATA', ''), 'companion', 'v*', 'db.sqlite')),
                     key=os.path.getmtime)
        if not dbs:
            return out
        tmp = tempfile.mkdtemp()
        for s in ('', '-wal', '-shm'):
            if os.path.exists(dbs[-1] + s):
                shutil.copy(dbs[-1] + s, os.path.join(tmp, 'db.sqlite' + s))
        c = sqlite3.connect(os.path.join(tmp, 'db.sqlite'))
        for tabla in ('connections', 'instances'):
            try:
                for i, v in c.execute('select id, value from %s' % tabla):
                    d = json.loads(v)
                    if isinstance(d, dict) and d.get('moduleId') or (isinstance(d, dict) and d.get('instance_type')):
                        out.setdefault(d.get('moduleId') or d.get('instance_type'), i)
            except Exception:
                pass
        c.close()
    except Exception as e:
        print('[aviso] no pude leer las conexiones de Companion:', e)
    return out


def _renombrar_conexion(viejo, nuevo):
    """Cambia el id de una conexion y el de todos los botones que la usan (si no, Companion les quita la accion)."""
    def recorre(x):
        if isinstance(x, dict):
            if x.get('connectionId') == viejo:
                x['connectionId'] = nuevo
            for v in x.values():
                recorre(v)
        elif isinstance(x, list):
            for v in x:
                recorre(v)
    recorre(cfg['pages'])


IDS = _ids_companion()
if IDS.get('generic-osc') and IDS['generic-osc'] != OSC and OSC in cfg['instances']:
    viejo = OSC
    OSC = IDS['generic-osc']
    cfg['instances'][OSC] = cfg['instances'].pop(viejo)
    _renombrar_conexion(viejo, OSC)

# conexion al GoStream: la que ya tenga Companion, o la del archivo, o una nueva (una sola)
GS = IDS.get(GS_MODULO) or next((k for k, v in cfg['instances'].items() if v.get('moduleId') == GS_MODULO), None) or nid()
for k in [k for k, v in cfg['instances'].items() if v.get('moduleId') == GS_MODULO and k != GS]:
    del cfg['instances'][k]
orden = max([v.get('sortOrder', 0) for v in cfg['instances'].values()] + [0]) + 1
cfg['instances'][GS] = {
    'moduleInstanceType': 'connection', 'moduleId': GS_MODULO, 'moduleVersionId': GS_VERSION,
    'updatePolicy': 'stable', 'sortOrder': cfg['instances'].get(GS, {}).get('sortOrder', orden),
    'label': 'gostream', 'isFirstInit': False,
    'config': {'host': IP, 'bonjourDevices': None, 'modelId': 255},      # 255 = Unknown: lo detecta al conectar
    'secrets': {}, 'lastUpgradeIndex': -1, 'enabled': True}


def accion(definicion, conexion, opciones=None):
    return {'id': nid(), 'definitionId': definicion, 'connectionId': conexion,
            'options': {k: V(v) for k, v in (opciones or {}).items()}, 'type': 'action'}


def osc(path, kind, value):
    d, k = {'s': ('send_string', 'string'), 'i': ('send_int', 'int'), 'f': ('send_float', 'float')}[kind]
    a = accion(d, OSC, {'path': path, k: value})
    a['upgradeIndex'] = 3
    return a


def encendido(definicion, conexion, opciones, color):
    """Feedback booleano del modulo: pinta el boton con `color` cuando se cumple."""
    return {'id': nid(), 'type': 'feedback', 'definitionId': definicion, 'connectionId': conexion,
            'options': {k: V(v) for k, v in opciones.items()}, 'isInverted': V(False),
            'styleOverrides': [{'overrideId': nid(), 'elementId': 'box0', 'elementProperty': 'color', 'override': V(color)}]}


def variable_igual(var, valor, color):
    return {'id': nid(), 'type': 'feedback', 'definitionId': 'variable_value', 'connectionId': 'internal',
            'options': {'variable': V('custom:' + var), 'op': V('eq'), 'value': V(str(valor))}, 'isInverted': V(False),
            'styleOverrides': [{'overrideId': nid(), 'elementId': 'box0', 'elementProperty': 'color', 'override': V(color)}]}


def boton(texto, colores, acciones, feedbacks=(), valor=None):
    b = copy.deepcopy(template)
    capas = b['style']['layers']
    capas[0]['decoration'] = V('none')
    txt = None
    for l in capas:
        if l['type'] == 'box':
            l['color'] = V(colores[0])
        if l['type'] == 'text' and txt is None:
            txt = l
    def capa(l, t, size, y, h, valign, color):
        l['text'] = V(t)
        l['x'], l['width'], l['y'], l['height'] = V(0), V(100), V(y), V(h)
        l['fontsize'] = V(round(size * 100.0 / h, 1))
        l['fontsizeAllowShrink'] = V(True)
        l['halign'], l['valign'], l['color'] = V('center'), V(valign), V(color)
        l['outlineColor'] = V(0xFF000000)
    if valor is None:
        capa(txt, texto, 18, 0, 100, 'center', BLANCO)
    else:
        val = copy.deepcopy(txt)
        val['id'], val['name'] = 'text1', 'Valor'
        capa(txt, texto + ':', 15, 4, 40, 'bottom', LABEL_GRIS)
        capa(val, valor, 18, 46, 50, 'top', BLANCO)
        capas.append(val)
    b['steps']['0']['action_sets']['down'] = list(acciones)
    b['feedbacks'] = list(feedbacks)
    return b


celdas, mapa = {}, {'pgm': {}, 'pvw': {}}
for k, (nombre, sid) in enumerate(list(FUENTES.items())[:N_IN] + [('NEGRO', NEGRO_ID)]):
    celdas[(0, k)] = boton('PGM\n' + nombre, ROJO, [accion('pgmIndex', GS, {'Source': sid})],
                           [encendido('program_bg', GS, {'Source': sid}, ROJO[1])])
    celdas[(1, k)] = boton('PVW\n' + nombre, VERDE, [accion('pvwIndex', GS, {'Source': sid})],
                           [encendido('preview_bg', GS, {'Source': sid}, VERDE[1])])
    mapa['pgm'][str(sid)] = [0, k]
    mapa['pvw'][str(sid)] = [1, k]
fila3 = [('CUT', ROJO, accion('cutTransition', GS)), ('AUTO', NARANJA, accion('autoTransition', GS)),
         ('MIX', GRIS, accion('transitionStyle', GS, {'transitionStyle': 0})),
         ('DIP', GRIS, accion('transitionStyle', GS, {'transitionStyle': 1})),
         ('WIPE', GRIS, accion('transitionStyle', GS, {'transitionStyle': 2})),
         ('FTB', ROJO, accion('ftb', GS)), ('PREV', AZUL, accion('previewTransition', GS, {'prevEnable': 2}))]
for k, (t, c, a) in enumerate(fila3):
    fb = [encendido('TransitionStyle', GS, {'transitionStyle': k - 2}, c[1])] if t in ('MIX', 'DIP', 'WIPE') else []
    celdas[(2, k)] = boton(t, c, [a], fb)
mapa['cut'], mapa['auto'] = [2, 0], [2, 1]
# fila 4: el autocorte de TD (modulo ctl_gostream). TD manda las variables gs_* de vuelta.
celdas[(3, 0)] = boton('AUTO\nCORTE', NARANJA, [osc('/td/show/inc/Gsauto', 'i', 1)],
                       [variable_igual('gs_auto', 'ON', NARANJA[1])], valor='$(custom:gs_auto)')
celdas[(3, 1)] = boton('SIGUIENTE', TURQUESA, [osc('/td/show/Gssiguiente', 'i', 1)])
celdas[(3, 2)] = boton('CADA\n-', GRIS, [osc('/td/show/inc/Gscada', 'i', -1)])
celdas[(3, 3)] = boton('CADA', (0x000000, 0x000000), [], valor='$(custom:gs_cada)')
celdas[(3, 4)] = boton('CADA\n+', GRIS, [osc('/td/show/inc/Gscada', 'i', 1)])
celdas[(3, 5)] = boton('AL AIRE', (0x000000, 0x000000), [], valor='$(custom:gs_actual)')
# (la columna 9 = navegacion: se llena abajo, cuando ya se sabe en que numero quedo cada pagina)
# VIDEO MAP: HDMI 1 / HDMI 2 / STREAM -> PGM · PVW · MULTI (el elegido, encendido)
MORADO = (0x2E1433, 0xA23BC4)
for nombre, salida, fila, col in SALIDAS:
    for k, (fn, sid) in enumerate(MAPA_FUENTES):
        celdas[(fila, col + k)] = boton(nombre + '\n' + fn, MORADO,
                                        [accion('outSource', GS, {'outputID': salida, 'SourceId_%d' % salida: sid}),
                                         accion('custom_variable_set_value', 'internal',
                                                {'name': 'gs_map_%d' % salida, 'create': False, 'value': str(sid)})],
                                        [variable_igual('gs_map_%d' % salida, sid, MORADO[1])])

# ---------------------------------------------------------------- pagina VVEB (modulo lzx_vveb)
# NOTA: los FX GLOBALES (VVEB incluido) se arman con control/gen_companion_fx_globales.py (lo lee fx_globales.json).
# Lo de aqui abajo queda desactivado; se deja por historico pero `vv` ya no se pega al config.
#   fila 1  VVEB ON · FREEZE · CLEAR · A/B · COLORIZE · INVERT · SCAN · TILE
#   fila 2  REFLECT · SPIN · X MIRROR · Y MIRROR · X SCROLL · Y SCROLL · PATCH · KEY
#   fila 3  MIDI MIX (cuando las filas 2-3 del MIDI Mix mueven el VVeb)
#   tira + perillas  HUE · DELAY · ZOOM · ROTACION · X · Y   (girar = ±2 %, apretar = valor de fabrica)
# TD manda las variables vveb_* (lzx_vveb/vveb_ctl.avisar) para que cada tecla y pantallita diga como esta.
vv = {}
TOGGLES = [('VVEB\nON', 'Vvebon', ROJO), ('FREEZE', 'Vvebfreeze', AZUL), ('CLEAR', 'Vvebclear', NARANJA),
           None, ('COLORIZE', 'Vvebcolorize', GRIS), ('INVERT', 'Vvebinvert', GRIS), ('SCAN', 'Vvebscan', GRIS),
           ('TILE', 'Vvebtile', GRIS), ('REFLECT', 'Vvebreflect', GRIS), ('SPIN', 'Vvebspin', GRIS),
           ('X\nMIRROR', 'Vvebxmirror', GRIS), ('Y\nMIRROR', 'Vvebymirror', GRIS), ('X\nSCROLL', 'Vvebxscroll', GRIS),
           ('Y\nSCROLL', 'Vvebyscroll', GRIS)]
for k, t in enumerate(TOGGLES):
    if t is None:
        continue
    texto, par, col = t
    var = 'vveb_' + par[4:].lower()
    vv[(k // 8, k % 8)] = boton(texto, col, [osc('/td/show/inc/' + par, 'i', 1)], [variable_igual(var, 'ON', col[1])])
vv[(0, 3)] = boton('A / B', TURQUESA, [osc('/td/show/inc/Vvebpreview', 'i', 1)], valor='$(custom:vveb_preview)')
vv[(1, 6)] = boton('PATCH', GRIS, [osc('/td/show/inc/Vvebpatchmode', 'i', 1)], valor='$(custom:vveb_patchmode)')
vv[(1, 7)] = boton('KEY', GRIS, [osc('/td/show/inc/Vvebkeytype', 'i', 1)], valor='$(custom:vveb_keytype)')
vv[(2, 0)] = boton('MIDI MIX', TURQUESA, [osc('/td/show/inc/Vvebmidimix', 'i', 1)], valor='$(custom:vveb_midimix)')
FILA_LCD, FILA_PERILLA, PERILLA_COLS = 4, 5, [0, 2, 3, 5, 6, 8]       # + XL: tira (6 pantallitas) y perillas
PERILLAS = [('HUE', 'Vvebhue', 0.5), ('DELAY', 'Vvebdelaytime', 0.0), ('ZOOM', 'Vvebzoom', 0.5),
            ('ROTACION', 'Vvebrotation', 0.5), ('X', 'Vvebx', 0.5), ('Y', 'Vveby', 0.5)]
for c, (nombre, par, fabrica) in zip(PERILLA_COLS, PERILLAS):
    var = 'vveb_' + par[4:].lower()
    vv[(FILA_LCD, c)] = boton(nombre, (0x2E1433, 0x2E1433), [osc('/td/show/' + par, 'f', fabrica)], valor='$(custom:%s)' % var)
    p = boton('', (0x000000, 0x000000), [osc('/td/show/' + par, 'f', fabrica)])
    p['options']['rotaryActions'] = True
    p['steps']['0']['action_sets']['rotate_left'] = [osc('/td/show/inc/' + par, 'f', -0.02)]
    p['steps']['0']['action_sets']['rotate_right'] = [osc('/td/show/inc/' + par, 'f', 0.02)]
    vv[(FILA_PERILLA, c)] = p

# ---------------------------------------------------------------- paginas al final (reemplazan las que hubiera)
NOMBRES = (PAGINA, 'VVEB')
paginas = [p for k, p in sorted(cfg['pages'].items(), key=lambda kv: int(kv[0])) if p.get('name') not in NOMBRES]
if os.path.abspath(fuente) == os.path.abspath(BASE):     # sin Stream Deck armado: solo estas paginas
    paginas = []
    print('[aviso] no hay streamdeck_xl.companionconfig: SWITCHER queda como pagina 1, sin MENU. '
          'Corre antes gen_companion_xl.py para que la pagina 1 sea el MENU.')
for p in paginas:
    if not isinstance(p.get('pageVariables'), list):     # {} rompe el import completo ("e is not iterable")
        p['pageVariables'] = []
for k in [k for k, v in cfg['instances'].items() if v.get('moduleInstanceType') == 'surface']:
    del cfg['instances'][k]                              # las superficies van en surfaceInstances, no aqui
antes = len(paginas)                                       # paginas de TD (pads) que ya estaban
numero, n_vveb = antes + 1, antes + 2


def ir(texto, pagina, color=TURQUESA):
    return boton(texto, color, [accion('set_page', 'internal', {'surfaceId': 'self', 'page': pagina})])


# columna 9: navegacion (VOLVER ya no: en la plantilla la pagina 1 ERA la del switcher y no hacia nada)
if antes:
    celdas[(1, 8)] = ir('INICIO', 1, GRIS)
    # y de regreso: en cada pagina de pads, la tecla de abajo de la columna 9 (REC FUENTE) pasa a SWITCHER
    for p in paginas:
        fila = p.setdefault('controls', {}).setdefault('3', {})
        b = fila.get('8')
        txt = ' '.join(l.get('text', {}).get('value', '') for l in (b or {}).get('style', {}).get('layers', [])
                       if l.get('type') == 'text') if b else ''
        if b is None or 'REC' in txt.upper() or 'SWITCHER' in txt.upper():
            fila['8'] = ir('SWITCHER', numero)
        else:
            print('[aviso] pagina %r: su tecla de abajo de la columna 9 es %r; no la cambio' % (p.get('name'), txt))


def pagina_nueva(nombre, cel):
    p = copy.deepcopy(base['pages']['1'])
    p['id'] = nid()
    p['name'] = nombre
    p['gridSize'] = {'minRow': 0, 'maxRow': GRID_ROWS - 1, 'minColumn': 0, 'maxColumn': GRID_COLS - 1}
    p['controls'] = {str(r): {} for r in range(GRID_ROWS)}
    for (r, c), b in cel.items():
        p['controls'][str(r)][str(c)] = b
    return p


paginas += [pagina_nueva(PAGINA, celdas)]      # VVEB sale: lo arma gen_companion_fx_globales.py
cfg['pages'] = {str(i): p for i, p in enumerate(paginas, start=1)}

VARS_VVEB = [('vveb_' + t[1][4:].lower(), 'VVeb: ' + t[1][4:]) for t in TOGGLES if t] + \
            [('vveb_' + p[4:].lower(), 'VVeb: ' + p[4:] + ' (%)') for _n, p, _f in PERILLAS] + \
            [('vveb_preview', 'VVeb: previo A/B'), ('vveb_patchmode', 'VVeb: patch mode'),
             ('vveb_keytype', 'VVeb: key type'), ('vveb_midimix', 'VVeb: MIDI Mix filas 2-3')]
for n, d, dv in (('gs_auto', 'AUTOCORTE del switcher ON/vacio (ctl_gostream)', ''),
                 ('gs_cada', 'Cada cuantos segundos corta (ctl_gostream)', '-'),
                 ('gs_actual', 'Fuente al aire del switcher (ctl_gostream)', '-')) + tuple(
                ('gs_map_%d' % s, 'Video map: que manda %s (sourceID)' % n, '') for n, s, _f, _c in SALIDAS) + tuple(
                (n, d, '') for n, d in VARS_VVEB):
    cfg.setdefault('custom_variables', {})[n] = {'description': d, 'defaultValue': dv, 'persistCurrentValue': False,
                                                 'sortOrder': len(cfg['custom_variables'])}

with gzip.open(DST, 'wb') as f:
    f.write(json.dumps(cfg, separators=(',', ':')).encode('utf-8'))
mapa.update(pagina=numero, entradas=N_IN, ip=IP)
with open(MAPA, 'w', encoding='utf-8') as f:
    json.dump(mapa, f, indent=1)
print('SWITCHER = pagina %d de %s · GoStream en %s:19010 · %d entradas' % (numero, os.path.basename(DST), IP, N_IN))
print('mapa para TD ->', MAPA)
print('Importar en Companion: Import / Export -> Import -> %s (COMPLETO, no solo SWITCHER)' % DST)
