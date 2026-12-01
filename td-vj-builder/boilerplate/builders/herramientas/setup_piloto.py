# setup_piloto.py — instala el PILOTO AUTOMATICO y el VIGIA DE VIDEO (para shows sin operador).
#   show: paginas Piloto y Vigia (los ajustes; la UI los muestra en la pestana PILOTO y el chip AUTO de arriba).
#   /project2/show/piloto: piloto_lib (logica, de builders/herramientas/piloto_lib.py) · piloto_exec (cada cuadro)
#                          · piloto_pulsos (Siguiente) · piloto_perform (FPS/memoria) · vigia_res (salida 64x36)
#   /project2: piloto_b (switch que prepara lo que entra) + piloto_cross (fundido) entre switch2 y level1.
# Idempotente: conserva los valores que ya tengas. armar.py lo corre. Apagado por default (Pilotoauto).
import ast
R = op('/project2')
S = R.op('show')

# pagina de cada parametro (pestanas de la UI: PILOTO / REPERTORIO / VIGIA). Si un parametro esta en otra
# pagina (instalacion vieja), se vuelve a crear en la suya con el mismo valor.
REPERTORIO = ('Pilotologo', 'Pilotoorden', 'Pilotoexcluir', 'Pilotoderiva', 'Pilotoderivarango',
              'Pilotoretomar', 'Pilotoregistro')
GUARDADO = {}


def _canales():
    """Canales del piloto = los de BANCOS (ui_bancos.py), con su tipo de GRUPOS."""
    src = open(project.folder + '/builders/herramientas/ui_bancos.py', encoding='utf-8').read()
    asg = {n.targets[0].id: n.value for n in ast.parse(src).body
           if isinstance(n, ast.Assign) and hasattr(n.targets[0], 'id')}
    ev = lambda n: eval(compile(ast.Expression(n), 'ui_bancos', 'eval'), {'__builtins__': {}})   # admite [None] * 16
    bancos = ev(asg['BANCOS']) if 'BANCOS' in asg else {}
    grupos = ev(asg['GRUPOS']) if 'GRUPOS' in asg else {}
    return [(c, grupos.get(c, '')) for c in sorted(bancos)]


CANALES = _canales()
for c, _ in CANALES:
    REPERTORIO += ('Pilotoch%d' % c, 'Pilotopeso%d' % c)


def pagina(n):
    return next((g for g in S.customPages if g.name == n), None) or S.appendCustomPage(n)


def _mover(pg, n):
    dest = pagina('Repertorio') if n in REPERTORIO else pg
    p = getattr(S.par, n, None)
    if p is not None and p.page.name != dest.name:
        GUARDADO[n] = p.eval()
        p.destroy()
    return dest


def _restaurar(n):
    if n in GUARDADO:
        getattr(S.par, n).val = GUARDADO.pop(n)


def num(pg, n, label, v, lo, hi, entero=False):
    pg = _mover(pg, n)
    if not hasattr(S.par, n):
        p = (pg.appendInt if entero else pg.appendFloat)(n, label=label)[0]
        p.default = v
        p.val = v
    _restaurar(n)
    p = getattr(S.par, n)
    p.normMin, p.normMax = lo, hi
    p.clampMin, p.min = True, lo
    return p


def tog(pg, n, label, v):
    pg = _mover(pg, n)
    if not hasattr(S.par, n):
        p = pg.appendToggle(n, label=label)[0]
        p.default = v
        p.val = v
    _restaurar(n)
    return getattr(S.par, n)


def menu(pg, n, label, nombres, etiquetas, v):
    pg = _mover(pg, n)
    if not hasattr(S.par, n):
        p = pg.appendMenu(n, label=label)[0]
        p.menuNames, p.menuLabels = nombres, etiquetas
        p.default = v
        p.val = v
    _restaurar(n)
    return getattr(S.par, n)


pg = pagina('Piloto')
tog(pg, 'Pilotoauto', 'AUTO (piloto automatico)', False)
if not hasattr(S.par, 'Pilotosiguiente'):
    pg.appendPulse('Pilotosiguiente', label='Siguiente ya')
