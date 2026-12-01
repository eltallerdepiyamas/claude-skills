# slices_acabado — lo que se le agrego a /project1/slices en sitio (Corona Capital, 2026-11-21) y que los otros
# instaladores no traen. Corre en orden, despues de led_slices, ledfx_* y auto_capa (re-instalar uno de ellos lo borra:
# volver a instalar este modulo). Cada paso es idempotente.
#   solido_logo       logo encima del color solido de SOLO EFECTOS (Baselogo / Baselogotinta / Baselogotam)
#   fundido_fx 1-3    fundido de entrada / salida de TODOS los efectos (fade_lib, Fadeseg)
#   fx_intensidad_global  Fxint: intensidad de todos los efectos (pagina Efectos)
#   blanco_fx_70      la tinta "blanco" de los efectos al 70 % (fisicamente muy brillante)
#   techo_blancos     comprime lo brillante al final de la salida (Techo / Techorodilla)
import os
_d = project.folder + '/modulos/slices_acabado/'
for _f in ('solido_logo.py', 'fundido_fx.py', 'fundido_fx2.py', 'fundido_fx3.py', 'fx_intensidad_global.py',
           'blanco_fx_70.py', 'techo_blancos.py'):
    print('  ·', _f)
    exec(compile(open(_d + _f, encoding='utf-8').read(), _d + _f, 'exec'), dict(globals(), QUITAR=False, REGRESAR=False))
