# prueba_fxcam.py — pone un FX de camara al aire (o lo quita) y dice que muestra la pastilla FX CAMARA.
# Uso: correr una vez = prende el FX 1 (base18) y abre la pestana FX con el toque; otra vez = regresa a Sin FX.
sw = op('/project2/switch23')
L = op('/project2/ui_perform/ui_lib').module
idx = int(sw.par.index.eval())
if idx == 0:
    sw.par.index = 1
    L.elegir('TAB', 'media:fx')       # lo mismo que tocar la pastilla
    accion = 'FX al aire (switch23 = 1), toque -> pestana FX'
else:
    sw.par.index = 0
    L.elegir('TAB', 'media:escena')
    accion = 'Sin FX (switch23 = 0), regreso a pestana ESCENA'
U = op('/project2/ui_perform')
vis = [c.name for c in U.findChildren(tags=['tab_media_fx'], depth=1) if c.par.display.eval()]
print('[prueba_fxcam]', accion)
print('   pastilla:', L.fxcam_txt())
print('   paneles FX visibles:', len(vis))
