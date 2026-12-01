# fx_intensidad_global.py — 2026-11-21 noche (pedido: "la intensidad del chaser y todos los fx deberia ser global").
# Param Fxint (pagina Efectos, arriba: INTENSIDAD GLOBAL DE EFECTOS, 0-1; 1 = como antes) multiplica el fundido de
# cada efecto de segunda capa (chaser, onda, respira, cascada, EQ, barrido, aro): los shaders hacen
# mix(visual, efecto, fade), asi que 0.6 = el efecto al 60 % sobre el visual. El fondo solido (base) no se toca.
# Sale solo en el cel (EFECTOS Y MASCARA > Efectos). Tras reinstalar led_slices / ledfx_* o fundido_fx*.py: volver a correr.
# QUITAR = True regresa las expresiones (el par se queda).
QUITAR = False
H = op('/project1/slices')
EF = (('chaser_led', 'Fadechaser'), ('onda_led', 'Fadeonda'), ('respira_led', 'Faderespira'), ('cascada_led', 'Fadecascada'),
      ('eq_led', 'Fadeeq'), ('barrido_led', 'Fadebarrido'), ('aro_led', 'Fadearo'))
pg = next(p for p in H.customPages if p.name == 'Efectos')
if not hasattr(H.par, 'Fxint'):
    h = pg.appendHeader('Hfxglobal', label='INTENSIDAD GLOBAL DE EFECTOS')[0]
    p = pg.appendFloat('Fxint', label='Intensidad de todos los efectos (0-1)')[0]
    p.default = 1.0; p.val = 1.0; p.min = 0; p.max = 1; p.clampMin = True; p.clampMax = True
    try:
        pg.sort(*(['Hfxglobal', 'Fxint'] + [q.name for q in pg.pars if q.name not in ('Hfxglobal', 'Fxint')]))
    except Exception as e:
        print('[!] no pude ordenar la pagina:', e)
n = 0
for nodo, fade in EF:
    o = H.op(nodo)
    if o is None:
        continue
    e = 'parent().par.%s' % fade + ('' if QUITAR else ' * parent().par.Fxint')
    if o.par.vec0valuex.expr != e:
        o.par.vec0valuex.expr = e; n += 1
print('[ok] Fxint =', H.par.Fxint.eval(), '·', n, 'efectos', 'sin' if QUITAR else 'con', 'intensidad global')
print('errores:', [(o.name, o.errors()) for o, _ in [(H.op(a), b) for a, b in EF] if o is not None and o.errors()])
