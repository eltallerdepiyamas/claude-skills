# ui_memorias — MEMORIAS POR VISUAL con morph (Issue #2): guardar como esta el visual al aire (sus sliders, extras y,
# si se quiere, su pagina Audio) en 4 lugares y regresar a una de un toque, de golpe o en N compases al BPM del show.
#   Pagina Memorias de /project2/show (aparece sola en AJUSTES > CONTROLES de la UI):
#     MEMORIAS DEL VISUAL AL AIRE: IR A 1-4 · GUARDAR 1-4 · lectura de cuales tiene
#     AJUSTES: Transicion (corte · 1 · 2 · 4 · 8 compases) · Incluir audio
#   Stream Deck / MIDI: ui_lib.elegir('MEMORIA', '2') = ir a la 2 · elegir('MEMORIAGUARDAR', '2') = guardar en la 2.
#   Se guardan en control/memorias.json del show (por nombre de visual), al momento: no dependen de guardar el .toe.
# Solo toca parametros CONSTANTES (lo ligado a otra cosa, expresiones o exports, no se mueve). Apagado por default:
# instalarlo no cambia lo que se ve.
S = op('/project2/show')
R = op('/project2')

LIB = r'''# memorias_lib — MEMORIAS POR VISUAL (lo escribe modulos/ui_memorias/instalar.py; no editar aqui)
import json, os, time
LUGARES = 4
SALTAR = ('Bypass', 'Resetfb', 'Energy', 'Audiochop', 'Hay', 'Nombre')
PAGINAS = ('Visual', 'Filter', 'Layout', 'Efecto', 'Fx')        # la del contrato de 5 sliders (+ extras)
ARCHIVO = project.folder + '/control/memorias.json'
_M = {'morph': None}


def _S():
    return op('/project2/show')


def base():
    """La base del visual AL AIRE (sigue switch2 hacia atras)."""
    v = op('/project2/vis_knobs_lib')
    try:
        return v.module.active_base() if v is not None else None
    except Exception:
        return None


def llave(b):
    """Nombre estable del visual: el builder lo deja en store('nombre'); si no, el nombre de la base."""
    return str(b.fetch('nombre', '', search=False) or b.name) if b is not None else ''


def pars(b):
    """Lo que se guarda: parametros propios CONSTANTES de la pagina del contrato (y de Audio si se pide), sin colores."""
    paginas = PAGINAS + (('Audio',) if _S().par.Memaudio.eval() else ())
    r = []
    for p in b.customPars:
        if p.page is None or p.page.name not in paginas or p.name.startswith(SALTAR):
            continue
        if p.readOnly or p.mode != ParMode.CONSTANT or p.style in ('Pulse', 'Momentary', 'Header', 'Str', 'File',
                                                                     'Folder', 'TOP', 'CHOP', 'COMP', 'DAT', 'OP',
                                                                     'Python', 'Object', 'RGB', 'RGBA'):
            continue                                  # RGB: el color lo pone la PALETA, una memoria no lo regresa
        r.append(p)
    return r


_CACHE = {'mt': None, 'd': {}, 't': -1.0}


def _leer():
    """La lectura del show la pide cada cuadro: el archivo se vuelve a leer solo si cambio (y a lo mucho 1 vez / s)."""
    if absTime.seconds - _CACHE['t'] < 1.0 and _CACHE['mt'] is not None:
        return _CACHE['d']
    _CACHE['t'] = absTime.seconds
    try:
        mt = os.path.getmtime(ARCHIVO)
        if mt != _CACHE['mt']:
            with open(ARCHIVO, encoding='utf-8') as f:
                _CACHE['d'] = json.load(f)
            _CACHE['mt'] = mt
    except (OSError, ValueError):
        _CACHE['mt'], _CACHE['d'] = 0, {}
    return _CACHE['d']


def _escribir(d):
    tmp = ARCHIVO + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
    os.replace(tmp, ARCHIVO)
    _CACHE['mt'], _CACHE['d'], _CACHE['t'] = os.path.getmtime(ARCHIVO), d, absTime.seconds


def guardar(n):
    b = base()
    if b is None:
        return 'no hay visual al aire'
    d = _leer()
    vals = {p.name: p.eval() for p in pars(b)}
    d.setdefault(llave(b), {})[str(n)] = {'valores': vals, 't': time.strftime('%Y-%m-%d %H:%M')}
    _escribir(d)
    return 'GUARDADA %d · %s (%d parametros)' % (n, llave(b), len(vals))


def compases():
    m = str(_S().par.Memmorph.eval())
    return 0 if m == 'corte' else int(m)


def bpm():
    S = _S()
    try:
        return float(S.par.Tempobpm.eval()) if S.par.Tempoauto.eval() else float(S.par.Tempomanual.eval())
    except Exception:
        return 120.0


def ir(n):
    b = base()
    if b is None:
        return 'no hay visual al aire'
    mem = _leer().get(llave(b), {}).get(str(n))
    if mem is None:
        return 'la %d esta vacia en %s' % (n, llave(b))
    destino = {}
    for p in pars(b):
        if p.name in mem['valores']:
            destino[p] = mem['valores'][p.name]
    k = compases()
    if k == 0:
        for p, v in destino.items():
            p.val = v
        _M['morph'] = None
        return 'MEMORIA %d (corte)' % n
    dur = k * 4 * 60.0 / max(bpm(), 30.0)
    _M['morph'] = {'t0': absTime.seconds, 'dur': dur, 'base': b.path, 'n': n,
                   'ini': {p.name: p.eval() for p in destino}, 'fin': {p.name: v for p, v in destino.items()}}
    return 'MEMORIA %d en %d compases (%.1f s)' % (n, k, dur)


def cuadro():
    """Morph (Execute DAT reloj): numeros se mezclan suave; menus y switches cambian a la mitad."""
    mo = _M.get('morph')
    if not mo:
        return
    t = min(1.0, (absTime.seconds - mo['t0']) / mo['dur'])
    s = t * t * (3.0 - 2.0 * t)
    b = op(mo['base'])
    if b is None:
        _M['morph'] = None
        return
    for nombre, fin in mo['fin'].items():
        try:
            p = b.par[nombre]
            if p is None or p.mode != ParMode.CONSTANT:
                continue                                  # alguien lo ligo / lo movio a mano: se respeta
            ini = mo['ini'][nombre]
            if isinstance(fin, (int, float)) and not isinstance(fin, bool) and isinstance(ini, (int, float)) and not p.isMenu:
                v = ini + (fin - ini) * s
                p.val = int(round(v)) if p.isInt else v
            elif t >= 0.5:
                p.val = fin
        except Exception:
            pass
    if t >= 1.0:
        _M['morph'] = None


def cancelar():
    _M['morph'] = None


def lectura():
    b = base()
    if b is None:
        return 'sin visual al aire'
    mems = _leer().get(llave(b), {})
    tiene = ' '.join(str(i) if str(i) in mems else '-' for i in range(1, LUGARES + 1))
    mo = _M.get('morph')
    extra = (' · MORPH a la %d' % mo['n']) if mo else ''
    return '%s · memorias [%s]%s' % (llave(b), tiene, extra)


def elegir(tipo, dato):
    """ui_lib.elegir: botones de la UI y teclas del Stream Deck (/td/xl/elegir "MEMORIA|2")."""
    if tipo == 'MEMORIA':
        debug('memorias: ' + ir(int(dato)))
        return True
    if tipo == 'MEMORIAGUARDAR':
        debug('memorias: ' + guardar(int(dato)))
        return True
    return False
'''

