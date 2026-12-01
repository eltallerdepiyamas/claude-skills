# paleta_show.py — pestana Paleta en /project2/show: Color A, Color B y Rampa. Idempotente.
# Siempre (armar.py, Issue #29): Color A / B = colores 1 y 2 de la paleta de proyecto.json; los modulos de LED
# (ledfx_*, led_slices, slices_acabado) sacan de ahi su tinta. Solo en un show de SOLO VISUALES
# (modulos.escena_modular: false) ademas mandan sobre los visuales (Color1 = A..B con la Rampa, Color2 = B);
# con escenas el color de los visuales sale de la paleta de las escenas y aqui no se toca.
R = op('/project2')
S = R.op('show')
import json
_cfg = json.load(open(project.folder + '/proyecto.json', encoding='utf-8'))
_p = _cfg['paleta']['colores']
SOLO_VISUALES = not _cfg.get('modulos', {}).get('escena_modular', True)
pg = next((g for g in S.customPages if g.name == 'Paleta'), None) or S.appendCustomPage('Paleta')
if not hasattr(S.par, 'Colorar'):
    _que = '' if SOLO_VISUALES else ' (tinta de los LED)'      # nombre claro: con escenas solo pinta los LED
    for nombre, etiqueta, rgb in (('Colora', 'Color A' + _que, tuple(_p[0]['rgb'])), ('Colorb', 'Color B' + _que, tuple(_p[1]['rgb']))):
        t = pg.appendRGB(nombre, label=etiqueta)
        for p, v in zip(t, rgb):
            p.default = v
            p.val = v
if SOLO_VISUALES and not hasattr(S.par, 'Rampa'):            # la Rampa solo mueve visuales
    p = pg.appendFloat('Rampa', label='Rampa A a B')[0]
    p.normMin, p.normMax, p.min, p.max, p.clampMin, p.clampMax = 0, 1, 0, 1, True, True
    p.default = 0
n = 0
for k in (range(1, 17) if SOLO_VISUALES else ()):
    b = R.op('base%d' % k)
    if b is None or not hasattr(b.par, 'Color1r'):
        continue
    for c in 'rgb':
        a, d = 'op("/project2/show").par.Colora%s' % c, 'op("/project2/show").par.Colorb%s' % c
        getattr(b.par, 'Color1' + c).expr = '%s + (%s - %s) * op("/project2/show").par.Rampa' % (a, d, a)
        getattr(b.par, 'Color2' + c).expr = d
    n += 1
S.sortCustomPages('Correccion de color', 'Paleta', 'Audio', 'Resolucion')
print('visuales ligados', n, '(con escenas: solo la tinta de los LED)' if not SOLO_VISUALES else '', 'B', S.par.Colorbr.eval(), S.par.Colorbg.eval(), S.par.Colorbb.eval())
_b = next((R.op('base%d' % k) for k in range(1, 17) if R.op('base%d' % k) is not None and hasattr(R.op('base%d' % k).par, 'Color1r')), None)
if _b is not None:      # base1 puede estar vacia: se lee el primer visual que tenga paleta
    print(_b.name, 'Color1', _b.par.Color1r.eval(), _b.par.Color1g.eval(), _b.par.Color1b.eval())
