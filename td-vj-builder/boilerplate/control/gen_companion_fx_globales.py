# gen_companion_fx_globales.py — pagina FX GLOBALES del Stream Deck + XL (reemplaza VVEB del gostream).
# Lee control/fx_globales.json (que FX hay en este show, lo escribe setup_fx_globales.py en TD).
#
# Pagina FX GLOBALES (indice) — la cadena a la mano:
#   fila 1  ENTRADA · FEEDBACK · CIRCUIT B. · VVEB (si esta)                 abrir cada uno
#   fila 2  ON de cada FX (rojo = al aire, gris = apagado)
#   fila 3  A/B de cada FX (turquesa cuando ensena ANTES)
#   col 9   INICIO
#
# Pagina de cada FX:
#   fila 1  ON · A/B · VOLVER                                                 encabezado comun
#   filas 2-3  cada custom par del FX como tecla (menu / toggle / float): girando ±2 %, apretar = de fabrica
#   tira/perillas  los primeros 6 floats (mismo contrato que VVEB)
#   col 9   INICIO · FXG · siguiente FX · FX anterior
#
# Uso (despues de gen_companion_xl.py y, si hay switcher, antes/despues de gen_companion_gostream.py):
#   python control/gen_companion_fx_globales.py
import copy, gzip, json, os, random, string, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'companion_base_export.companionconfig')
XL = os.path.join(HERE, 'streamdeck_xl.companionconfig')
FXCFG = os.path.join(HERE, 'fx_globales.json')
FXG = 'FXG'            # nombre de la pagina indice
GRID_COLS, GRID_ROWS = 9, 6
FILA_LCD, FILA_PERILLA = 4, 5
PERILLA_COLS = [0, 2, 3, 5, 6, 8]

ROJO = (0x3A0C0C, 0xE02424)
VERDE = (0x10301E, 0x22B35A)
GRIS = (0x262626, 0x3A3A3A)
AZUL = (0x14243A, 0x2F7DE1)
NARANJA = (0x3A2408, 0xFF9F0A)
TURQUESA = (0x10302E, 0x14B8B8)
MORADO = (0x2E1433, 0xA23BC4)
NEGRO = (0x000000, 0x000000)
BLANCO, LABEL_GRIS = 0xFFFFFF, 0xC8C8C8

if not os.path.exists(FXCFG):
    sys.exit('No existe control/fx_globales.json: corre builders/herramientas/setup_fx_globales.py en TD.')
FX = json.load(open(FXCFG, encoding='utf-8'))['fx']            # [{clave, nombre}, ...]

if os.path.exists(XL):
    cfg = json.loads(gzip.open(XL).read().decode('utf-8'))
else:
    cfg = json.loads(gzip.open(BASE).read().decode('utf-8'))
base = json.loads(gzip.open(BASE).read().decode('utf-8'))
template = base['pages']['1']['controls']['0']['1']
OSC = next((k for k, v in cfg['instances'].items() if v.get('moduleId') == 'generic-osc'), None)
if OSC is None:
    OSC = template['steps']['0']['action_sets']['down'][0]['connectionId']
    cfg['instances'][OSC] = copy.deepcopy(base['instances'][OSC])
cfg['instances'][OSC]['config']['targetPort'] = 7010


def nid(n=21):
    return ''.join(random.choice(string.ascii_letters + string.digits + '_-') for _ in range(n))


def V(v):
    return {'value': v, 'isExpression': False}


def accion(definicion, conexion, opciones=None):
    return {'id': nid(), 'definitionId': definicion, 'connectionId': conexion,
            'options': {k: V(v) for k, v in (opciones or {}).items()}, 'type': 'action'}


def osc(path, kind, value):
    d, k = {'s': ('send_string', 'string'), 'i': ('send_int', 'int'), 'f': ('send_float', 'float')}[kind]
    a = accion(d, OSC, {'path': path, k: value})
    a['upgradeIndex'] = 3
    return a


def varigual(var, valor, color):
    return {'id': nid(), 'type': 'feedback', 'definitionId': 'variable_value', 'connectionId': 'internal',
            'options': {'variable': V('custom:' + var), 'op': V('eq'), 'value': V(str(valor))},
            'isInverted': V(False),
            'styleOverrides': [{'overrideId': nid(), 'elementId': 'box0', 'elementProperty': 'color',
                                'override': V(color)}]}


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


def ir(texto, pagina, color=TURQUESA):
    return boton(texto, color, [accion('set_page', 'internal', {'surfaceId': 'self', 'page': pagina})])


def perilla(par):
    b = boton('', NEGRO, [osc('/td/fxg/' + par['fxkey'] + '/' + par['name'], 'f', 0)])
    b['options']['rotaryActions'] = True
    b['steps']['0']['action_sets']['rotate_left'] = [osc('/td/fxg/' + par['fxkey'] + '/' + par['name'], 'f', -1)]
    b['steps']['0']['action_sets']['rotate_right'] = [osc('/td/fxg/' + par['fxkey'] + '/' + par['name'], 'f', 1)]
    return b


