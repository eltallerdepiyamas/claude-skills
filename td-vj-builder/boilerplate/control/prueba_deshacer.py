# prueba_deshacer.py — mueve Tono del visual al aire como un arrastre (3 cambios seguidos), luego Ctrl+Z y Ctrl+Y.
U = op('/project2/ui_perform')
m = U.op('uimod_deshacer').module
o = U.op('ui_lib').module.activo('VISUAL')
LOG = project.folder + '/control/armar_log.txt'


def log(t):
    print(t)
    open(LOG, 'a', encoding='utf-8').write(t + '\n')


def paso(i):
    if i == 0:
        open(LOG, 'w', encoding='utf-8').close()
        paso.antes = o.par.Tono.eval()
        o.par.Tono = 0.2
    elif i in (1, 2):
        o.par.Tono = 0.2 + 0.2 * i            # 0.4, 0.6: mismo arrastre
    elif i == 3:
        log('arrastre %.2f -> %.2f · boton: %s' % (paso.antes, o.par.Tono.eval(), m.texto()))
        m.deshacer()
    elif i == 4:
        log('Ctrl+Z -> %.2f %s' % (o.par.Tono.eval(), '[ok]' if abs(o.par.Tono.eval() - paso.antes) < 1e-6 else '[X]'))
        m.rehacer()
    elif i == 5:
        log('Ctrl+Y -> %.2f %s' % (o.par.Tono.eval(), '[ok]' if abs(o.par.Tono.eval() - 0.6) < 1e-6 else '[X]'))
        m.deshacer()
    elif i == 6:
        log('fin: Tono %.2f (como estaba)' % o.par.Tono.eval())
        return
    run('args[0](args[1])', paso, i + 1, delayFrames=5)


paso(0)
