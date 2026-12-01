# ia_profundidad — mapa de PROFUNDIDAD de una camara con IA (Depth Anything V2 Small), sin camara de profundidad.
#   La IA corre en un PROCESO APARTE (worker.py, con el python.exe de TD): si truena, TD sigue al aire.
#   (2026-12-01: correrla dentro de TD con DirectML tumbo a TD en UI_LAB.)
#   /project2/ia_profundidad: sel (la camara) -> chico (350x196) -> [memoria compartida <-> worker] -> ia (Script TOP)
#   -> suave (GLSL: contraste, invertir y suavizado en el tiempo) -> out1.  Blanco = cerca, negro = lejos.
#   Pagina Profundidad del show: ACTIVO (apagado por default) · Fuente · Suavizado · Contraste · Invertir · Estado.
#   Usarla en un shader / escena: op('/project2/ia_profundidad/out1'). ~10 por segundo en una RTX 2060 (70 ms);
#   el suavizado la hace fluida a 30 / 60 fps.
#   Recursos (modelo + onnxruntime, ~75 MB): carpeta compartida _recursos_td/ia (se busca hacia arriba del show).
import os

S = op('/project2/show')
R = op('/project2')
AQUI = project.folder + '/modulos/ia_profundidad'

LIB = r'''# ia_lib — puente con el worker de profundidad (lo escribe modulos/ia_profundidad/instalar.py; no editar aqui)
import mmap, os, struct, subprocess, sys, tempfile, time
import numpy as np
ALTO, ANCHO = 196, 350            # multiplos de 14 (Depth Anything), 16:9
CAB = 128
N_IN, N_OUT = ALTO * ANCHO * 3, ALTO * ANCHO * 4
_M = {}                           # mmap, archivo, proceso (no van en storage: no se guardan con el .toe)
ESCENA = '/project2/base17/escena_modular'
TAG = 'usa_ia_profundidad'        # lo pone _lib/ia_escena.py en las escenas que usan la profundidad


def _S():
    return op('/project2/show')


def modo():
    return str(_S().par.Iapromodo.eval())


def escenas():
    E = op(ESCENA)
    return [c for c in E.children if TAG in c.tags] if E is not None else []


def al_aire():
    E = op(ESCENA)
    p = getattr(E.par, 'Modoescena', None) if E is not None else None
    c = E.op(str(p.eval())) if p is not None else None
    return c is not None and TAG in c.tags


def cargar():
    """El modelo en memoria: Siempre, o Automatico si alguna escena usa la profundidad (asi no tarda al entrar)."""
    m = modo()
    return m == 'siempre' or (m == 'auto' and bool(escenas()))


def trabajar():
    """Mandar imagenes a la IA (gasta GPU): Siempre, o Automatico con una escena de profundidad AL AIRE."""
    m = modo()
    return m == 'siempre' or (m == 'auto' and al_aire())


def listo():
    """1 si hay profundidad fresca (las escenas la usan); 0 = la escena enseña la camara normal."""
    return 1.0 if trabajar() and corriendo() and time.time() - _M.get('t_leido', 0) < 1.5 else 0.0


def recursos():
    p = str(_S().par.Iaprorecursos.eval()).strip()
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
    modelo = next((c for c in ('D:/td_ia/modelos/depth_anything_v2_small_fp16.onnx', 'C:/td_ia/modelos/depth_anything_v2_small_fp16.onnx', ia + '/modelos/depth_anything_v2_small_fp16.onnx') if os.path.exists(c)), '')     # local primero: en Drive quedaron cortados (2026-12-01)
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
    mem = os.path.join(tempfile.gettempdir(), 'td_ia_profundidad_%d_%d.mem' % (os.getpid(), int(time.time() * 1000)))
    with open(mem, 'wb') as f:
        f.write(bytes(CAB + N_IN + N_OUT))
    f = open(mem, 'r+b')
    m = mmap.mmap(f.fileno(), 0)
    struct.pack_into('<4sII', m, 0, b'TDIA', ALTO, ANCHO)
    struct.pack_into('<d', m, 24, time.time())
    py = app.binFolder + '/python.exe'
    worker = project.folder + '/modulos/ia_profundidad/worker.py'
    proc = subprocess.Popen([py, '-I', worker, mem, modelo, pyia()],
                            creationflags=0x08000000, stdout=subprocess.DEVNULL,
                            stderr=open(os.path.join(tempfile.gettempdir(), 'td_ia_profundidad.log'), 'w'))
    _M.update({'m': m, 'f': f, 'proc': proc, 'seq': 0, 'leido': 0, 'error': '', 'mem': mem,
               'ultima': None, 't_cuadros': [], 'arranque': time.time()})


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
    """Cada cuadro (Execute DAT reloj): latido, leer la profundidad nueva y mandar la siguiente imagen."""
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
    hecho = struct.unpack_from('<I', m, 16)[0]
    if hecho != _M['seq']:
        return                                           # el worker sigue con la anterior
    if hecho and hecho != _M['leido']:
        d = np.frombuffer(m, np.float32, ALTO * ANCHO, CAB + N_IN).reshape(ALTO, ANCHO)
        _M['ultima'] = np.ascontiguousarray(d[::-1, :, None])      # TD cuenta de abajo hacia arriba
        _M['leido'] = hecho
        _M['t_leido'] = time.time()
        _M['t_cuadros'] = (_M['t_cuadros'] + [time.time()])[-20:]
        parent().op('ia').cook(force=True)
    if not trabajar():
        return                                           # en espera: modelo cargado, sin gastar GPU
    a = parent().op('chico').numpyArray(delayed=True)    # RGBA float, de abajo hacia arriba; diferida = sin frenar el cuadro (0.25 ms vs 1-10)
    if a is None:
        return
    img = (np.clip(a[::-1, :, :3], 0, 1) * 255).astype(np.uint8)
    m[CAB:CAB + N_IN] = img.tobytes()
    _M['seq'] += 1
    struct.pack_into('<I', m, 12, _M['seq'])


def salida():
    return _M.get('ultima')


def estado():
    m = modo()
    if m == 'apagado':
        return 'APAGADO'
    if not cargar():
        return 'AUTOMATICO · ninguna escena usa la profundidad'
    if _M.get('error'):
        return 'NO ARRANCA: ' + _M['error']
    if not corriendo():
        return 'ARRANCANDO...'
    if not trabajar():
        return 'EN ESPERA · trabaja cuando una escena de profundidad esta al aire'
    txt = struct.unpack_from('<32s', _M['m'], 48)[0].split(bytes(1))[0].decode('utf-8', 'replace')
    t = _M.get('t_cuadros') or []
    por_s = (len(t) - 1) / max(t[-1] - t[0], 1e-3) if len(t) > 1 else 0.0
    ms = struct.unpack_from('<d', _M['m'], 40)[0]
    return '%s · %.0f por segundo · %.0f ms' % (txt.upper() or 'CARGANDO', por_s, ms) if por_s else (txt.upper() or 'CARGANDO MODELO')
'''

