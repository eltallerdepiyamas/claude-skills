# prueba_al_abrir.py — desacomoda a proposito (Reaccion 2, MASTER 50 %, FX de camara al aire), simula abrir el .toe
# (aplicar() de /project2/show/al_abrir) y dice si todo regreso. No hace falta cerrar TD.
S = op('/project2/show')
S.par.Reaccion = 2
S.par.Master = 0.5
op('/project2/switch23').par.index = 1
antes = (S.par.Reaccion.eval(), S.par.Master.eval(), op('/project2/switch23').par.index.eval())
hechos, faltan = op('/project2/show/al_abrir').module.aplicar()
despues = (S.par.Reaccion.eval(), S.par.Master.eval(), op('/project2/switch23').par.index.eval())
print('[prueba_al_abrir] antes Reaccion/Master/FXcam =', antes, '-> despues', despues,
      '[ok]' if despues == (1, 1, 0) else '[X]')
