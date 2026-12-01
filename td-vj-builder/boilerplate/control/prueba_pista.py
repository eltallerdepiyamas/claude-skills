# prueba_pista.py — prueba de LA PISTA con el setlist: pone 3 marcas (0:05, 0:25, 0:45) en las canciones 1-3,
# brinca la pista a 0:30 (el setlist debe pasar solo a la 2) y elige la cancion 3 (la pista debe ir a 0:45).
# Resultado en el Textport y en control/armar_log.txt. Al final borra las marcas de prueba y regresa a la cancion 1.
S = op('/project2/show')
M = S.op('audio_pista').module
LOG = project.folder + '/control/armar_log.txt'
r = []


def _log(t):
    print(t)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(t + '\n')


def paso(i):
    try:
        _paso(i)
    except Exception:
        import traceback
        _log('[X] paso %d: %s' % (i, traceback.format_exc()))
        return
    if i < 9:
        run('args[0](args[1])', paso, i + 1, delayFrames=20)


def _paso(i):
    if i == 0:
        open(LOG, 'w', encoding='utf-8').close()
        S.par.Pistasetlist = False          # sin seguir mientras se ponen las marcas
        S.par.Cancion = 1; M.ir(5)
    elif i in (1, 3, 5):
        M.marcar()
        _log('marca %d en %s' % (S.par.Cancion.eval(), M.mmss(M.pos())))
        if i < 5:
            S.par.Cancion = S.par.Cancion.eval() + 1
            M.ir({1: 25, 3: 45}[i])
    elif i in (2, 4):
        pass
    elif i == 6:
        S.par.Pistasetlist = True
        S.par.Cancion = 1                   # lleva la pista a 0:05 (su marca) ...
        run("op('/project2/show/audio_pista').module.ir(30)", delayFrames=4)    # ... y luego a 0:30 a mano
    elif i == 7:
        ok = S.par.Cancion.eval() == 2
        _log('pista en %s -> cancion %d %s' % (M.mmss(M.pos()), S.par.Cancion.eval(), '[ok]' if ok else '[X] esperaba 2'))
        S.par.Cancion = 3
    elif i == 8:
        p = M.pos()
        _log('cancion 3 -> pista en %s %s' % (M.mmss(p), '[ok]' if 44 <= p <= 48 else '[X] esperaba 0:45'))
        _log('marcas: %s' % [(M.mmss(s), n) for s, n, _ in M.marcas()])


paso(0)
