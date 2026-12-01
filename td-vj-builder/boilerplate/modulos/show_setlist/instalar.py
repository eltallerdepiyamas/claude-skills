# show_setlist — SETLIST del show (de Little Jesus). Hub /project2/show, pagina "Setlist".
#   La lista vive en control/setlist.txt: una cancion por linea, opcional " | bloque" (cualquier palabra:
#   cada bloque distinto toma un color, en el orden en que aparece). Si el archivo no existe se crea con
#   proyecto.json -> "setlist" (lista de nombres) o con un ejemplo.
#   Cancion (numero) · Cancionnombre / Cancionsigue (lectura) · Setlistant / Setlistsig · Setlistver (panel en la UI)
#   · Setlisteditar (abre el .txt en TD; al guardar se recarga solo) · Setlistrecargar.
#   Nodos en /project2/show: setlist (tabla) · setlist_txt · setlist_lib · setlist_exec · setlist_cambio.
#   Solo INFORMA en que cancion vamos (no cambia nada solo). El panel y la barra los pone ui.py.
# Idempotente: conserva la cancion actual. Quitar: modulos/show_setlist/desinstalar.py
import json
import os

ARCHIVO = 'control/setlist.txt'

LIB = r'''# setlist_lib — setlist del show (lo escribe modulos/show_setlist/instalar.py; no editar aqui)
ARCHIVO = 'control/setlist.txt'
# colores de sistema de Apple, uno por bloque en el orden en que aparecen en la lista
PALETA = ((0.04, 0.52, 1.0), (0.75, 0.35, 0.95), (1.0, 0.62, 0.04), (0.19, 0.82, 0.35),
          (1.0, 0.22, 0.37), (1.0, 0.84, 0.04), (0.25, 0.78, 0.85))
SIN_BLOQUE = (0.25, 0.78, 0.85)        # acento de SHOW
CTRL = (0.17, 0.17, 0.18)


def cargar():
    """Lee control/setlist.txt a la tabla `setlist` (n · nombre · bloque). Devuelve cuantas canciones hay."""
    t = op('setlist')
    filas = []
    try:
        src = op('setlist_txt')
        if src is not None and src.text.strip():
            crudo = src.text
        else:
            with open(project.folder + '/' + ARCHIVO, encoding='utf-8') as f:
                crudo = f.read()
        for linea in crudo.lstrip(chr(0xfeff)).splitlines():
            linea = linea.strip()
            if not linea or linea.startswith('#'):
                continue
            nombre, _, bloque = linea.partition('|')
            filas.append((nombre.strip(), bloque.strip().lower()))
    except Exception as e:
        debug('setlist: no pude leer ' + ARCHIVO + ': ' + str(e))
    t.clear()
    t.appendRow(['n', 'nombre', 'bloque'])
    for i, (nombre, bloque) in enumerate(filas, start=1):
        t.appendRow([i, nombre, bloque])
    p = parent().par.Cancion
    n = max(len(filas), 1)
    p.max = p.normMax = n
    if p.eval() > n:
        p.val = n
    return len(filas)          # la UI trae lugares de sobra y solo ensena los que existen: no hay que rehacerla


def total():
    return max(op('setlist').numRows - 1, 0)


def actual():
    return int(parent().par.Cancion.eval())


def nombre(n):
    t = op('setlist')
    n = int(n)
    return t[n, 'nombre'].val if 1 <= n < t.numRows else ''


def bloque(n):
    t = op('setlist')
    n = int(n)
    return t[n, 'bloque'].val if 1 <= n < t.numRows else ''


def ir(n):
    parent().par.Cancion = max(1, min(total() or 1, int(n)))


def mover(delta):
    ir(actual() + int(delta))


def color(n):
    """Color del bloque de la cancion n (el acento de SHOW si no tiene bloque)."""
    b = bloque(n)
    if not b:
        return SIN_BLOQUE
    vistos = []
    for i in range(1, total() + 1):
        x = bloque(i)
        if x and x not in vistos:
            vistos.append(x)
    return PALETA[vistos.index(b) % len(PALETA)]


def fondo(n, k):
    """Fila de la lista en la UI: la actual con el color de su bloque, las demas grises."""
    return color(n)[k] if actual() == int(n) else CTRL[k]


def tinta(n, k):
    return (1.0, 1.0, 1.0)[k] if actual() == int(n) else (0.60, 0.61, 0.64)[k]


def barra():
    """Texto de la barra: '03 / 28   LA LUNA'."""
    tot = total()
    return ('%02d / %02d   %s' % (actual(), tot, nombre(actual()).upper())) if tot else 'Setlist vacio'


def sigue():
    n, tot = actual(), total()
    return ('Sigue  ·  ' + nombre(n + 1)) if n < tot else ('Ultima cancion' if tot else '')
'''

EXEC = '''# setlist_exec — pulsos de la pagina Setlist
def onPulse(par):
    m = op('setlist_lib').module
    if par.name == 'Setlistsig':
        m.mover(1)
    elif par.name == 'Setlistant':
        m.mover(-1)
    elif par.name == 'Setlistrecargar':
        op('setlist_txt').par.loadonstartpulse.pulse()
        m.cargar()
    elif par.name == 'Setlisteditar':
        op('setlist_txt').par.edit.pulse()
    return
'''