tog(pg, 'Pilotoquedarse', 'Quedarse aqui', False)
num(pg, 'Pilotoduracion', 'Duracion por visual (s)', 30.0, 5.0, 180.0)
num(pg, 'Pilotovariacion', 'Variacion (±)', 0.25, 0.0, 0.8)
num(pg, 'Pilotominimo', 'Minimo en pantalla (s)', 8.0, 2.0, 60.0)
tog(pg, 'Pilotodrop', 'Cambiar en drop', True)
num(pg, 'Pilotodropsens', 'Sensibilidad del drop', 0.5, 0.0, 1.0)
tog(pg, 'Pilotoenkick', 'Cambiar en kick', True)
menu(pg, 'Pilototransicion', 'Transicion', ['fundido', 'corte'], ['Fundido', 'Corte (en kick)'], 'fundido')
num(pg, 'Pilototransdur', 'Duracion transicion (s)', 1.5, 0.0, 4.0)
# un toggle + peso por canal de BANCOS; los canales que ya no estan en BANCOS se quitan (el piloto no los usa)
for p in [p for p in S.customPars if p.name.startswith(('Pilotoch', 'Pilotopeso'))]:
    k = p.name.replace('Pilotoch', '').replace('Pilotopeso', '')
    if k.isdigit() and int(k) not in [c for c, _ in CANALES]:
        p.destroy()
for c, tipo in CANALES:
    tog(pg, 'Pilotoch%d' % c, ('CH%d  %s' % (c, tipo)).strip(), True).label = ('CH%d  %s' % (c, tipo)).strip()
    num(pg, 'Pilotopeso%d' % c, 'Peso CH%d' % c, 1.0, 0.0, 3.0).label = '      peso CH%d' % c
num(pg, 'Pilotologo', 'Logo cada N cambios (0 = libre)', 4, 0, 12, entero=True)
menu(pg, 'Pilotoorden', 'Orden', ['aleatorio', 'secuencia'], ['Aleatorio sin repetir', 'En secuencia'], 'aleatorio')
pr = _mover(pg, 'Pilotoexcluir')
if not hasattr(S.par, 'Pilotoexcluir'):
    pr.appendStr('Pilotoexcluir', label='Excluir pads (ej. 9-4 10-12)')
_restaurar('Pilotoexcluir')
tog(pg, 'Pilotoderiva', 'Deriva de sliders', True)
num(pg, 'Pilotoderivarango', 'Rango de deriva (±)', 0.12, 0.0, 0.5)
num(pg, 'Pilotoretomar', 'Retomar tras manual (s)', 20.0, 0.0, 300.0)
num(pg, 'Pilotoregistro', 'Registro de resistencia (min, 0 = no)', 5.0, 0.0, 60.0)
pv = pagina('Vigia')
tog(pv, 'Vigia', 'Vigia de video', True)
num(pv, 'Vigianegro', 'Umbral de negro (pico de brillo)', 0.05, 0.0, 0.3)
num(pv, 'Vigiasat', 'Umbral de saturado (% de pantalla)', 0.6, 0.2, 1.0)
num(pv, 'Vigiatol', 'Tolerancia (s)', 4.0, 1.0, 30.0)

# --- secciones con titulo (regla de UI legible). Un parametro nuevo va en su seccion aqui.
_ch = []
for c, _ in CANALES:
    _ch += ['Pilotoch%d' % c, 'Pilotopeso%d' % c]
SECCIONES = {
    'Piloto': [
        ('Hencendido', 'ENCENDIDO', ['Pilotoauto', 'Pilotosiguiente', 'Pilotoquedarse']),
        ('Hritmo', 'RITMO', ['Pilotoduracion', 'Pilotovariacion', 'Pilotominimo', 'Pilotodrop', 'Pilotodropsens', 'Pilotoenkick']),
        ('Htransicion', 'TRANSICION', ['Pilototransicion', 'Pilototransdur']),
    ],
    'Repertorio': [
        ('Hcanales', 'CANALES Y PESOS', _ch),
        ('Hrepertorio', 'REPERTORIO', ['Pilotologo', 'Pilotoorden', 'Pilotoexcluir']),
        ('Hderiva', 'DERIVA Y RETOMAR', ['Pilotoderiva', 'Pilotoderivarango', 'Pilotoretomar']),
        ('Hregistro', 'REGISTRO', ['Pilotoregistro']),
    ],
    'Vigia': [
        ('Hvigia', 'VIGIA DE VIDEO', ['Vigia', 'Vigianegro', 'Vigiasat', 'Vigiatol']),
    ],
}
for nombre_pag, secs in SECCIONES.items():
    g = pagina(nombre_pag)
    orden = []
    for hn, hl, pars in secs:
        h = getattr(S.par, hn, None)
        if h is not None and h.page.name != g.name:
            h.destroy()
        if not hasattr(S.par, hn):
            g.appendHeader(hn, label=hl)
        getattr(S.par, hn).label = hl
        orden += [hn] + [n for n in pars if hasattr(S.par, n)]
    g.sort(*(orden + [p.name for p in g.pars if p.name not in orden]))
