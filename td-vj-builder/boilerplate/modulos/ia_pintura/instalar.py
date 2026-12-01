# ia_pintura — LA CAMARA PINTADA con IA (fast neural style: mosaico, caramelo, lluvia, udnie, puntillismo).
#   Mismo esquema que ia_recorte: la IA corre en un PROCESO APARTE (worker.py con el python.exe de TD);
#   si truena, TD sigue al aire y la reinicia a los 5 s.
#   /project2/ia_pintura: sel (la camara) -> chico (640x360, estirada: empata 1 a 1 con la camara de la escena)
#   -> [memoria compartida <-> worker] -> ia (Script TOP) -> out1 = la camara PINTADA (640x360)
#   Pagina Pintura del show: Modo (apagado · automatico · siempre) · Camara · Estilo · Pinturas por segundo · Estado.
#   ~25 ms por imagen a 640x360 en una RTX 2060 (15 por segundo default: deja GPU para TD).
#   Modelos: <carpeta>/<estilo>-dyn.onnx (los hace modulos/ia_pintura/preparar_modelos.py, fuera de TD).
#   Trae la escena PINTURA (single cam).
S = op('/project2/show')
R = op('/project2')

LIB = r'''# ia_lib — puente con el worker de pintura (lo escribe modulos/ia_pintura/instalar.py; no editar aqui)
import mmap, os, struct, subprocess, sys, tempfile, time
import numpy as np
ALTO, ANCHO = 360, 640
CAB = 128
N = ALTO * ANCHO * 3
ESTILOS = ['mosaic', 'candy', 'rain-princess', 'udnie', 'pointilism']
NOMBRES = ['Mosaico', 'Caramelo', 'Lluvia (princesa)', 'Udnie (cubista)', 'Puntillismo']
ESCENA = '/project2/base17/escena_modular'
TAG = 'usa_ia_pintura'            # lo pone _lib/ia_escena.py en las escenas que usan la pintura
_M = {}                           # mmap, archivo, proceso (no van en storage: no se guardan con el .toe)


def _S():
    return op('/project2/show')


def modo():
    return str(_S().par.Iapinmodo.eval())


def escenas():
    E = op(ESCENA)
    return [c for c in E.children if TAG in c.tags] if E is not None else []


def al_aire():
    E = op(ESCENA)
    p = getattr(E.par, 'Modoescena', None) if E is not None else None
    c = E.op(str(p.eval())) if p is not None else None
    return c is not None and TAG in c.tags


def cargar():
    m = modo()
    return m == 'siempre' or (m == 'auto' and bool(escenas()))


def trabajar():
    m = modo()
    return m == 'siempre' or (m == 'auto' and al_aire())


def listo():
    """1 si hay pintura fresca (la escena la usa); 0 = la escena enseña la camara normal."""
    return 1.0 if trabajar() and corriendo() and time.time() - _M.get('t_leido', 0) < 1.0 else 0.0


def _ia():
    d = project.folder
    for _ in range(4):
        c = os.path.join(d, '_recursos_td', 'ia')
        if os.path.isdir(c):
            return c.replace(chr(92), '/')
        d = os.path.dirname(d)
    return ''


def pyia():
    """onnxruntime para el worker: el de D:/td_ia (disco local) o _recursos_td/ia/python (el de ia_recorte).
    El local va primero: el de _recursos_td vive en Google Drive y su DLL fallaba al cargar (2026-12-01)."""
    for c in ('D:/td_ia/venv_onnx/Lib/site-packages', 'C:/td_ia/venv_onnx/Lib/site-packages', (_ia() + '/python') if _ia() else ''):
        if c and os.path.isdir(os.path.join(c, 'onnxruntime')):
            return c
    return ''


def modelos():
    """Carpeta con los <estilo>-dyn.onnx: la del show, o _recursos_td/ia/modelos/estilo, o D:/td_ia/modelos/estilo."""
    cand = [str(_S().par.Iapinrecursos.eval()).strip()]
    if _ia():
        cand.append(_ia() + '/modelos/estilo')
    cand += ['D:/td_ia/modelos/estilo', 'C:/td_ia/modelos/estilo']     # control/preparar_ia.py
    for c in cand:
        if c and os.path.exists(os.path.join(c, ESTILOS[0] + '-dyn.onnx')):
            return c.replace(chr(92), '/')
    return ''


def corriendo():
    p = _M.get('proc')
    return p is not None and p.poll() is None


def estilo():
    try:
        return max(0, ESTILOS.index(str(_S().par.Iapinestilo.eval())))
    except ValueError:
        return 0


def arrancar():
    if corriendo():
        return
    py_ia, mod = pyia(), modelos()
    if not py_ia:
        _M['error'] = 'no encuentro onnxruntime (_recursos_td/ia/python)'
        return
    if not mod:
        _M['error'] = 'faltan los modelos (preparar_modelos.py)'
        return
    if not sys.platform.startswith('win'):
        _M['error'] = 'por ahora solo Windows (DirectML)'
        return
    for k in ('m', 'f'):
        try:
            _M[k].close()
        except Exception:
            pass
    viejo = _M.get('mem')
    if viejo:
        try:
            os.remove(viejo)
        except OSError:
            pass
    mem = os.path.join(tempfile.gettempdir(), 'td_ia_pintura_%d_%d.mem' % (os.getpid(), int(time.time() * 1000)))
    with open(mem, 'wb') as f:
        f.write(bytes(CAB + 2 * N))
    f = open(mem, 'r+b')
    m = mmap.mmap(f.fileno(), 0)
    struct.pack_into('<4sII', m, 0, b'TDIA', ALTO, ANCHO)
    struct.pack_into('<d', m, 24, time.time())
    struct.pack_into('<I', m, 96, estilo())
    py = app.binFolder + '/python.exe'
    worker = project.folder + '/modulos/ia_pintura/worker.py'
    proc = subprocess.Popen([py, '-I', worker, mem, mod, py_ia, ','.join(ESTILOS)],
                            creationflags=0x08000000, stdout=subprocess.DEVNULL,
                            stderr=open(os.path.join(tempfile.gettempdir(), 'td_ia_pintura.log'), 'w'))
    _M.update({'m': m, 'f': f, 'proc': proc, 'seq': 0, 'leido': 0, 'error': '', 'mem': mem,
               'ultima': None, 't_cuadros': []})


def parar():
    m = _M.get('m')
    if m is not None:
        try:
            struct.pack_into('<I', m, 20, 1)
        except Exception:
            pass
    p = _M.get('proc')
    if p is not None:
        try:
            p.wait(timeout=2)
        except Exception:
            p.kill()
    _M['proc'] = None


def cuadro():
    """Cada cuadro (Execute DAT reloj): latido, leer la pintura nueva y mandar la siguiente imagen."""
    S = _S()
    if not cargar():
        if corriendo():
            parar()
        return
    if not corriendo():
        if time.time() - _M.get('reintento', 0) > 5:
            _M['reintento'] = time.time()
            try:
                arrancar()
            except Exception as e:
                _M['error'] = str(e)[:80]
        return
    m = _M['m']
    struct.pack_into('<d', m, 24, time.time())
    struct.pack_into('<I', m, 96, estilo())
    hecho = struct.unpack_from('<I', m, 16)[0]
    if hecho != _M['seq']:
        return                                           # el worker sigue con la anterior
    if hecho and hecho != _M['leido']:
        a = np.frombuffer(m, np.uint8, N, CAB + N).reshape(ALTO, ANCHO, 3)[::-1]   # TD cuenta de abajo hacia arriba
        rgba = np.empty((ALTO, ANCHO, 4), np.uint8)
        rgba[..., :3] = a
        rgba[..., 3] = 255
        _M['ultima'] = rgba
        _M['leido'] = hecho
        _M['t_leido'] = time.time()
        _M['t_cuadros'] = (_M['t_cuadros'] + [time.time()])[-30:]
        parent().op('ia').cook(force=True)
    if not trabajar():
        return                                           # en espera: modelo cargado, sin gastar GPU
    ahora = time.time()
    if ahora - _M.get('t_envio', 0) < 1.0 / max(1.0, S.par.Iapinvel.eval()):
        return
    img = parent().op('chico').numpyArray(delayed=True)  # diferida: sin frenar el cuadro
    if img is None:
        return
    _M['t_envio'] = ahora
    m[CAB:CAB + N] = (np.clip(img[::-1, :, :3], 0, 1) * 255).astype(np.uint8).tobytes()
    _M['seq'] += 1
    struct.pack_into('<I', m, 12, _M['seq'])


def salida():
    return _M.get('ultima')


def estado():
    m = modo()
    if m == 'apagado':
        return 'APAGADO'
    if not cargar():
        return 'AUTOMATICO · ninguna escena usa la pintura'
    if _M.get('error'):
        return 'NO ARRANCA: ' + _M['error']
    if not corriendo():
        return 'ARRANCANDO...'
    if not trabajar():
        return 'EN ESPERA · trabaja cuando la escena PINTURA esta al aire'
    txt = struct.unpack_from('<32s', _M['m'], 48)[0].split(bytes(1))[0].decode('utf-8', 'replace')
    t = _M.get('t_cuadros') or []
    por_s = (len(t) - 1) / max(t[-1] - t[0], 1e-3) if len(t) > 1 else 0.0
    ms = struct.unpack_from('<d', _M['m'], 40)[0]
    return ('%s · %.0f por segundo · %.0f ms' % (txt.upper() or 'CARGANDO', por_s, ms)) if por_s else (txt.upper() or 'CARGANDO MODELO')
'''