REL = r'''# reloj — ui_memorias: avanza el morph cada cuadro
def onFrameStart(frame):
    op('memorias_lib').module.cuadro()
    return
'''

PEX = r'''# pulsos — ui_memorias: botones IR A / GUARDAR de la pagina Memorias
def onPulse(par):
    m = op('memorias_lib').module
    n = par.name
    if n.startswith('Memir'):
        debug('memorias: ' + m.ir(int(n[-1])))
    elif n.startswith('Memguardar'):
        debug('memorias: ' + m.guardar(int(n[-1])))
    return
'''

C = R.op('ui_memorias') or R.create(baseCOMP, 'ui_memorias')
C.comment = 'MEMORIAS POR VISUAL (modulos/ui_memorias). Pagina Memorias del show.'
exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
lugar_modulo(C, r'ia_\w+|vig_\w+|ui_memorias')


def nodo(tipo, nombre, x, y):
    o = C.op(nombre) or C.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


lib = nodo(textDAT, 'memorias_lib', 0, 0)
lib.text = LIB
rel = nodo(executeDAT, 'reloj', 0, -150)
rel.text = REL
rel.par.framestart = True
rel.par.active = True
px = nodo(parameterexecuteDAT, 'pulsos', 200, -150)
px.text = PEX
px.par.op = S.path
px.par.pars = 'Memir* Memguardar*'
px.par.onpulse = True
px.par.valuechange = False

# el boton / tecla llega por ui_lib.elegir -> cada uimod_* de la UI; este modulo deja el suyo
U = R.op('ui_perform')
if U is not None:
    um = U.op('uimod_memorias') or U.create(textDAT, 'uimod_memorias')
    um.text = ("# uimod_memorias — MEMORIA|n y MEMORIAGUARDAR|n (lo escribe modulos/ui_memorias/instalar.py)\n"
               "def elegir(tipo, dato):\n    return op('/project2/ui_memorias/memorias_lib').module.elegir(tipo, dato)\n")
    um.nodeX, um.nodeY = -600, -1050

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Memorias'), None) or S.appendCustomPage('Memorias')
for i in range(1, 5):
    if not hasattr(S.par, 'Memir%d' % i):
        pg.appendPulse('Memir%d' % i, label='IR A %d' % i)
for i in range(1, 5):
    if not hasattr(S.par, 'Memguardar%d' % i):
        pg.appendPulse('Memguardar%d' % i, label='Guardar en %d (como esta ahorita)' % i)
if not hasattr(S.par, 'Memmorph'):
    p = pg.appendMenu('Memmorph', label='Transicion')[0]
    p.menuNames = ['corte', '1', '2', '4', '8']
    p.menuLabels = ['Corte (de golpe)', '1 compas', '2 compases', '4 compases', '8 compases']
    p.default = p.val = '2'
if not hasattr(S.par, 'Memaudio'):
    p = pg.appendToggle('Memaudio', label='Incluir la pagina Audio del visual')[0]
    p.default = p.val = False
if not hasattr(S.par, 'Memlectura'):
    pg.appendStr('Memlectura', label='Visual al aire')
S.par.Memlectura.expr = "op('/project2/ui_memorias/memorias_lib').module.lectura() if absTime.frame >= 0 else ''"
S.par.Memlectura.readOnly = True
secciones(S, 'Memorias', [('Hmemir', 'MEMORIAS DEL VISUAL AL AIRE', ['Memir1', 'Memir2', 'Memir3', 'Memir4']),
                          ('Hmemguardar', 'GUARDAR', ['Memguardar1', 'Memguardar2', 'Memguardar3', 'Memguardar4']),
                          ('Hmemaj', 'AJUSTES', ['Memmorph', 'Memaudio']),
                          ('Hmemlee', 'LECTURA', ['Memlectura'])])
print('[ok] ui_memorias: %s · show > Memorias · Stream Deck: MEMORIA|n / MEMORIAGUARDAR|n' % lib.module.lectura())