nombres = [g.name for g in S.customPages if g.name not in ('Repertorio', 'Vigia')]
k = nombres.index('Piloto') + 1
S.sortCustomPages(*(nombres[:k] + ['Repertorio', 'Vigia'] + nombres[k:]))
pp = op('/project2/ui_perform/par_show_piloto')
if pp is not None:
    pp.par.pagescope = 'Piloto Repertorio Vigia'

# --- COMP piloto dentro de show
P = S.op('piloto') or S.create(baseCOMP, 'piloto')
P.nodeX, P.nodeY = 400, -600
P.comment = 'piloto automatico + vigia de video · builders/herramientas/setup_piloto.py'
lib = P.op('piloto_lib') or P.create(textDAT, 'piloto_lib')
lib.text = open(project.folder + '/builders/herramientas/piloto_lib.py', encoding='utf-8').read().lstrip('﻿')
lib.nodeX, lib.nodeY = 0, 0
P.unstore('pil')
P.unstore('bancos_cache')
P.unstore('logos_cache')
ex = P.op('piloto_exec') or P.create(executeDAT, 'piloto_exec')
ex.nodeX, ex.nodeY = 200, 0
ex.text = '\n'.join(['# cada cuadro: piloto automatico + vigia (piloto_lib)', 'def onFrameStart(frame):',
                     "    op('piloto_lib').module.tick()", '    return', ''])
ex.par.framestart = True
ex.par.active = True
px = P.op('piloto_pulsos') or P.create(parameterexecuteDAT, 'piloto_pulsos')
px.nodeX, px.nodeY = 400, 0
px.par.op = S.path
px.par.pars = 'Pilotosiguiente Pilotoauto'
px.par.onpulse = True
px.par.valuechange = True
px.text = '\n'.join(['def onPulse(par):', "    op('piloto_lib').module.siguiente()", '    return', '',
                     'def onValueChange(par, prev):', "    op('piloto_lib').module.log('AUTO ' + ('ON' if par.eval() else 'OFF'))",
                     '    return', ''])
pf = P.op('piloto_perform') or P.create(performCHOP, 'piloto_perform')
pf.nodeX, pf.nodeY = 0, -150
sel = P.op('vigia_in') or P.create(selectTOP, 'vigia_in')
sel.par.top = '/project2/master_visuales'
sel.nodeX, sel.nodeY = 200, -150
res = P.op('vigia_res') or P.create(resolutionTOP, 'vigia_res')
res.inputConnectors[0].connect(sel)
res.par.outputresolution = 'custom'
res.par.resolutionw, res.par.resolutionh = 64, 36
res.nodeX, res.nodeY = 400, -150

# --- fundido entre switch2 y level1
sw, lv = R.op('switch2'), R.op('level1')
b = R.op('piloto_b')
if b is None:
    b = R.create(switchTOP, 'piloto_b')
    for inp in sw.inputs:
        inp.outputConnectors[0].connect(b)
    b.par.index = sw.par.index.eval()
b.nodeX, b.nodeY = sw.nodeX, sw.nodeY - 200
b.comment = 'piloto: prepara el visual que entra (mismas entradas que switch2)'
cr = R.op('piloto_cross')
if cr is None:
    cr = R.create(crossTOP, 'piloto_cross')
    cr.inputConnectors[0].connect(sw)
    cr.inputConnectors[1].connect(b)
    lv.inputConnectors[0].connect(cr)
    cr.par.cross = 0.0
cr.nodeX, cr.nodeY = sw.nodeX + 600, sw.nodeY - 100
cr.comment = 'piloto: fundido (0 = switch2 al aire)'
falta = len(sw.inputs) - len(b.inputs)
print('[ok] piloto instalado · AUTO', 'ON' if S.par.Pilotoauto.eval() else 'OFF', '· entradas piloto_b %d/%d' % (len(b.inputs), len(sw.inputs)),
      '' if not falta else '[X] faltan entradas en piloto_b: borra piloto_b y vuelve a correr')