CB = r'''# ia_callbacks — Script TOP de ia_pintura: copia la ultima imagen pintada del worker
def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return


def onCook(scriptOp):
    d = op('ia_lib').module.salida()
    if d is not None:
        scriptOp.copyNumpyArray(d)
    return
'''

REL = r'''# reloj — ia_pintura: cada cuadro habla con el worker; al cerrar TD lo apaga
def onFrameStart(frame):
    op('ia_lib').module.cuadro()
    return


def onExit():
    op('ia_lib').module.parar()
    return
'''

C = R.op('ia_pintura') or R.create(baseCOMP, 'ia_pintura')
C.comment = 'ESTILO PINTURA con IA (modulos/ia_pintura). out1 = la camara pintada'
exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
lugar_modulo(C)


def nodo(tipo, nombre, x, y):
    o = C.op(nombre) or C.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


lib = nodo(textDAT, 'ia_lib', 0, 300)
try:
    lib.module.parar()               # reinstalar: apaga el worker de antes
except Exception:
    pass
lib.text = LIB
cb = nodo(textDAT, 'ia_callbacks', 200, 300)
cb.text = CB
sel = nodo(selectTOP, 'sel', 0, 0)
sel.par.top.expr = "op('/project2/show').par.Iapinfuente.eval()"
chico = nodo(fitTOP, 'chico', 200, 0)
chico.inputConnectors[0].connect(sel)
chico.par.outputresolution = 'custom'
chico.par.resolutionw, chico.par.resolutionh = 640, 360
chico.par.fit = 'stretch'                # estirada: la escena la lee con las mismas coordenadas que la camara
chico.tags.add('res_propia')
ia = nodo(scriptTOP, 'ia', 400, 0)
ia.par.callbacks = cb
ia.par.outputresolution = 'custom'
ia.par.resolutionw, ia.par.resolutionh = 640, 360
ia.par.format = 'rgba8fixed'
ia.tags.add('res_propia')
o1 = nodo(outTOP, 'out1', 600, 0)
o1.inputConnectors[0].connect(ia)
rel = nodo(executeDAT, 'reloj', 0, 150)
rel.text = REL
rel.par.framestart = True
rel.par.exit = True
rel.par.active = True

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Pintura'), None) or S.appendCustomPage('Pintura')


