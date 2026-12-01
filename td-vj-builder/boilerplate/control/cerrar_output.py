# cerrar_output.py — CIERRA las ventanas de salida (pantalla y slices) y desarma ambas. Para cuando algo manda negro.
S = op('/project1/slices')
L = op('/project1/led')
if S is not None and getattr(S.par, 'Cerrarslices', None) is not None:
    S.par.Cerrarslices.pulse()
if L is not None:
    L.par.Ledarmada = False
for w in ('/salida_led', '/salida_slices'):
    o = op(w)
    if o is not None and o.isOpen:
        o.par.winclose.pulse()
run("print('[cerrar_output] salida_led abierta:', op('/salida_led') is not None and op('/salida_led').isOpen, '· salida_slices abierta:', op('/salida_slices') is not None and op('/salida_slices').isOpen)", delayFrames=5)
print('[cerrar_output] cerrando OUTPUT (pantalla y slices)')
