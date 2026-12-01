# ctl_gostream — AUTOCORTE del switcher OSEE GoStream desde TD (via Companion).
#   TD no le habla al GoStream: le "aprieta" a Companion los botones de la pagina SWITCHER
#   (/location/<pag>/<fila>/<col>/press por OSC al puerto de Companion) y Companion se lo pasa al switcher con
#   su modulo oficial. Asi, si Osee cambia su protocolo, solo se actualiza el modulo de Companion.
#   Donde quedo cada boton lo dice control/gostream.json (lo escribe control/gen_companion_gostream.py).
#
#   Pagina Switcher del hub:
#     AUTOCORTE   Gsauto (ON = corta solo) · Gssiguiente (cortar ya) · Gsactual (lectura)
#     RITMO       Gscada (s) · Gsvariacion (± s) · Gsenkick (espera el kick para cortar)
#     CORTE       Gsmodo (corte directo / PVW + AUTO) · Gsfuentes ("1 2 3 4") · Gsorden (secuencia / aleatorio)
#     COMPANION   Gspagina · Gshost · Gsport (de proyecto.json -> companion y de gostream.json)
#   Stream Deck XL, fila 4 de SWITCHER: AUTOCORTE · SIGUIENTE · CADA - / + · AL AIRE (TD le manda gs_* de vuelta).
# Idempotente; conserva los valores. Apagado por default (Gsauto = Off). Quitar: desinstalar.py
import json
import os

S = op('/project2/show')
F = project.folder

LIB = r'''# gs_lib — autocorte del GoStream (lo escribe modulos/ctl_gostream/instalar.py; no editar aqui)
import json, random

MAPA = 'control/gostream.json'


def S():
    return op('/project2/show')


def st():
    d = parent().fetch('gs', None, search=False)
    if not isinstance(d, dict):
        d = {'prox': 0.0, 'i': -1, 'actual': None, 'espera': 0.0}
        parent().store('gs', d)
    return d


def mapa():
    m = parent().fetch('mapa', None, search=False)
    if m is None:
        try:
            m = json.load(open(project.folder + '/' + MAPA, encoding='utf-8'))
        except Exception as e:
            debug('gostream: falta ' + MAPA + ' (correr control/gen_companion_gostream.py): ' + str(e))
            m = {}
        parent().store('mapa', m)
    return m


def fuentes():
    return [x for x in str(S().par.Gsfuentes.eval()).replace(',', ' ').split() if x.isdigit()]


def apretar(fila, col):
    p = int(S().par.Gspagina.eval())
    op('gs_out').sendOSC('/location/%d/%d/%d/press' % (p, int(fila), int(col)), [1])


def avisar(nombre, valor):
    """Variable de Companion (la ve el Stream Deck: gs_auto, gs_cada, gs_actual)."""
    try:
        op('gs_out').sendOSC('/custom-variable/%s/value' % nombre, [str(valor)])
    except Exception:
        pass


def cortar(src=None):
    """Lleva la fuente `src` (o la siguiente) al aire. Directo = boton PGM; AUTO = PVW y luego AUTO."""
    s, d, m = S(), st(), mapa()
    lista = fuentes()
    if not lista or not m:
        return
    if src is None:
        if s.par.Gsorden.eval() == 'aleatorio' and len(lista) > 1:
            src = random.choice([x for x in lista if x != d.get('actual')])
        else:
            d['i'] = (d['i'] + 1) %% len(lista)
            src = lista[d['i']]
    src = str(src)
    if s.par.Gsmodo.eval() == 'auto':
        pos = m.get('pvw', {}).get(src)
        if pos is None:
            return
        apretar(*pos)
        run("op(%%r).module.apretar(*args[0])" %% me.path, m['auto'], delayFrames=2)    # PVW ya llego: AUTO
    else:
        pos = m.get('pgm', {}).get(src)
        if pos is None:
            return
        apretar(*pos)
    d['actual'] = src
    s.par.Gsactual.readOnly = False
    s.par.Gsactual = 'IN' + src
    s.par.Gsactual.readOnly = True
    avisar('gs_actual', 'IN' + src)
    programar()


def programar():
    s, d = S(), st()
    var = float(s.par.Gsvariacion.eval())
    d['prox'] = absTime.seconds + max(1.0, float(s.par.Gscada.eval()) + random.uniform(-var, var))
    d['espera'] = 0.0


def tick():
    s = S()
    if not s.par.Gsauto.eval():
        return
    d = st()
    ahora = absTime.seconds
    if ahora < d['prox']:
        return
    if s.par.Gsenkick.eval():
        if not d['espera']:
            d['espera'] = ahora
        k = op('/project2/audio/master_audio')
        golpe = k is not None and k['kick'] is not None and k['kick'].eval() > 0.5
        if not golpe and ahora - d['espera'] < 2.0:      # sin kick en 2 s, corta igual
            return
    cortar()


def estado():
    """Al prender / apagar o cambiar el ritmo: avisa a Companion y reinicia la cuenta."""
    s = S()
    avisar('gs_auto', 'ON' if s.par.Gsauto.eval() else '')
    avisar('gs_cada', '%d s' %% int(s.par.Gscada.eval()))
    programar()
'''

