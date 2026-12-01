# costo del panel por shader. Tiempo de cocinado (ms por cuadro) de las piezas pgl_* y del panel viejo.
U = op('/project2/ui_perform')
tot_cpu = tot_gpu = 0.0
for o in sorted(U.findChildren(name='pgl_*', depth=1), key=lambda o: o.name):
    c = getattr(o, 'cpuCookTime', 0.0) or 0.0
    g = getattr(o, 'gpuCookTime', 0.0) or 0.0
    tot_cpu += c
    tot_gpu += g
    if c > 0.01 or g > 0.01:
        print('%-22s cpu %.3f ms · gpu %.3f ms' % (o.name, c, g))
print('TOTAL pgl: cpu %.3f ms · gpu %.3f ms por cuadro' % (tot_cpu, tot_gpu))
v = U.op('par_visual')
print('panel viejo par_visual: cpu %.3f ms (escondido=%s)' % (getattr(v, 'cpuCookTime', 0.0), not v.par.display.eval()))
print('fps ahora %.1f · cuadro total %.2f ms' % (1.0 / max(absTime.stepSeconds, 1e-3), absTime.stepSeconds * 1000))
