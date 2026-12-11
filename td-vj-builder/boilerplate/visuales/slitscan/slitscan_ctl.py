# slitscan_ctl.py — lo propio de SLITSCAN en el control del MIDI Mix (se pega AL FINAL de sinte_ctl.py).
#   1 TIEMPO  Mapa · Profundidad · Escalones · MEZCLA        MUTE = invertir el tiempo · REC = congelar la memoria
#   2 FORMA   Angulo · Torsion · Repetir · ONDA              MUTE = ida y vuelta
#   3 LUZ     La luz corre el tiempo · Centro X · Centro Y
#   4 COLOR   Tono · Saturacion · Tinte por edad · BRILLO
#   5 FUENTE  Detalle del patron · Ciclo · VELOCIDAD         MUTE = camaras / patron propio
COLUMNAS = [['Mapa', 'Profundidad', 'Escalones', 'Mezcla'], ['Angulo', 'Torsion', 'Repetir', 'Onda'],
            ['Luzmap', 'Centrox', 'Centroy', None], ['Tono', 'Croma', 'Tinte', 'Brillo'], ['Detalle', 'Ciclo', None, 'Speed']]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = ['Invertir', 'Espejo', None, None, 'Fuente', None, None, None]
REC = ['Congelar', None, None, None, None, None, None, None]
CURVAS = {}
FABRICA = project.folder + '/visuales/slitscan/presets.json'
PROPIOS = project.folder + '/control/slitscan_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity', 'Fuente', 'Mezcla', 'Congelar'}


def aleatorio():
    aleatorio_rangos()
    b = B().par
    b.Mezcla, b.Brillo = 1.0, 1.0
    b.Congelar.menuIndex = 0
    b.Profundidad = max(b.Profundidad.eval(), 0.4)
    b.Centrox, b.Centroy = round(b.Centrox.eval() * 0.3, 3), round(b.Centroy.eval() * 0.3, 3)
    b.Escalones = 1.0 if random.random() < 0.6 else round(random.uniform(3, 16))
    b.Repetir = round(b.Repetir.eval()) if random.random() < 0.5 else 1.0
    b.Luzmap = b.Luzmap.eval() if random.random() < 0.35 else 0.0
    b.Tinte = b.Tinte.eval() if random.random() < 0.5 else 0.0
    b.Croma = max(b.Croma.eval(), 0.35)