EXEC = '''# gs_exec — cada cuadro: autocorte (gs_lib)
def onFrameStart(frame):
    op('gs_lib').module.tick()
    return
'''

PAREXEC = '''# gs_pars — pagina Switcher del hub
def onValueChange(par, prev):
    op('gs_lib').module.estado()
    return


def onPulse(par):
    if par.name == 'Gssiguiente':
        op('gs_lib').module.cortar()
    elif par.name == 'Gsrecargar':
        parent().unstore('mapa')
        op('gs_lib').module.mapa()
    return
'''


def pagina(nombre):
    return next((g for g in S.customPages if g.name == nombre), None) or S.appendCustomPage(nombre)


def par(pg, tipo, n, label, defecto=None, lo=None, hi=None, menu=None):
    if not hasattr(S.par, n):
        getattr(pg, 'append' + tipo)(n, label=label)
        p = getattr(S.par, n)
        if menu:
            p.menuNames, p.menuLabels = [a for a, _ in menu], [b for _, b in menu]
        if defecto is not None:
            p.default = defecto
            p.val = defecto
    p = getattr(S.par, n)
    if lo is not None:
        p.normMin, p.normMax = lo, hi
        p.clampMin, p.min = True, lo
    return p


if S is None:
    raise SystemExit('[alto] falta /project2/show')
proy = json.load(open(F + '/proyecto.json', encoding='utf-8')) if os.path.exists(F + '/proyecto.json') else {}
comp = proy.get('companion', {})
mapa = {}
if os.path.exists(F + '/control/gostream.json'):
    mapa = json.load(open(F + '/control/gostream.json', encoding='utf-8'))

pg = pagina('Switcher')
par(pg, 'Toggle', 'Gsauto', 'AUTOCORTE (corta solo)', False)
if not hasattr(S.par, 'Gssiguiente'):
    pg.appendPulse('Gssiguiente', label='Cortar ya (siguiente)')
par(pg, 'Str', 'Gsactual', 'Al aire', '-')
S.par.Gsactual.readOnly = True
par(pg, 'Float', 'Gscada', 'Cada (s)', 8.0, 1.0, 120.0)
par(pg, 'Float', 'Gsvariacion', 'Variacion (± s)', 2.0, 0.0, 30.0)
par(pg, 'Toggle', 'Gsenkick', 'Cortar en el kick', True)
par(pg, 'Menu', 'Gsmodo', 'Como corta', 'corte', menu=[('corte', 'Corte directo (PGM)'), ('auto', 'PVW + AUTO (transicion del switcher)')])
par(pg, 'Str', 'Gsfuentes', 'Entradas que rotan (ej. 1 2 3 4)',
    ' '.join(str(i) for i in range(1, int(mapa.get('entradas', proy.get('gostream', {}).get('entradas', 4))) + 1)))