# el DAT Execute no avisa de forma fiable cuando cambia un Text DAT (probado en LJ): se revisa 2 veces por segundo
CAMBIO = '''# setlist_cambio — si cambio el texto de setlist_txt (edicion en TD o recarga), rehace la tabla
def onFrameStart(frame):
    if frame % 15:
        return
    t = op('setlist_txt')
    if t is None:
        return
    if t.text != me.fetch('visto', None, storeDefault=False):
        me.store('visto', t.text)
        op('setlist_lib').module.cargar()
    return
'''

PLANTILLA = '''# SETLIST del show — una cancion por linea, en orden. Se edita desde TD: hub -> Setlist -> "Editar setlist"
# (al guardar se recarga solo). Lineas vacias y las que empiezan con # no cuentan.
# Opcional: despues del nombre, " | " y un bloque (cualquier palabra). Cada bloque distinto toma un color
# en la UI, en el orden en que aparece. Ejemplo:   Cancion de apertura | intro
'''


def archivo():
    ruta = project.folder + '/' + ARCHIVO
    if os.path.exists(ruta):
        return 'ya estaba'
    canciones = []
    pj = project.folder + '/proyecto.json'
    if os.path.exists(pj):
        canciones = json.load(open(pj, encoding='utf-8')).get('setlist') or []
    if not canciones:
        canciones = ['Primera cancion | apertura', 'Segunda cancion | apertura', 'Tercera cancion', 'Encore | cierre']
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(PLANTILLA + '\n' + '\n'.join(str(c) for c in canciones) + '\n')
    return 'creado con %d canciones' % len(canciones)


S = op('/project2/show')
if S is None:
    raise SystemExit('[alto] no encuentro /project2/show')
estado_txt = archivo()
pg = next((g for g in S.customPages if g.name == 'Setlist'), None) or S.appendCustomPage('Setlist')
if not hasattr(S.par, 'Cancion'):
    pg.appendInt('Cancion', label='Numero de cancion')
    S.par.Cancion = 1
p = S.par.Cancion
p.min = p.normMin = 1
p.clampMin = p.clampMax = True
p.default = 1
for name, label, tipo in (('Setlistant', 'Anterior', 'pulse'), ('Setlistsig', 'Siguiente', 'pulse'),
                          ('Setlistver', 'Ver setlist en la UI', 'toggle'),
                          ('Setlisteditar', 'Editar setlist (control/setlist.txt)', 'pulse'),
                          ('Setlistrecargar', 'Recargar setlist', 'pulse')):
    if not hasattr(S.par, name):
        (pg.appendPulse if tipo == 'pulse' else pg.appendToggle)(name, label=label)
for name, label, e in (('Cancionnombre', 'Cancion', "me.op('setlist_lib').module.nombre(me.par.Cancion.eval())"),
                       ('Cancionsigue', 'Sigue', "me.op('setlist_lib').module.nombre(me.par.Cancion.eval() + 1)")):
    if not hasattr(S.par, name):
        pg.appendStr(name, label=label)
    q = getattr(S.par, name)
    q.readOnly = False
    q.expr = e
    q.mode = ParMode.EXPRESSION
    q.readOnly = True

for n in ('setlist_lib', 'setlist_exec', 'setlist_cambio'):
    o = S.op(n)
    if o is not None:
        o.destroy()
t = S.op('setlist') or S.create(tableDAT, 'setlist')
t.nodeX, t.nodeY = -600, -1100
txt = S.op('setlist_txt') or S.create(textDAT, 'setlist_txt')
txt.nodeX, txt.nodeY = -800, -1100
txt.par.file = ARCHIVO              # relativa: cada show trae su propio control/setlist.txt
txt.par.syncfile = True
txt.par.loadonstartpulse.pulse()
cam = S.create(executeDAT, 'setlist_cambio')
cam.nodeX, cam.nodeY = -800, -1250
cam.par.framestart = True
cam.text = CAMBIO
lib = S.create(textDAT, 'setlist_lib')
lib.text = LIB
lib.nodeX, lib.nodeY = -400, -1100
ex = S.create(parameterexecuteDAT, 'setlist_exec')
ex.nodeX, ex.nodeY = -200, -1100
ex.par.op = S.path
ex.par.pars = 'Setlistsig Setlistant Setlistrecargar Setlisteditar'
ex.par.valuechange = False
ex.par.onpulse = True
ex.text = EXEC
n = lib.module.cargar()

# secciones con titulo (regla de UI legible)
exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
secciones(S, 'Setlist', [('Hsetlistahora', 'Ahora', ['Cancion', 'Cancionnombre', 'Cancionsigue', 'Setlistant', 'Setlistsig']),
                         ('Hsetlistlista', 'Lista', ['Setlistver', 'Setlisteditar', 'Setlistrecargar'])])
# la UI (barra y panel) la rehace modulos.py al terminar de instalar (directo, no diferido)
print('[ok] setlist: %d canciones (%s) · actual %d %s' % (n, estado_txt, S.par.Cancion.eval(), lib.module.nombre(S.par.Cancion.eval())))
