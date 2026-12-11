# ia_recorte — RECORTAR AL ARTISTA de la camara con IA (Robust Video Matting), sin pantalla verde.
#   Mismo esquema que ia_profundidad: la IA corre en un PROCESO APARTE (worker.py con el python.exe de TD);
#   si truena, TD sigue al aire y la reinicia a los 5 s.
#   /project2/ia_recorte: sel (la camara) -> chico (640x360) -> [memoria compartida <-> worker] -> ia (Script TOP)
#   -> mascara (GLSL: dureza, invertir, suavizado) -> out1 = MASCARA (blanco = persona)
#   y recortado (GLSL: camara x mascara, alfa premultiplicado, a la resolucion de la camara) -> out2.
#   Pagina Recorte del show: ACTIVO (apagado por default) · Camara · Dureza del borde · Suavizado · Invertir · Estado.
#   ~14 ms por imagen en una RTX 2060: va a 30 fps. Con ia_profundidad prendida tambien, comparten la GPU.
#   Recursos: _recursos_td/ia/modelos/rvm_mobilenetv3_fp32.onnx (GPL-3.0: no va dentro de una plantilla que se venda).
S = op('/project2/show')
R = op('/project2')

LIB = r'''# ia_lib — puente con el worker de recorte (lo escribe modulos/ia_recorte/instalar.py; no editar aqui)
import mmap, os, struct, subprocess, sys, tempfile, time
import numpy as np
ALTO, ANCHO = 360, 640
RATIO = 0.4                       # downsample_ratio de RVM para 640x360
CAB = 128
N_IN, N_OUT = ALTO * ANCHO * 3, ALTO * ANCHO * 4
MODELO = 'rvm_mobilenetv3_fp32.onnx'
ESCENA = '/project2/base17/escena_modular'
TAG = 'usa_ia_recorte'            # lo pone _lib/ia_escena.py en las escenas que usan el recorte
_M = {}                           # mmap, archivo, proceso (no van en storage: no se guardan con el .toe)


def _S():
    return op('/project2/show')


def modo():
    return str(_S().par.Iarecmodo.eval())


def escenas():
    E = op(ESCENA)
    return [c for c in E.children if TAG in c.tags] if E is not None else []


def al_aire():
    E = op(ESCENA)
    p = getattr(E.par, 'Modoescena', None) if E is not None else None
    c = E.op(str(p.eval())) if p is not None else None
    return c is not None and TAG in c.tags


def cargar():
    """El modelo en memoria: Siempre, o Automatico si alguna escena usa el recorte (asi no tarda al entrar)."""
    m = modo()
    return m == 'siempre' or (m == 'auto' and bool(escenas()))


def trabajar():
    """Mandar imagenes a la IA (gasta GPU): Siempre, o Automatico con una escena de recorte AL AIRE."""
    m = modo()
    return m == 'siempre' or (m == 'auto' and al_aire())


def listo():
    """1 si hay mascara fresca (las escenas la usan); 0 = la escena enseña la camara normal."""
    return 1.0 if trabajar() and corriendo() and time.time() - _M.get('t_leido', 0) < 1.0 else 0.0


def recursos():
    p = str(_S().par.Iarecrecursos.eval()).strip()
    if p and os.path.isdir(p):
        return p
    d = project.folder
    for _ in range(4):
        c = os.path.join(d, '_recursos_td', 'ia')
        if os.path.isdir(c):
            return c.replace(chr(92), '/')
        d = os.path.dirname(d)
    return ''


def pyia():
    """onnxruntime para el worker: el de D:/td_ia (disco local) o _recursos_td/ia/python.
    El local va primero: el de _recursos_td vive en Google Drive y su DLL dejo de cargar (2026-12-01)."""
    ia = recursos()
    for c in ('D:/td_ia/venv_onnx/Lib/site-packages', 'C:/td_ia/venv_onnx/Lib/site-packages', (ia + '/python') if ia else ''):
        if c and os.path.isdir(os.path.join(c, 'onnxruntime')):
            return c
    return ''


def corriendo():
    p = _M.get('proc')
    return p is not None and p.poll() is None


def arrancar():
    if corriendo():
        return
    ia = recursos()
    modelo = next((c for c in ('D:/td_ia/modelos/' + MODELO, 'C:/td_ia/modelos/' + MODELO, ia + '/modelos/' + MODELO) if os.path.exists(c)), '')     # local primero: en Drive quedaron cortados (2026-12-01)
    if not ia or not os.path.exists(modelo):
        _M['error'] = 'no encuentro _recursos_td/ia (modelo)'
        return
    if not sys.platform.startswith('win'):
        _M['error'] = 'por ahora solo Windows (DirectML)'
        return
    if not pyia():
        _M['error'] = 'no encuentro onnxruntime (D:/td_ia o _recursos_td/ia/python)'
        return
    for k in ('m', 'f'):                                  # la memoria de un worker que se cayo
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
    # un archivo por arranque: Windows no deja reescribir uno que sigue mapeado
    mem = os.path.join(tempfile.gettempdir(), 'td_ia_recorte_%d_%d.mem' % (os.getpid(), int(time.time() * 1000)))
    with open(mem, 'wb') as f:
        f.write(bytes(CAB + N_IN + N_OUT))
    f = open(mem, 'r+b')
    m = mmap.mmap(f.fileno(), 0)
    struct.pack_into('<4sII', m, 0, b'TDIA', ALTO, ANCHO)
    struct.pack_into('<d', m, 24, time.time())
    py = app.binFolder + '/python.exe'
    worker = project.folder + '/modulos/ia_recorte/worker.py'
    proc = subprocess.Popen([py, '-I', worker, mem, modelo, pyia(), str(RATIO)],
                            creationflags=0x08000000, stdout=subprocess.DEVNULL,
                            stderr=open(os.path.join(tempfile.gettempdir(), 'td_ia_recorte.log'), 'w'))
    _M.update({'m': m, 'f': f, 'proc': proc, 'seq': 0, 'leido': 0, 'error': '', 'mem': mem,
               'ultima': None, 't_cuadros': [], 'reset': 0, 'fuente': None})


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
    """Cada cuadro (Execute DAT reloj): latido, leer el recorte nuevo y mandar la siguiente imagen."""
    S = _S()
    if not cargar():
        if corriendo():
            parar()
        return
    if not corriendo():
        if time.time() - _M.get('reintento', 0) > 5:      # se cayo o no ha arrancado: reintenta cada 5 s
            _M['reintento'] = time.time()
            try:
                arrancar()
            except Exception as e:
                _M['error'] = str(e)[:80]
        return
    m = _M['m']
    struct.pack_into('<d', m, 24, time.time())
    fuente = str(S.par.Iarecfuente.eval())
    if fuente != _M['fuente']:                           # otra camara: que la IA olvide la anterior
        _M['fuente'] = fuente
        _M['reset'] += 1
        struct.pack_into('<I', m, 96, _M['reset'])     # 96: en 28 pisaba el latido (double 24-31)
    hecho = struct.unpack_from('<I', m, 16)[0]
    if hecho != _M['seq']:
        return                                           # el worker sigue con la anterior
    if hecho and hecho != _M['leido']:
        a = np.frombuffer(m, np.float32, ALTO * ANCHO, CAB + N_IN).reshape(ALTO, ANCHO)
        _M['ultima'] = np.ascontiguousarray(a[::-1, :, None])      # TD cuenta de abajo hacia arriba
        _M['leido'] = hecho
        _M['t_leido'] = time.time()
        _M['t_cuadros'] = (_M['t_cuadros'] + [time.time()])[-30:]
        f0 = _M.setdefault('enviado', {}).pop(hecho, None)     # cuadro de la imagen que dio esta mascara
        if f0 is not None:                                     # edad de la mascara al salir (Issue #6, halo)
            lat = absTime.frame - f0
            _M['lat'] = lat if 'lat' not in _M else _M['lat'] * 0.8 + lat * 0.2
        parent().op('ia').cook(force=True)
    if not trabajar():
        return                                           # en espera: modelo cargado, sin gastar GPU
    ahora = time.time()
    if ahora - _M.get('t_envio', 0) < 1.0 / max(1.0, S.par.Iarecvel.eval()):
        return                                           # limite de velocidad: deja GPU para TD (y la profundidad)
    img = parent().op('chico').numpyArray(delayed=True)  # diferida: sin frenar el cuadro
    if img is None:
        return
    _M['t_envio'] = ahora
    m[CAB:CAB + N_IN] = (np.clip(img[::-1, :, :3], 0, 1) * 255).astype(np.uint8).tobytes()
    _M['seq'] += 1
    env = _M.setdefault('enviado', {})
    env[_M['seq']] = absTime.frame - 1                   # numpyArray(delayed=True) = la imagen del cuadro anterior
    for k in [k for k in env if k < _M['seq'] - 20]:
        env.pop(k)
    struct.pack_into('<I', m, 12, _M['seq'])


def salida():
    return _M.get('ultima')


def retraso():
    """Cuadros que se retrasa la camara para que empate con la mascara (out3). 0 si no hay mascara fresca."""
    if not _S().par.Iarecsync.eval() or not listo():
        return 0
    # tope 7 (decision 2026-12-01): medido 11 cuadros a 14 recortes/s; con 11 no queda halo pero la camara va
    # ~370 ms tarde y la boca no empata con el audio. Con 7 queda poquito halo solo en movimientos rapidos.
    return int(round(min(max(_M.get('lat', 0.0), 0.0), 7)))


_VOLVIO = {}


def retraso_de(cache):
    # 0 al volver a cocinarse (fuera del aire el Cache TOP se queda con cuadros viejos y, al volver, salia otro video
    # un instante; 2026-12-01) y sube conforme se llena con cuadros nuevos
    f = absTime.frame
    d = _VOLVIO.get(cache.path)
    if d is None or f - d[1] > 2 or f < d[1]:
        d = [f, f]
    d[1] = f
    _VOLVIO[cache.path] = d
    return min(retraso(), f - d[0])


def estado():
    m = modo()
    if m == 'apagado':
        return 'APAGADO'
    if not cargar():
        return 'AUTOMATICO · ninguna escena usa el recorte'
    if _M.get('error'):
        return 'NO ARRANCA: ' + _M['error']
    if not corriendo():
        return 'ARRANCANDO...'
    if not trabajar():
        return 'EN ESPERA · trabaja cuando una escena de recorte esta al aire'
    txt = struct.unpack_from('<32s', _M['m'], 48)[0].split(bytes(1))[0].decode('utf-8', 'replace')
    t = _M.get('t_cuadros') or []
    por_s = (len(t) - 1) / max(t[-1] - t[0], 1e-3) if len(t) > 1 else 0.0
    ms = struct.unpack_from('<d', _M['m'], 40)[0]
    sync = (' · camara retrasada %d cuadros' % retraso()) if _S().par.Iarecsync.eval() else ''
    return ('%s · %.0f por segundo · %.0f ms%s' % (txt.upper() or 'CARGANDO', por_s, ms, sync)) if por_s else (txt.upper() or 'CARGANDO MODELO')
'''

