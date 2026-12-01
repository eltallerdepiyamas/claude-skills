# setup_midi_aprender.py — MODO APRENDER MIDI en AJUSTES > CONTROLES > Aprender MIDI (Issue #1, 2026-12-01).
# Idempotente; no cambia lo que se ve ni toca el mapa base. Lo corre armar.py despues del monitor MIDI.
#   exec(open(project.folder + '/builders/herramientas/setup_midi_aprender.py', encoding='utf-8').read())
# Como se usa y como funciona: builders/herramientas/midi_aprender_lib.py y docs/control.md.
P2 = op('/project2')
SHOW = P2.op('show')
assert SHOW is not None, 'falta /project2/show (correr setup_show.py)'
exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())

# ---- libreria ----
lib = P2.op('midi_aprender_lib') or P2.create(textDAT, 'midi_aprender_lib')
lib.text = open(project.folder + '/builders/herramientas/midi_aprender_lib.py', encoding='utf-8').read()
# en fila debajo de la entrada MIDI (recuadro zona_midi_entrada de recuadros_project2.py), sin encimarse
import re as _re
_zona = [o for o in P2.children if _re.fullmatch(r'midi_midiin\d+(_crudo)?|midi_tomadas|bs_canal\w*', o.name)]
x0 = min((o.nodeX for o in _zona), default=0)
y0 = min((o.nodeY for o in _zona), default=0) - 250
lib.nodeX, lib.nodeY = x0, y0


def _dat(tipo, nombre, x, texto):
    d = P2.op(nombre) or P2.create(tipo, nombre)
    d.nodeX, d.nodeY = x0 + x * 4 // 3, y0
    d.text = texto
    return d


# ---- la perilla llega: escucha la entrada CRUDA (asi una perilla tomada sigue llegando aqui) ----
cc = _dat(chopexecuteDAT, 'midi_aprender_cc', 150, '''# generado por setup_midi_aprender.py
def onValueChange(channel, sampleIndex, val, prev):
	op('midi_aprender_lib').module.perilla(channel, val, prev)
	return
''')
cc.par.chop.expr = "op('/project2/midi_midiin1_crudo') or op('/project2/midi_midiin1')"
cc.par.valuechange = True
cc.par.offtoon = cc.par.ontooff = cc.par.whileon = cc.par.whileoff = False

# ---- que parametro se toco en la UI (solo activo mientras aprende) ----
pe = _dat(parameterexecuteDAT, 'midi_aprender_par', 300, '''# generado por setup_midi_aprender.py
def onValueChange(par, prev):
	op('midi_aprender_lib').module.tocado(par)
	return

def onPulse(par):
	op('midi_aprender_lib').module.tocado(par)
	return
''')
pe.par.custom = True
pe.par.builtin = False
pe.par.pars = '*'
pe.par.valuechange = True
pe.par.onpulse = True
pe.par.active = False

# ---- pagina "Aprender MIDI" del hub (AJUSTES > CONTROLES > ANTES DEL SHOW, junto a MIDI; HUB_GRUPOS de setup_ui.py) ----
# Pagina propia: en la de MIDI ya no cabia sin scroll (regla de docs/ui.md: si no cabe, dos paginas).
PAGINA = 'Aprender MIDI'
SLOTS = lib.module.SLOTS
MIOS = ['Haprender', 'Aprender', 'Aprenderpar', 'Aprenderestado', 'Aprendertomar', 'Aprenderborrar', 'Aprenderborrartodo',
        'Hligadas'] + ['Ligada%d' % i for i in range(1, SLOTS + 1)]
for n in MIOS + ['Hmidishow', 'Hmidiaprender', 'Hmidiligadas', 'Hmidimonitor']:   # version de prueba: en la pagina MIDI
    p = getattr(SHOW.par, n, None)
    if p is not None and p.page.name != PAGINA:
        p.destroy()
pg = next((p for p in SHOW.customPages if p.name == PAGINA), None) or SHOW.appendCustomPage(PAGINA)


def _par(tipo, nombre, label, solo_leer=False):
    p = getattr(SHOW.par, nombre, None)
    if p is None:
        p = getattr(pg, 'append' + tipo)(nombre, label=label)[0]
    p.label = label
    p.readOnly = solo_leer
    return p


_par('Toggle', 'Aprender', 'Aprender')
_par('Str', 'Aprenderpar', 'Parametro', True)
_par('Str', 'Aprenderestado', 'Paso', True)
_par('Pulse', 'Aprendertomar', 'Tomar esta perilla')
_par('Pulse', 'Aprenderborrar', 'Borrar la ultima')
_par('Pulse', 'Aprenderborrartodo', 'Borrar todas')
for i in range(1, SLOTS + 1):
    _par('Str', 'Ligada%d' % i, str(i), True)

secciones(SHOW, PAGINA, [
    ('Haprender', 'APRENDER', ['Aprender', 'Aprenderpar', 'Aprenderestado', 'Aprendertomar', 'Aprenderborrar', 'Aprenderborrartodo']),
    ('Hligadas', 'LIGADAS EN ESTE SHOW', ['Ligada%d' % i for i in range(1, SLOTS + 1)]),
])
nombres = [p.name for p in SHOW.customPages]
if 'MIDI' in nombres:                               # justo despues de MIDI
    resto = [n for n in nombres if n != PAGINA]
    resto.insert(resto.index('MIDI') + 1, PAGINA)
    SHOW.sortCustomPages(*resto)

hub = _dat(parameterexecuteDAT, 'midi_aprender_hub', 450, '''# generado por setup_midi_aprender.py
def onValueChange(par, prev):
	if par.name == 'Aprender':
		op('midi_aprender_lib').module.aprender(par.eval())
	return

def onPulse(par):
	m = op('midi_aprender_lib').module
	if par.name == 'Aprendertomar':
		m.tomar()
	elif par.name == 'Aprenderborrar':
		m.borrar()
	elif par.name == 'Aprenderborrartodo':
		m.borrar(todas=True)
	return
''')
hub.par.op = SHOW.path
hub.par.custom = True
hub.par.builtin = False
hub.par.pars = 'Aprender Aprendertomar Aprenderborrar Aprenderborrartodo'
hub.par.valuechange = True
hub.par.onpulse = True

# ---- al abrir el .toe: cargar lo ligado de proyecto.json ----
ini = _dat(executeDAT, 'midi_aprender_ini', 600, '''# generado por setup_midi_aprender.py
def onStart():
	op('midi_aprender_lib').module.cargar()
	return
''')
ini.par.start = True
for n in ('create', 'exit', 'framestart', 'frameend', 'playstatechange', 'devicechange',
          'projectpresave', 'projectpostsave'):
    if hasattr(ini.par, n):
        setattr(ini.par, n, False)

for o in (lib, cc, pe, hub, ini):
    o.tags.add('tdvj_midi_aprender')
    o.comment = 'MODO APRENDER MIDI (setup_midi_aprender.py)'

lib.module.cargar()
print('[ok] aprender MIDI: AJUSTES > CONTROLES > Aprender MIDI · ligadas en este show: %d'
      % len(lib.module.mapa()))
