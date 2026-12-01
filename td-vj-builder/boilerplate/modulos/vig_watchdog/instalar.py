# vig_watchdog — si TouchDesigner truena o se congela, se vuelve a abrir solo (con el vigilante control/watchdog.py).
#   /project2/vig_watchdog: latido (Execute DAT) escribe cada segundo %TEMP%/td_latido.json con: armado, pid, .toe,
#   carpeta, bin de TD, fps y lo que esta AL AIRE (visual, FX, escena, master). Al salir normal escribe salida=normal.
#   Al abrir, si el vigilante lo reabrio hace menos de 5 min (td_retomar.json), regresa a lo que estaba al aire
#   5 s despues de abrir (despues de VALORES AL ABRIR, que va a los 3 s).
#   Pagina Watchdog del show: ARMADO (apagado por default) · Regresar a lo que estaba al aire · Abrir el vigilante · Estado.
#   Idempotente: reinstalar conserva los valores.
S = op('/project2/show')
R = op('/project2')

LIB = r'''# watchdog_lib — latido para el vigilante externo (lo escribe modulos/vig_watchdog/instalar.py; no editar aqui)
import json, os, subprocess, sys, tempfile, time
TMP = tempfile.gettempdir()
LATIDO = os.path.join(TMP, 'td_latido.json')
VIVO = os.path.join(TMP, 'td_vigilante.json')
RETOMAR = os.path.join(TMP, 'td_retomar.json')


def _S():
    return op('/project2/show')


def aire():
    """Lo que esta al aire, para regresar ahi si TD se reabre."""
    d = {}
    for k, ruta, par in (('visual', '/project2/switch2', 'index'), ('fx', '/project2/switch23', 'index'),
                         ('escena', '/project2/base17/escena_modular', 'Modoescena'), ('master', '/project2/show', 'Master')):
        o = op(ruta)
        p = getattr(o.par, par, None) if o is not None else None
        if p is not None:
            d[k] = [ruta, par, p.eval()]
    return d


def escribir(salida=None):
    S = _S()
    d = {'t': time.time(), 'pid': os.getpid(), 'armado': bool(S.par.Watcharmado.eval()),
         'toe': project.name, 'carpeta': project.folder, 'bin': app.binFolder,
         'fps': round(1.0 / max(absTime.stepSeconds, 0.001), 1), 'aire': aire()}
    if getattr(S.par, 'Avisos', None) is not None and S.par.Avisos.eval():
        d['ntfy'] = str(S.par.Avisostema.eval()).strip()            # el vigilante avisa al cel si TD ya no puede
    if salida:
        d['salida'] = salida
    tmp = LATIDO + '.tmp'
    try:
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(d, f)
        os.replace(tmp, LATIDO)
    except OSError:
        pass


def latido():
    u = parent()
    if absTime.seconds - u.fetch('t_latido', -9, search=False) < 1.0:
        return
    u.store('t_latido', absTime.seconds)
    escribir()


def vigilante():
    """'corriendo' si control/watchdog.py esta vivo (escribe td_vigilante.json cada 2 s)."""
    try:
        with open(VIVO, encoding='utf-8') as f:
            v = json.load(f)
        return time.time() - v.get('t', 0) < 10
    except (OSError, ValueError):
        return False


def estado():
    S = _S()
    corre = vigilante()
    if not S.par.Watcharmado.eval():
        return 'DESARMADO · si TD se cae no se reabre' + (' (el vigilante esta abierto)' if corre else '')
    if not corre:
        return 'ARMADO PERO SIN VIGILANTE: pica "Abrir el vigilante"'
    return 'VIGILANDO · si TD truena o se congela 30 s, se reabre solo'


def abrir_vigilante():
    ruta = project.folder + '/control/watchdog.py'
    if sys.platform.startswith('win'):
        subprocess.Popen(['cmd', '/c', 'start', 'VIGILANTE', project.folder.replace('/', '\\') + '\\control\\watchdog.bat'])
    else:
        subprocess.Popen(['osascript', '-e', 'tell application "Terminal" to do script "python3 \\"%s\\""' % ruta])


def al_salir():
    escribir('normal')


def retomar():
    """Si el vigilante reabrio este .toe hace poco, regresa a lo que estaba al aire."""
    try:
        with open(RETOMAR, encoding='utf-8') as f:
            r = json.load(f)
        os.remove(RETOMAR)
    except (OSError, ValueError):
        return
    if time.time() - r.get('t', 0) > 300 or not _S().par.Watchretomar.eval():
        return
    hecho = []
    for k, (ruta, par, v) in r.get('aire', {}).items():
        o = op(ruta)
        p = getattr(o.par, par, None) if o is not None else None
        if p is not None and p.mode == ParMode.CONSTANT:
            try:
                p.val = v
                hecho.append(k)
            except Exception:
                pass
    debug('vig_watchdog: TD reabierto por el vigilante; regrese al aire: ' + ', '.join(hecho))
    m = op('/project2/ctl_celular/monitor_lib')
    try:
        if m is not None:
            m.module.enviar('TD REABIERTO', 'El vigilante reabrio TD y regreso a lo que estaba al aire', 4, ['white_check_mark'])
    except Exception:
        pass
'''