CB = r'''# ia_callbacks — Script TOP de ia_recorte: copia la ultima mascara del worker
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

MASCARA = r'''// mascara — ia_recorte: dureza del borde, invertir y suavizado en el tiempo (entrada 1 = cuadro anterior)
uniform vec4 uAjuste;     // x = suavizado, y = dureza del borde (0 = suave, 1 = duro), z = invertir
out vec4 fragColor;
void main()
{
    float a = clamp(texture(sTD2DInputs[0], vUV.st).r, 0.0, 1.0);
    float h = 0.5 * (1.0 - clamp(uAjuste.y, 0.0, 0.97));
    a = smoothstep(0.5 - h, 0.5 + h, a);
    if (uAjuste.z > 0.5)
        a = 1.0 - a;
    float p = texture(sTD2DInputs[1], vUV.st).r;
    float v = mix(a, p, clamp(uAjuste.x, 0.0, 0.95));
    fragColor = TDOutputSwizzle(vec4(v, v, v, 1.0));
}
'''

RECORTADO = r'''// recortado — ia_recorte: la camara solo donde esta la persona (alfa premultiplicado), a la resolucion de la camara
out vec4 fragColor;
void main()
{
    vec4 c = texture(sTD2DInputs[0], vUV.st);
    float a = texture(sTD2DInputs[1], vUV.st).r;
    fragColor = TDOutputSwizzle(vec4(c.rgb * a, a));
}
'''

REL = r'''# reloj — ia_recorte: cada cuadro habla con el worker; al cerrar TD lo apaga
def onFrameStart(frame):
    op('ia_lib').module.cuadro()
    return


