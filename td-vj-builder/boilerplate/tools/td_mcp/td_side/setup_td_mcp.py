# =============================================================
# setup_td_mcp.py — crea /project2/td_mcp (Web Server DAT 127.0.0.1:PORT + callbacks).
# Idempotente: si ya existe, solo actualiza callbacks/puerto y conserva Readonly.
# No toca nada mas del show.
#   Textport:  exec(open(project.folder + '/tools/td_mcp/td_side/setup_td_mcp.py', encoding='utf-8').read())
# Quitarlo:   op('/project2/td_mcp').destroy()
# =============================================================
import os, secrets

PORT = 9980                      # libres: 7000 Resolume, 7010 OSC, 12320/12321 Companion
PARENT = '/project2'
NAME = 'td_mcp'
BASE = project.folder + '/tools/td_mcp'

padre = op(PARENT)
comp = padre.op(NAME)
if comp is None:
    comp = padre.create(baseCOMP, NAME)
    comp.nodeX, comp.nodeY = -1200, 1200
    comp.color = (0.25, 0.25, 0.25)
    comp.comment = 'Puente Claude Code (MCP). Ver tools/td_mcp/README.md'

# --- parametros propios ---
if not hasattr(comp.par, 'Readonly'):
    pg = comp.appendCustomPage('MCP')
    pg.appendToggle('Readonly', label='Solo lectura')
    pg.appendToggle('Activo', label='Activo')
    comp.par.Activo = True
    pg.appendInt('Puerto', label='Puerto')
comp.par.Puerto = PORT

# --- callbacks ---
cb = comp.op('callbacks') or comp.create(textDAT, 'callbacks')
cb.text = open(BASE + '/td_side/td_mcp_callbacks.py', encoding='utf-8').read()
cb.nodeX, cb.nodeY = 0, 0

# --- web server ---
ws = comp.op('webserver') or comp.create(webserverDAT, 'webserver')
ws.nodeX, ws.nodeY = 200, 0
ws.par.callbacks = cb
ws.par.port.expr = "parent().par.Puerto"
ws.par.active.expr = "parent().par.Activo"

# --- token: UNO por computadora, en ~/.td_mcp/token (2026-12-01) ---
# Antes cada setup sacaba token nuevo y lo escribia en la carpeta del .toe abierto: al abrir otro show (UI_LAB vs
# la plantilla) el server MCP de la otra carpeta se quedaba con el viejo ("token invalido"). Ahora se reusa el de
# la compu y se escribe en los dos lugares (el local queda para servers viejos).
COMPU = os.path.join(os.path.expanduser('~'), '.td_mcp')
os.makedirs(COMPU, exist_ok=True)
tok = ''
try:
    tok = open(os.path.join(COMPU, 'token'), encoding='utf-8').read().split()[0]
except (OSError, IndexError):
    pass
if len(tok) < 32:
    tok = secrets.token_hex(16)
comp.store('td_mcp_token', tok)
for f in (os.path.join(COMPU, 'token'), BASE + '/.token'):
    try:
        with open(f, 'w', encoding='utf-8') as h:
            h.write('%s\n%d\n%s\n' % (tok, PORT, project.folder))
    except OSError as e:
        print('td_mcp: no pude escribir el token en', f, e)

# --- TEXTPORT (v3, 2026-12-01): lo que TD imprime y los errores, para que Claude los lea sin que se los copien ---
# 1) espejo de print(): sys.stdout / stderr siguen yendo al Textport y ademas a un buffer de las ultimas lineas
import sys, collections, time as _t
if not hasattr(sys, '_td_mcp_textport'):
    sys._td_mcp_textport = collections.deque(maxlen=2000)


class _Espejo:
    """Escribe en el Textport de siempre y guarda una copia con hora (sys._td_mcp_textport)."""
    _td_mcp = True

    def __init__(self, orig, tipo):
        self._orig, self._tipo, self._medio = orig, tipo, ''

    def write(self, s):
        try:
            self._medio += s
            *lineas, self._medio = self._medio.split('\n')
            for l in lineas:
                if l.strip():
                    sys._td_mcp_textport.append((_t.strftime('%H:%M:%S'), self._tipo, l[:400]))
        except Exception:
            pass
        return self._orig.write(s)

    def flush(self):
        return self._orig.flush()

    def __getattr__(self, n):
        return getattr(self._orig, n)


sys._td_mcp_espejo = _Espejo


def _poner_espejo():
    import sys
    for n, tipo in (('stdout', 'print'), ('stderr', 'error')):
        s = getattr(sys, n)
        if not getattr(s, '_td_mcp', False) and s.__class__.__name__ != 'StringIO':
            setattr(sys, n, sys._td_mcp_espejo(s, tipo))


sys._td_mcp_poner_espejo = _poner_espejo
# un cuadro despues: si este setup corre desde el MCP, la salida esta capturada (StringIO) en este momento
run('import sys; sys._td_mcp_poner_espejo()', delayFrames=1)

# 2) Error DAT: los errores y avisos de todo el proyecto, con hora y de donde salieron
el = comp.op('errores_log') or comp.create(errorDAT, 'errores_log')
el.nodeX, el.nodeY = 200, -150
el.par.source = '*'
el.par.maxlines = 300
el.par.clamp = True
el.par.active = True
_cb = comp.op('errores_log_callbacks')
if _cb is not None:
    _cb.nodeX, _cb.nodeY = 400, -150

# el token vive en storage: hay que volver a correr el setup despues de abrir el .toe
# (o dejar que lo haga este Execute DAT al arrancar)
ex = comp.op('al_arrancar') or comp.create(executeDAT, 'al_arrancar')
ex.nodeX, ex.nodeY = 0, -150
ex.text = (
    "def onStart():\n"
    "    exec(open(project.folder + '/tools/td_mcp/td_side/setup_td_mcp.py', encoding='utf-8').read())\n"
    "    return\n")
ex.par.start = True

print('td_mcp listo: %s  ->  http://127.0.0.1:%d/api  (Readonly=%s, Activo=%s)' % (
    comp.path, PORT, comp.par.Readonly.eval(), comp.par.Activo.eval()))
print('token escrito en', os.path.join(COMPU, 'token'), 'y', BASE + '/.token')
