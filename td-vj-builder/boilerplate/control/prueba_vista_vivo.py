# prueba_vista_vivo.py — pone VISUAL y ESCENA en la vista EN VIVO (otra vez = de regreso a PARAMETROS) y dice que se ve.
U = op('/project2/ui_perform')
L = U.op('ui_lib').module
m = U.op('uimod_sliders').module
modo = 'param' if m.vista('VISUAL') == 'vivo' else 'vivo'
for col in ('VISUAL', 'ESCENA'):
    L.elegir('VISTA', '%s:%s' % (col, modo))
vis = sorted(c.name for c in U.children if c.fetch('vista_de', None, search=False) and c.par.display.eval())
print('[prueba_vista_vivo] ->', modo, '·', len(vis), 'piezas visibles ·', [m.txt('VISUAL', i) for i in range(5)])
