# lzx_waaaves/ui.py — la vista MIDI MIX de la columna VISUAL es la misma para todos los instrumentos: la arma
# modulos/lzx_sinte/ui.py (busca todas las bases con sinte_ctl: MAINBOW, RUTT/ETRA, WAAAVES). Idempotente.
exec(open(project.folder + '/modulos/lzx_sinte/ui.py', encoding='utf-8').read(), dict(globals()))
