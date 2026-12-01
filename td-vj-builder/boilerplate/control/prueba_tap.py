# prueba_tap.py — TAP TEMPO: 4 toques (un compas) cada 0.5 s (= 120 BPM) en el boton de BPM de EN VIVO, luego AUTO.
U = op('/project2/ui_perform')
L = U.op('ui_lib').module
S = op('/project2/show')


def toque(i):
    if i < 4:
        L.elegir('TAP', '')
        print('[prueba_tap] toque %d -> %s' % (i + 1, U.op('btn_envivo_bpm').par.text.eval()))
        run('args[0](args[1])', toque, i + 1, delayMilliSeconds=500)
    elif i == 4:
        print('[prueba_tap] manual =', S.par.Tempomanual.eval(), '· auto =', S.par.Tempoauto.eval(),
              '[ok]' if abs(S.par.Tempomanual.eval() - 120) < 3 and not S.par.Tempoauto.eval() else '[X]')
        run('args[0](args[1])', toque, 5, delayMilliSeconds=500)
    else:
        L.elegir('TAPAUTO', '')
        print('[prueba_tap] AUTO -> auto =', S.par.Tempoauto.eval(), '·', U.op('btn_envivo_bpm').par.text.eval())


toque(0)