def pagina_indice():
    celdas = {}
    # fila 1: ENTRADA + cada FX como boton de pagina. Fila 2 y 3: ON y A/B como las de cada pagina.
    celdas[(0, 0)] = boton('ENTRADA', (0x1A1A1A, 0x1A1A1A), [], valor='visual + escena')
    celdas[(1, 0)] = boton('', (0x000000, 0x000000), [])
    celdas[(2, 0)] = boton('', (0x000000, 0x000000), [])
    for i, fx in enumerate(FX, start=1):
        celdas[(0, i)] = ir(fx['nombre'], 'FX_' + fx['clave'].upper(), MORADO)
        on = boton('ON', ROJO, [osc('/td/fxg/' + fx['clave'] + '/On', 'i', 1)],
                   [varigual('fxg_%s_on' % fx['clave'], 'ON', ROJO[1])], valor='$(custom:fxg_%s_on)' % fx['clave'])
        celdas[(1, i)] = on
        ab = boton('A / B', TURQUESA, [osc('/td/fxg/' + fx['clave'] + '/Preview', 'i', 1)],
                   [varigual('fxg_%s_preview' % fx['clave'], 'SIN', TURQUESA[1])],
                   valor='$(custom:fxg_%s_preview)' % fx['clave'])
        celdas[(2, i)] = ab
    # fila 4: RESET TODO (todos los FX a su default)
    celdas[(3, 0)] = boton('RESET\nTODO', (0x3A0C0C, 0xE02424),
                           [osc('/td/fxg/reset', 's', 'all')])
    celdas[(0, 8)] = ir('INICIO', 1, GRIS)
    return celdas


def pars_del_fx(clave):
    """Lee los custom pars del FX desde TD si esta vivo, o cae a una lista corta por defecto."""
    POR_DEFECTO = {
        'bl': [('Arriba', 'm'), ('Modo', 'm'), ('Opacidad', 'f'), ('Lumausar', 't'),
               ('Lumamin', 'f'), ('Lumamax', 'f'), ('Soft', 'f')],
        'fb': [('Huerange', 'f'), ('Hueoffset', 'f'), ('Valuemult', 'f'), ('Alphamult', 'f'), ('Reset', 'p')],
        'cb': [('Power', 't'), ('Pulse', 'p'), ('Fx1', 't'), ('Amount', 'f'), ('Tx', 'f'), ('Ty', 'f'),
               ('Vstep', 'f'), ('Fx2', 't'), ('Fx3', 't'), ('Period', 'f'), ('Fx4', 't'), ('Fx5', 't')],
        'vveb': [('Vvebfreeze', 't'), ('Vvebclear', 'p'), ('Vvebhue', 'f'), ('Vvebsat', 'f'), ('Vvebcontrast', 'f'),
                 ('Vvebzoom', 'f'), ('Vvebrotation', 'f'), ('Vvebx', 'f'), ('Vveby', 'f'), ('Vvebdelaytime', 'f')],
    }
    return [{'fxkey': clave, 'name': n, 'tipo': t} for n, t in POR_DEFECTO.get(clave, [])]


def pagina_fx(idx):
    fx = FX[idx]
    k = fx['clave']
    celdas = {}
    celdas[(0, 0)] = boton('ON', ROJO, [osc('/td/fxg/%s/On' % k, 'i', 1)],
                           [varigual('fxg_%s_on' % k, 'ON', ROJO[1])], valor='$(custom:fxg_%s_on)' % k)
    celdas[(0, 1)] = boton('A / B', TURQUESA, [osc('/td/fxg/%s/Preview' % k, 'i', 1)],
                           [varigual('fxg_%s_preview' % k, 'SIN', TURQUESA[1])], valor='$(custom:fxg_%s_preview)' % k)
    celdas[(0, 2)] = boton('RESET', (0x3A0C0C, 0xE02424), [osc('/td/fxg/%s/Reset' % k, 'i', 1)])
    celdas[(0, 3)] = ir('VOLVER', 'FXG', GRIS)
    pars = pars_del_fx(k)
    # filas 2-3: cada custom par de la A a la Z (tira / perillas = los 6 primeros floats)
    casillas = [(r, c) for r in (1, 2) for c in range(8)]
    for (r, c), p in zip(casillas, pars):
        if p['tipo'] == 'p':
            celdas[(r, c)] = boton(p['name'].upper(), NARANJA, [osc('/td/fxg/%s/%s' % (k, p['name']), 'i', 1)])
        elif p['tipo'] == 't':
            celdas[(r, c)] = boton(p['name'].upper(), AZUL, [osc('/td/fxg/%s/%s' % (k, p['name']), 'i', 1)],
                                   [varigual('fxg_%s_%s' % (k, p['name'].lower()), 'ON', AZUL[1])])
        elif p['tipo'] == 'm':
            celdas[(r, c)] = boton(p['name'].upper(), (0x1A1A1A, 0x1A1A1A),
                                   [osc('/td/fxg/%s/%s' % (k, p['name']), 'i', 1)],
                                   valor='$(custom:fxg_%s_%s)' % (k, p['name'].lower()))
        else:
            celdas[(r, c)] = boton(p['name'].upper(), MORADO, [osc('/td/fxg/%s/%s' % (k, p['name']), 'f', 0)],
                                   valor='$(custom:fxg_%s_%s)' % (k, p['name'].lower()))
    floats = [p for p in pars if p['tipo'] == 'f']
    for c, p in zip(PERILLA_COLS, floats[:6]):
        var = 'fxg_%s_%s' % (k, p['name'].lower())
        celdas[(FILA_LCD, c)] = boton(p['name'].upper(), MORADO,
                                      [osc('/td/fxg/%s/%s' % (k, p['name']), 'f', 0)],
                                      valor='$(custom:%s)' % var)
        celdas[(FILA_PERILLA, c)] = perilla(p)
    # col 9: INICIO, FXG, siguiente, anterior
    celdas[(0, 8)] = ir('INICIO', 1, GRIS)
    celdas[(1, 8)] = ir('FXG', 'FXG', TURQUESA)
    celdas[(2, 8)] = ir('SIG. FX', 'FX_' + FX[(idx + 1) % len(FX)]['clave'].upper(), (0x1A1A1A, 0x1A1A1A))
    celdas[(3, 8)] = ir('FX ANT.', 'FX_' + FX[(idx - 1) % len(FX)]['clave'].upper(), (0x1A1A1A, 0x1A1A1A))
    return celdas