def nuevo(n, crear, valor=None, **rango):
    if not hasattr(S.par, n):
        p = crear(n)[0]
        if valor is not None:
            p.default = valor
            p.val = valor
    p = getattr(S.par, n)
    for k, v in rango.items():
        setattr(p, k, v)
    return p


recien = not hasattr(S.par, 'Iapinmodo')
nuevo('Iapinmodo', lambda n: pg.appendMenu(n, label='Modo'), None)
S.par.Iapinmodo.menuNames = ['apagado', 'auto', 'siempre']
S.par.Iapinmodo.menuLabels = ['Apagado', 'Automatico (con la escena PINTURA al aire)', 'Siempre']
S.par.Iapinmodo.default = 'auto'
if recien:
    S.par.Iapinmodo = 'auto'     # automatico no cambia lo que se ve: solo trabaja con su escena al aire
E = '/project2/base17/escena_modular'
fuente = E + '/SLOT_UNICA' if op(E + '/SLOT_UNICA') is not None else E + '/CAM_1'
nuevo('Iapinfuente', lambda n: pg.appendTOP(n, label='Camara (TOP)'), fuente if op(fuente) is not None else '')
nuevo('Iapinestilo', lambda n: pg.appendMenu(n, label='Estilo'), None)
S.par.Iapinestilo.menuNames = lib.module.ESTILOS
S.par.Iapinestilo.menuLabels = lib.module.NOMBRES
nuevo('Iapinvel', lambda n: pg.appendInt(n, label='Pinturas por segundo (menos = mas GPU para TD)'), 15, normMin=5, normMax=30, clampMin=True, min=2, clampMax=True, max=40)
nuevo('Iapinrecursos', lambda n: pg.appendFolder(n, label='Carpeta de modelos (vacio = buscarla)'), '')
nuevo('Iapinestado', lambda n: pg.appendStr(n, label='Estado'), '')
S.par.Iapinestado.expr = "op('/project2/ia_pintura/ia_lib').module.estado() if absTime.frame >= 0 else ''"
S.par.Iapinestado.readOnly = True
secciones(S, 'Pintura', [('Hiapin', 'LA CAMARA PINTADA CON IA', ['Iapinmodo', 'Iapinfuente', 'Iapinestilo']),
                         ('Hiapinaj', 'AJUSTES', ['Iapinvel', 'Iapinrecursos']),
                         ('Hiapinlee', 'LECTURA', ['Iapinestado'])])
if op('/project2/base17/escena_modular') is not None:
    _p = project.folder + '/modulos/ia_pintura/escena_pintura.py'
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
print('[ok] ia_pintura: %s · modelos en %s · show > Pintura > Modo' % (
    lib.module.estado(), lib.module.modelos() or 'NO ENCONTRADOS (correr preparar_modelos.py)'))