def onExit():
    op('ia_lib').module.parar()
    return
'''

C = R.op('ia_recorte') or R.create(baseCOMP, 'ia_recorte')
C.comment = 'RECORTE del artista con IA (modulos/ia_recorte). out1 = mascara · out2 = camara recortada'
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
sel.par.top.expr = "op('/project2/show').par.Iarecfuente.eval()"
chico = nodo(fitTOP, 'chico', 200, 0)
chico.inputConnectors[0].connect(sel)
chico.par.outputresolution = 'custom'
chico.par.resolutionw, chico.par.resolutionh = 640, 360
chico.par.fit = 'fill'
chico.tags.add('res_propia')
ia = nodo(scriptTOP, 'ia', 400, 0)
ia.par.callbacks = cb
ia.par.outputresolution = 'custom'
ia.par.resolutionw, ia.par.resolutionh = 640, 360
ia.par.format = 'r32float'
ia.tags.add('res_propia')
fb = nodo(feedbackTOP, 'fb', 400, -150)
fb.inputConnectors[0].connect(ia)
mk = nodo(glslTOP, 'mascara', 600, 0)
pm = nodo(textDAT, 'mascara_pixel', 600, 150)
pm.text = MASCARA
mk.par.pixeldat = pm
mk.inputConnectors[0].connect(ia)
mk.inputConnectors[1].connect(fb)
mk.par.format = 'r16float'
mk.tags.add('res_propia')
fb.par.top = mk.name
mk.par.vec0name = 'uAjuste'
mk.par.vec0valuex.expr = "op('/project2/show').par.Iarecsuave.eval()"
mk.par.vec0valuey.expr = "op('/project2/show').par.Iarecdureza.eval()"
mk.par.vec0valuez.expr = "float(op('/project2/show').par.Iarecinvertir.eval())"
o1 = nodo(outTOP, 'out1', 800, 0)
o1.inputConnectors[0].connect(mk)
rc = nodo(glslTOP, 'recortado', 800, -200)
pr = nodo(textDAT, 'recortado_pixel', 800, -50)
pr.text = RECORTADO
rc.par.pixeldat = pr
# CAMARA EN SINCRONIA (Issue #6): la mascara llega unos cuadros tarde y dejaba un halo detras del brazo; un Cache
# TOP retrasa la camara la edad medida de la mascara (ia_lib.retraso()). out3 = esa camara (las escenas de recorte la usan).
rt = nodo(cacheTOP, 'retraso', 200, -200)
rt.inputConnectors[0].connect(sel)
rt.par.cachesize = 8
rt.par.outputindex.expr = "-op('ia_lib').module.retraso_de(me)"
rt.par.active = True
o3 = nodo(outTOP, 'out3', 400, -350)
o3.inputConnectors[0].connect(rt)
rc.inputConnectors[0].connect(rt)
rc.inputConnectors[1].connect(mk)
rc.par.format = 'rgba8fixed'
o2 = nodo(outTOP, 'out2', 1000, -200)
o2.inputConnectors[0].connect(rc)
rel = nodo(executeDAT, 'reloj', 0, 150)
rel.text = REL
rel.par.framestart = True
rel.par.exit = True
rel.par.active = True

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Recorte'), None) or S.appendCustomPage('Recorte')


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


if hasattr(S.par, 'Iarecactivo'):          # v1.0 tenia ACTIVO (si / no); desde 1.1 es Modo
    S.par.Iarecactivo.destroy()
recien = not hasattr(S.par, 'Iarecmodo')
nuevo('Iarecmodo', lambda n: pg.appendMenu(n, label='Modo'), None)
S.par.Iarecmodo.menuNames = ['apagado', 'auto', 'siempre']
S.par.Iarecmodo.menuLabels = ['Apagado', 'Automatico (con una escena de recorte al aire)', 'Siempre']
S.par.Iarecmodo.default = 'auto'
if recien:
    S.par.Iarecmodo = 'auto'     # automatico no cambia lo que se ve: solo trabaja con su escena al aire
# camara: la UNICA de las escenas SINGLE CAM (SLOT_UNICA); la de antes (CAM_1) se cambia sola
E = '/project2/base17/escena_modular'
fuente = E + '/SLOT_UNICA' if op(E + '/SLOT_UNICA') is not None else E + '/CAM_1'
p = nuevo('Iarecfuente', lambda n: pg.appendTOP(n, label='Camara (TOP)'), fuente if op(fuente) is not None else '')
if str(p.eval()) in ('', E + '/CAM_1') and op(fuente) is not None:
    p.val = fuente
nuevo('Iarecdureza', lambda n: pg.appendFloat(n, label='Dureza del borde (0 = suave, 1 = duro)'), 0.3, normMin=0, normMax=0.97, clampMin=True, min=0, clampMax=True, max=0.97)
nuevo('Iarecsuave', lambda n: pg.appendFloat(n, label='Suavizado en el tiempo (0 = nada)'), 0.2, normMin=0, normMax=0.9, clampMin=True, min=0, clampMax=True, max=0.95)
nuevo('Iarecinvertir', lambda n: pg.appendToggle(n, label='Invertir (quitar al artista, dejar el fondo)'), False)
# medido 2026-12-01 en RTX 2060: solo recorte a 26/s = +10 ms a TD; con profundidad tambien, TD bajaba a 20 fps
nuevo('Iarecsync', lambda n: pg.appendToggle(n, label='Retrasar la camara para que empate con la mascara (sin halo)'), True)
nuevo('Iarecvel', lambda n: pg.appendInt(n, label='Recortes por segundo (menos = mas GPU para TD)'), 15, normMin=5, normMax=30, clampMin=True, min=2, clampMax=True, max=60)
nuevo('Iarecrecursos', lambda n: pg.appendFolder(n, label='Carpeta de recursos IA (vacio = buscar _recursos_td)'), '')
nuevo('Iarecestado', lambda n: pg.appendStr(n, label='Estado'), '')
S.par.Iarecestado.expr = "op('/project2/ia_recorte/ia_lib').module.estado() if absTime.frame >= 0 else ''"
S.par.Iarecestado.readOnly = True
secciones(S, 'Recorte', [('Hiarec', 'RECORTE DEL ARTISTA CON IA', ['Iarecmodo', 'Iarecfuente']),
                         ('Hiarecaj', 'AJUSTES', ['Iarecdureza', 'Iarecsuave', 'Iarecinvertir', 'Iarecsync', 'Iarecvel', 'Iarecrecursos']),
                         ('Hiareclee', 'LECTURA', ['Iarecestado'])])
# ESCENAS: SILUETA es de este modulo; NIEBLA (de ia_profundidad) usa el recorte para proteger al artista:
# si ya esta, se reconstruye para conectarle la mascara. Sin escena_modular (show sin camaras) no hay escenas.
if op('/project2/base17/escena_modular') is not None:
    for _e in ('modulos/ia_recorte/escena_silueta.py',) + (
            ('modulos/ia_profundidad/escena_niebla.py',)
            if op('/project2/base17/escena_modular/layout_sc_niebla') is not None else ()):
        _p = project.folder + '/' + _e
        exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
print('[ok] ia_recorte: %s · recursos en %s · show > Recorte > Modo' % (
    lib.module.estado(), lib.module.recursos() or 'NO ENCONTRADOS'))
