# vaciar_fx_sin_builder.py — deja VACIAS las bases de FX (base19-32) que ya no tienen builder en builders/efectos/.
# Por que (2026-12-01): de fabrica solo queda Trama (base18); Howler FX y el pack ISF pasaron a
# builders/efectos_disponibles/ (a la mano, no de fabrica). El .toe los traia construidos: esto los quita.
# Idempotente. Lo corre actualizar_boilerplate.py antes de build_all (asi la UI ya no los ensena).
# Para usar uno disponible en un show: copiar su builder a builders/efectos/ y correr build_all.py.
import glob
F = project.folder
R = op('/project2')
vacias = []
for k in range(19, 33):
    b = R.op('base%d' % k)
    if b is None or glob.glob(F + '/builders/efectos/setup_base%d_*.py' % k):
        continue
    if not [c for c in b.children if c.name != 'out1']:
        continue
    for c in list(b.children):
        if c.valid and c.name != 'out1':
            c.destroy()
    for g in list(b.customPages):
        g.destroy()
    b.allowCooking = False
    for k2 in ('nombre', 'nombre_fijo'):
        b.unstore(k2)
    vacias.append(b.name)
s23 = R.op('switch23')
if s23 is not None and s23.par.index.mode == ParMode.CONSTANT and int(s23.par.index.eval()) >= 2:
    s23.par.index = 0              # el FX al aire era uno de los quitados: sin FX
print('[ok] FX sin builder vaciadas: %s' % (', '.join(vacias) or 'ninguna'))
