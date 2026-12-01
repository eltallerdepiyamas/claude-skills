# blanco_fx_70.py — 2026-11-21 noche (pedido: "los blancos son muy blancos"): blanco de los efectos 0.85 -> 0.7 (copia de blanco_fx_85.py).
# La tinta "blanco" de la segunda capa (base / solido, EQ, onda, barrido y el logo en blanco) mandaba 1.0 -> BLANCO.
# Los colores A / B de la paleta no cambian. Tras reinstalar led_slices / ledfx_*: volver a correr.
# BLANCO = 1.0 regresa lo de antes.
BLANCO = 0.7
C = op('/project1/slices')
n = 0
for o in C.children:
    if o.OPType != 'glslTOP':
        continue
    for pr in o.pars('vec*value*'):
        e = pr.expr
        if not e:
            continue
        nuevo = e
        for v in ('1.0', '0.85', '0.9', '0.8', '0.7'):                 # el valor de blanco que tenga
            nuevo = nuevo.replace(', %s][' % v, ', %s][' % BLANCO)
            nuevo = nuevo.replace("(%s if parent().par.Baselogotinta.eval() == 'blanco'" % v,
                                  "(%s if parent().par.Baselogotinta.eval() == 'blanco'" % BLANCO)
        if nuevo != e:
            pr.expr = nuevo
            n += 1
print('[ok] blanco de los efectos =', BLANCO, '·', n, 'expresiones')