EXE = r'''# latido — vig_watchdog (lo escribe modulos/vig_watchdog/instalar.py)
def onStart():
    run("op(%r).module.retomar()" % (me.parent().path + '/watchdog_lib'), delayFrames=int(5 * project.cookRate))
    return


def onFrameStart(frame):
    me.parent().op('watchdog_lib').module.latido()
    return


def onExit():
    me.parent().op('watchdog_lib').module.al_salir()
    return
'''

PEX = r'''# watchdog_pulsos — boton "Abrir el vigilante" (vig_watchdog)
def onPulse(par):
    if par.name == 'Watchabrir':
        op(%r).module.abrir_vigilante()
    return
'''

C = R.op('vig_watchdog') or R.create(baseCOMP, 'vig_watchdog')
exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
lugar_modulo(C)
lib = C.op('watchdog_lib') or C.create(textDAT, 'watchdog_lib')
lib.text = LIB
ex = C.op('latido') or C.create(executeDAT, 'latido')
ex.text = EXE
for n in ('start', 'framestart', 'exit'):
    setattr(ex.par, n, True)
ex.par.active = True
px = C.op('watchdog_pulsos') or C.create(parameterexecuteDAT, 'watchdog_pulsos')
px.text = PEX % lib.path
px.par.op = S.path
px.par.pars = 'Watchabrir'
px.par.onpulse = True
px.par.valuechange = False
ex.nodeX, px.nodeX = 200, 400

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
pg = next((g for g in S.customPages if g.name == 'Watchdog'), None) or S.appendCustomPage('Watchdog')
if not hasattr(S.par, 'Watcharmado'):
    p = pg.appendToggle('Watcharmado', label='ARMADO: reabrir TD si se cae o se congela')[0]
    p.default = p.val = False
if not hasattr(S.par, 'Watchretomar'):
    p = pg.appendToggle('Watchretomar', label='Al reabrir, regresar a lo que estaba al aire')[0]
    p.default = p.val = True
if not hasattr(S.par, 'Watchabrir'):
    pg.appendPulse('Watchabrir', label='Abrir el vigilante (ventana aparte)')
if not hasattr(S.par, 'Watchestado'):
    pg.appendStr('Watchestado', label='Estado')
S.par.Watchestado.expr = "op('%s').module.estado() if absTime.frame >= 0 else ''" % lib.path
S.par.Watchestado.readOnly = True
secciones(S, 'Watchdog', [('Hwatchshow', 'SI TD SE CAE', ['Watcharmado', 'Watchretomar']),
                          ('Hwatchvig', 'VIGILANTE (FUERA DE TD)', ['Watchabrir']),
                          ('Hwatchlee', 'LECTURA', ['Watchestado'])])
lib.module.escribir()
print('[ok] vig_watchdog: %s · ARMADO en show > Watchdog y abrir el vigilante (control/watchdog.bat)' % lib.module.estado())
