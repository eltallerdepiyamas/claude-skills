# prueba_golpe.py — prende CCTV AL GOLPE, mide 2 s la envolvente del kick y el nivel del CCTV en la mezcla, y lo apaga.
C = op('/project1/blend_vis_esc')
LOG = project.folder + '/control/armar_log.txt'
open(LOG, 'w', encoding='utf-8').close()
C.par.Golpecctv = True
arriba_cctv = C.par.Arriba.eval() == 'escena'
x = C.op('mez_x1') if arriba_cctv else C.op('mez_x2')      # el cruce que usa el nivel del CCTV
muestras = []


def medir(i):
    muestras.append((round(C.op('golpe_env')['env'].eval(), 2), round(x.par.cross.eval(), 2)))
    if i < 60:
        run('args[0](args[1])', medir, i + 1, delayFrames=1)
        return
    C.par.Golpecctv = False
    envs = [m[0] for m in muestras]
    golpes = sum(1 for a, b in zip(envs, envs[1:]) if b - a > 0.5)
    t = ('CCTV AL GOLPE · lag2 %.3f s · envolvente min %.2f max %.2f · %d golpes en 2 s · nivel CCTV min %.2f max %.2f\n%s\napagado -> nivel %.2f'
         % (C.op('golpe_env').par.lag2.eval(), min(envs), max(envs), golpes, min(m[1] for m in muestras),
            max(m[1] for m in muestras), muestras[::4], x.par.cross.eval()))
    print(t)
    open(LOG, 'a', encoding='utf-8').write(t + '\n== fin\n')


medir(0)
