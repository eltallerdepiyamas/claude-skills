# prueba_fxg_vista.py — FX GLOBALES: primera vez = abre la pestana (tarjetas); segunda = Ajustes de CIRCUIT B.
# (pantalla completa); tercera = regresa con "< FX GLOBALES". Dice que se ve.
U = op('/project2/ui_perform')
L = U.op('ui_lib').module
paso = U.fetch('_prueba_fxg', 0, search=False)
if paso == 0:
    L.elegir('TAB', 'show:fxg')
elif paso == 1:
    L.elegir('FXGAJUSTES', 'cb')
else:
    L.elegir('FXGVISTA', 'lista')
U.store('_prueba_fxg', (paso + 1) % 3)
vis = sorted(c.name for c in U.children if 'tab_show_fxg' in c.tags and c.par.display.eval())
print('[prueba_fxg_vista] paso', paso, '· vista', U.fetch('fxg_vista', '?', search=False), '·', len(vis), 'piezas:', ', '.join(vis[:12]))