CB = r'''# ia_callbacks — Script TOP de ia_profundidad: copia la ultima profundidad del worker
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

GLSL = r'''// suave — ia_profundidad: contraste, invertir y suavizado en el tiempo (entrada 1 = cuadro anterior)
uniform vec4 uAjuste;     // x = suavizado (0 = nada, 0.95 = mucho), y = contraste (gama), z = invertir
out vec4 fragColor;
void main()
{
    float n = clamp(texture(sTD2DInputs[0], vUV.st).r, 0.0, 1.0);
    n = pow(n, max(uAjuste.y, 0.05));
    if (uAjuste.z > 0.5)
        n = 1.0 - n;
    float p = texture(sTD2DInputs[1], vUV.st).r;
    float v = mix(n, p, clamp(uAjuste.x, 0.0, 0.98));
    fragColor = TDOutputSwizzle(vec4(v, v, v, 1.0));
}
'''

REL = r'''# reloj — ia_profundidad: cada cuadro habla con el worker; al cerrar TD lo apaga
def onFrameStart(frame):
    op('ia_lib').module.cuadro()
    return


def onExit():
    op('ia_lib').module.parar()
    return
'''

# ── contenedor ─────────────────────────────────────────────────────────────────────────────
C = R.op('ia_profundidad') or R.create(baseCOMP, 'ia_profundidad')
C.comment = 'PROFUNDIDAD con IA (modulos/ia_profundidad). Salida: out1 (blanco = cerca)'
exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
lugar_modulo(C)


def nodo(tipo, nombre, x, y):
    o = C.op(nombre) or C.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


lib = nodo(textDAT, 'ia_lib', 0, 300)
try:
    lib.module.parar()               # reinstalar: apaga el worker de antes (si no, queda huerfano hasta 10 s)
except Exception:
    pass
lib.text = LIB
cb = nodo(textDAT, 'ia_callbacks', 200, 300)
cb.text = CB
sel = nodo(selectTOP, 'sel', 0, 0)
sel.par.top.expr = "op('/project2/show').par.Iaprofuente.eval()"
chico = nodo(fitTOP, 'chico', 200, 0)
chico.inputConnectors[0].connect(sel)
chico.par.outputresolution = 'custom'
chico.par.resolutionw, chico.par.resolutionh = 350, 196
chico.par.fit = 'fill'
chico.tags.add('res_propia')
ia = nodo(scriptTOP, 'ia', 400, 0)
ia.par.callbacks = cb
ia.par.outputresolution = 'custom'
ia.par.resolutionw, ia.par.resolutionh = 350, 196
ia.par.format = 'r32float'
ia.tags.add('res_propia')
fb = nodo(feedbackTOP, 'fb', 400, -150)
fb.inputConnectors[0].connect(ia)
gl = nodo(glslTOP, 'suave', 600, 0)
pix = nodo(textDAT, 'suave_pixel', 600, 150)
pix.text = GLSL
gl.par.pixeldat = pix
gl.inputConnectors[0].connect(ia)
gl.inputConnectors[1].connect(fb)
gl.par.format = 'r16float'
gl.tags.add('res_propia')
fb.par.top = gl.name
gl.par.vec0name = 'uAjuste'
gl.par.vec0valuex.expr = "op('/project2/show').par.Iaprosuave.eval()"
gl.par.vec0valuey.expr = "op('/project2/show').par.Iaprocontraste.eval()"
gl.par.vec0valuez.expr = "float(op('/project2/show').par.Iaproinvertir.eval())"
# liso: el modelo trabaja en parches de 14 px y en lo lejano se notaban bloques (NIEBLA, 2026-12-01)
li = nodo(blurTOP, 'liso', 700, 0)
li.inputConnectors[0].connect(gl)
li.par.size = 6
li.par.extend = 'mirror'
li.tags.add('res_propia')
o1 = nodo(outTOP, 'out1', 850, 0)
o1.inputConnectors[0].connect(li)
rel = nodo(executeDAT, 'reloj', 0, 150)
rel.text = REL
rel.par.framestart = True
rel.par.exit = True
rel.par.active = True

# ── pagina Profundidad del show ─────────────────────────────────────────────────────────────
exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Profundidad'), None) or S.appendCustomPage('Profundidad')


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


if hasattr(S.par, 'Iaproactivo'):          # v1.0 tenia ACTIVO (si / no); desde 1.1 es Modo
    S.par.Iaproactivo.destroy()
recien = not hasattr(S.par, 'Iapromodo')
nuevo('Iapromodo', lambda n: pg.appendMenu(n, label='Modo'), None)
S.par.Iapromodo.menuNames = ['apagado', 'auto', 'siempre']
S.par.Iapromodo.menuLabels = ['Apagado', 'Automatico (con una escena de profundidad al aire)', 'Siempre']
S.par.Iapromodo.default = 'auto'
if recien:
    S.par.Iapromodo = 'auto'     # automatico no cambia lo que se ve: solo trabaja con su escena al aire
# camara: la UNICA de las escenas SINGLE CAM (SLOT_UNICA); la de antes (CAM_1) se cambia sola
E = '/project2/base17/escena_modular'
fuente = E + '/SLOT_UNICA' if op(E + '/SLOT_UNICA') is not None else E + '/CAM_1'
p = nuevo('Iaprofuente', lambda n: pg.appendTOP(n, label='Camara (TOP)'), fuente if op(fuente) is not None else '')
if str(p.eval()) in ('', E + '/CAM_1') and op(fuente) is not None:
    p.val = fuente
nuevo('Iaprosuave', lambda n: pg.appendFloat(n, label='Suavizado en el tiempo (0 = nada)'), 0.3, normMin=0, normMax=0.95, clampMin=True, min=0, clampMax=True, max=0.98)
nuevo('Iaprocontraste', lambda n: pg.appendFloat(n, label='Contraste (1 = normal, mas = solo lo cercano)'), 1.0, normMin=0.3, normMax=3, clampMin=True, min=0.05)
nuevo('Iaproinvertir', lambda n: pg.appendToggle(n, label='Invertir (blanco = lejos)'), False)
nuevo('Iaprorecursos', lambda n: pg.appendFolder(n, label='Carpeta de recursos IA (vacio = buscar _recursos_td)'), '')
nuevo('Iaproestado', lambda n: pg.appendStr(n, label='Estado'), '')
S.par.Iaproestado.expr = "op('/project2/ia_profundidad/ia_lib').module.estado() if absTime.frame >= 0 else ''"
S.par.Iaproestado.readOnly = True
secciones(S, 'Profundidad', [('Hiapro', 'PROFUNDIDAD CON IA', ['Iapromodo', 'Iaprofuente']),
                             ('Hiaproaj', 'AJUSTES', ['Iaprosuave', 'Iaprocontraste', 'Iaproinvertir', 'Iaprorecursos']),
                             ('Hiaprolee', 'LECTURA', ['Iaproestado'])])
# ESCENA: NIEBLA es de este modulo (usa ia_recorte si esta, para proteger al artista). Sin escena_modular, nada.
if op('/project2/base17/escena_modular') is not None:
    _p = project.folder + '/modulos/ia_profundidad/escena_niebla.py'
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
print('[ok] ia_profundidad: %s · recursos en %s · show > Profundidad > Modo' % (
    lib.module.estado(), lib.module.recursos() or 'NO ENCONTRADOS'))
