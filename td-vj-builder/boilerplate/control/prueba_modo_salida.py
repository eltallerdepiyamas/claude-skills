# prueba_modo_salida.py — pasa la SALIDA por TABLEROS -> SLICES -> UNA PANTALLA y dice que sale y que ensena el panel.
# Resultado en control/armar_log.txt. Termina en UNA PANTALLA.
U = op('/project2/ui_perform')
LOG = project.folder + '/control/armar_log.txt'
PASOS = ['tableros', 'slices', 'espera', 'espera', 'pantalla']


def estado(m):
    s = U.op('uimod_salida').module
    led = op('/project1/led')
    ent = [i.name for i in led.op('fuente_led').inputs]
    pc = U.op('par_show_led')
    o = pc.par.op.eval()
    return '%s -> modo %s | fuente_led <- %s | panel %s [%s] %s | OUTPUT "%s" | slices %s' % (
        m, s.modo(), ent[:1], o.path if o else None, pc.par.pagescope.eval(), pc.par.parscope.eval()[:45],
        s.texto_led(), op('/project1/slices') is not None)


def anota(m):
    try:
        t = estado(m)
    except Exception as e:
        t = '%s -> ERROR %s' % (m, e)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(t + chr(10))


def paso(i):
    if i > 0 and PASOS[i - 1] != 'espera':
        anota(PASOS[i - 1])
    if i >= len(PASOS):
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write('== fin' + chr(10))
        return
    if PASOS[i] != 'espera':
        U.op('ui_lib').module.elegir('SALMODO', PASOS[i])
    run('args[0](args[1])', paso, i + 1, delayFrames=40)


open(LOG, 'w', encoding='utf-8').close()
paso(0)