# ---------------------------------------------------------------- pegar paginas (reemplaza VVEB si existe)
QUITAR = {'VVEB', FXG} | {'FX_' + f['clave'].upper() for f in FX}
paginas = [p for k, p in sorted(cfg['pages'].items(), key=lambda kv: int(kv[0])) if p.get('name') not in QUITAR]
antes = len(paginas)
for p in paginas:                   # ya lo hace gen_companion_gostream, pero este tambien puede correr solo
    if not isinstance(p.get('pageVariables'), list):
        p['pageVariables'] = []
for k in [k for k, v in cfg['instances'].items() if v.get('moduleInstanceType') == 'surface']:
    del cfg['instances'][k]


def pagina(nombre, celdas):
    p = copy.deepcopy(base['pages']['1'])
    p['id'] = nid()
    p['name'] = nombre
    p['gridSize'] = {'minRow': 0, 'maxRow': GRID_ROWS - 1, 'minColumn': 0, 'maxColumn': GRID_COLS - 1}
    p['controls'] = {str(r): {} for r in range(GRID_ROWS)}
    for (r, c), b in celdas.items():
        p['controls'][str(r)][str(c)] = b
    return p


paginas.append(pagina(FXG, pagina_indice()))
for i, fx in enumerate(FX):
    paginas.append(pagina('FX_' + fx['clave'].upper(), pagina_fx(i)))
cfg['pages'] = {str(i): p for i, p in enumerate(paginas, start=1)}

# boton FX GLOBALES en la pagina MENU (fila 3 columna 9 del XL, junto al SWITCHER si existe)
menu = next((p for p in paginas if p['name'] == 'MENU'), None)
if menu is not None:
    MORADO_MENU = (0x2E1433, 0xA23BC4)
    b = ir('FX\nGLOBALES', FXG, MORADO_MENU)
    menu['controls'].setdefault('2', {})['8'] = b

# cada boton 'set_page' con un NOMBRE conocido: pasa a NUMERO (como gen_companion_xl.py)
num = {p['name']: i for i, p in enumerate(paginas, start=1)}
for p in paginas:
    for row in p['controls'].values():
        for b in row.values():
            for st in b.get('steps', {}).values():
                for al in st['action_sets'].values():
                    for a in (al or []):
                        if a.get('definitionId') == 'set_page':
                            v = a['options']['page']['value']
                            if v in num:
                                a['options']['page'] = V(num[v])

# variables (TD manda las fxg_*)
VARS = [('fxg_%s_on' % f['clave'], 'ON de ' + f['nombre'], '') for f in FX]
VARS += [('fxg_%s_preview' % f['clave'], 'A/B de ' + f['nombre'] + ': CON / SIN', 'CON') for f in FX]
for f in FX:
    for p in pars_del_fx(f['clave']):
        VARS.append(('fxg_%s_%s' % (f['clave'], p['name'].lower()), f['nombre'] + ': ' + p['name'], ''))
for n, d, dv in VARS:
    cfg.setdefault('custom_variables', {})[n] = {'description': d, 'defaultValue': dv,
                                                 'persistCurrentValue': False,
                                                 'sortOrder': len(cfg['custom_variables'])}

with gzip.open(XL, 'wb') as f:
    f.write(json.dumps(cfg, separators=(',', ':')).encode('utf-8'))
print('FX GLOBALES: pagina %d · %d FX · %d paginas totales (antes %d)' % (
    num[FXG], len(FX), len(paginas), antes))
print('Importar en Companion: Import / Export -> Import -> %s (COMPLETO)' % XL)
