# smoothlife_ctl.py — lo propio de SMOOTHLIFE en el control del MIDI Mix (se pega AL FINAL de sinte_ctl.py).
#   1 VIDA     Nacer · Aguante · Tamano · VELOCIDAD        REC = SEMBRAR (manchas nuevas)
#   2 SIEMBRA  Lluvia · Camara · Filo
#   3 COLOR    Tono · Ciclo · Borde · ESTELA
#   4 LUZ      Relieve
COLUMNAS = [['Nacer', 'Morir', 'Radio', 'Speed'], ['Lluvia', 'Camara', 'Filo', None], ['Tono', 'Ciclo', 'Borde', 'Estela'],
            ['Relieve', None, None, None]]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = [None] * 8
REC = ['Resetfb', None, None, None, None, None, None, None]
CURVAS = {}
FABRICA = project.folder + '/visuales/smoothlife/presets.json'
PROPIOS = project.folder + '/control/smoothlife_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity', 'Camara'}


def aleatorio():
    aleatorio_rangos()
    b = B().par
    b.Nacer = round(random.uniform(0.35, 0.65), 3)      # fuera de aqui se muere todo o se llena todo
    b.Morir = round(random.uniform(0.35, 0.7), 3)
    b.Filo = round(random.uniform(0.3, 0.7), 3)
    b.Lluvia = round(random.uniform(0.1, 0.4), 3)
    b.Speed = round(random.uniform(0.6, 1.6), 3)
    b.Resetfb.pulse()