par(pg, 'Menu', 'Gsorden', 'Orden', 'secuencia', menu=[('secuencia', 'En secuencia'), ('aleatorio', 'Aleatorio sin repetir')])
par(pg, 'Int', 'Gspagina', 'Pagina SWITCHER en Companion', int(mapa.get('pagina', 1)), 1, 99)
par(pg, 'Str', 'Gshost', 'Companion (IP)', '127.0.0.1')
par(pg, 'Int', 'Gsport', 'Companion (puerto OSC)', int(comp.get('companion_escucha', 12321)), 1, 65535)
if not hasattr(S.par, 'Gsrecargar'):
    pg.appendPulse('Gsrecargar', label='Releer control/gostream.json')
if mapa.get('pagina'):
    S.par.Gspagina = int(mapa['pagina'])          # el generador manda: si se rehizo el Stream Deck, la pagina cambia

C = S.op('gostream') or S.create(baseCOMP, 'gostream')
C.nodeX, C.nodeY = 600, -600
C.comment = 'autocorte del GoStream via Companion · modulos/ctl_gostream'
C.unstore('mapa')
out = C.op('gs_out') or C.create(oscoutDAT, 'gs_out')
out.par.address.expr = "op('/project2/show').par.Gshost.eval()"
out.par.port.expr = "int(op('/project2/show').par.Gsport.eval())"
out.nodeX, out.nodeY = 0, -150
lib = C.op('gs_lib') or C.create(textDAT, 'gs_lib')
lib.text = LIB.replace('%%', '%')
ex = C.op('gs_exec') or C.create(executeDAT, 'gs_exec')
ex.text = EXEC
ex.par.framestart = True
ex.par.active = True
ex.nodeX = 200
px = C.op('gs_pars') or C.create(parameterexecuteDAT, 'gs_pars')
px.par.op = S.path
px.par.pars = 'Gsauto Gscada Gsvariacion Gssiguiente Gsrecargar'
px.par.valuechange = True
px.par.onpulse = True
px.text = PAREXEC
px.nodeX = 400

# los botones del Stream Deck (AUTOCORTE, CADA) mandan /td/show/... a TD: el router OSC tiene que entenderlos.
# Un .toe viejo trae un oscin1_callbacks sin showSet/showInc: se pone el de control/oscin1_callbacks.py.
cb = op('/project2/base17/escena_modular/oscin1_callbacks')
if cb is not None and 'def showInc' not in cb.text and os.path.exists(F + '/control/oscin1_callbacks.py'):
    cb.text = open(F + '/control/oscin1_callbacks.py', encoding='utf-8').read().lstrip('﻿')
    print('     oscin1_callbacks actualizado (entendia /td/show/... del Stream Deck)')

exec(open(F + '/modulos/secciones.py', encoding='utf-8').read())
secciones(S, 'Switcher', [
    ('Hgsauto', 'AUTOCORTE', ['Gsauto', 'Gssiguiente', 'Gsactual']),
    ('Hgsritmo', 'RITMO', ['Gscada', 'Gsvariacion', 'Gsenkick']),
    ('Hgscorte', 'CORTE', ['Gsmodo', 'Gsfuentes', 'Gsorden']),
    ('Hgscomp', 'COMPANION', ['Gspagina', 'Gshost', 'Gsport', 'Gsrecargar']),
])
print('[ok] ctl_gostream: pagina Switcher · Companion %s:%s pagina %s · %s' % (
    S.par.Gshost.eval(), S.par.Gsport.eval(), S.par.Gspagina.eval(),
    'mapa OK' if mapa else 'FALTA control/gostream.json (correr control/gen_companion_gostream.py)'))
