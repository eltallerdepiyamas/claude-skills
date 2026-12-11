# howler_ctl.py — lo propio de HOWLER en el control del MIDI Mix (instrumento ligero: modulos/lzx_sinte/ligero.py lo
# pega AL FINAL de sinte_ctl.py). Mismo orden que COLS de setup.py. Lo demas del MIDI Mix no hace nada aqui.
#   1 WARP   Frecuencia · Fase · Profundidad · RETENCION (feedback)    REC = reset feedback
#   2 SEED   Bandas · Entrada (ancho de la seed) · Tono · VELOCIDAD
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [['Warpfreq', 'Warpphase', 'Warp', 'Decay'], ['Bandas', 'Seedinject', 'Tono', 'Speed']]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = [None] * 8
REC = ['Resetfb', None, None, None, None, None, None, None]
CURVAS = {'Warpfreq': ('exp', 0.5, 20.0), 'Seedinject': ('exp', 0.04, 0.6)}
FABRICA = project.folder + '/visuales/howler/presets.json'
PROPIOS = project.folder + '/control/howler_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity'}        # un preset no cambia el nivel
aleatorio = aleatorio_rangos
