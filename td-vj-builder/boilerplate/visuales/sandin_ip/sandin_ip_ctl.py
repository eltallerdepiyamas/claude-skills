# sandin_ip_ctl.py — lo propio de SANDIN IP en el control del MIDI Mix (instrumento ligero: modulos/lzx_sinte/ligero.py lo
# pega AL FINAL de sinte_ctl.py). Mismo orden que COLS de setup.py. Lo demas del MIDI Mix no hace nada aqui.
#   1 CAMPO       Fold · Warp · Giro · VELOCIDAD
#   2 COLORIZER   Bandas · Suavidad · Tono
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [['Fold', 'Warp', 'Rotspeed', 'Speed'], ['Bandas', 'Softness', 'Tono', None]]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = [None] * 8
REC = [None] * 8
CURVAS = {'Rotspeed': ('bi', 0.0, 1.0, 2.0), 'Softness': ('exp', 0.005, 0.2)}
FABRICA = project.folder + '/visuales/sandin_ip/presets.json'
PROPIOS = project.folder + '/control/sandin_ip_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity'}        # un preset no cambia el nivel
aleatorio = aleatorio_rangos
