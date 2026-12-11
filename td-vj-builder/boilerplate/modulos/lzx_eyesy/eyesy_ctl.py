# eyesy_ctl.py — lo propio del EYESY en el control del MIDI Mix. eyesy.py lo pega AL FINAL de sinte_ctl.py
# (modulos/lzx_sinte): lo de aqui sobrescribe columnas, botones, curvas, presets y aleatorio; lo demas es igual.
#   1 ONDA         Modo · Amplitud · Posicion · GROSOR                 MUTE = espejo
#   2 DETALLE      Puntos · Sombra · Bolita · GANANCIA (audio)
#   3 COLOR        Tono · Ciclo · Fondo · COLOR (vs blanco)            MUTE = invertir paleta
#   4 ESTELA       Zoom · Giro · Reticula · ESTELA                     REC = borrar la estela
#   5 MOVIMIENTO   Ventana · Onda propia · Golpe · VELOCIDAD
#   6 FIGURAS      Cantidad · Tamano · Cambio solo · RELLENO           MUTE = forma (circulo / triangulo / cuadro)
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [['Modo', 'Amplitud', 'Posicion', 'Grosor'], ['Puntos', 'Sombra', 'Punto', 'Ganancia'],
            ['Tono', 'Ciclo', 'Fondo', 'Colormix'], ['Estzoom', 'Estgiro', 'Reticula', 'Estela'],
            ['Ventana', 'Ondapropia', 'Golpe', 'Speed'], ['Cantidad', 'Tamano', 'Cambio', 'Relleno']]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = ['Espejo', None, 'Invpaleta', None, None, 'Forma', None, None]
REC = [None, None, None, 'Resetfb', None, None, None, None]
CURVAS = {'Estzoom': ('bi', 1.0, 0.06, 2.5), 'Estgiro': ('bi', 0.0, 0.05, 2.5),
          'Grosor': ('exp', 1.0, 40.0), 'Ventana': ('exp', 0.02, 1.0)}
FABRICA = project.folder + '/modulos/lzx_eyesy/presets.json'
PROPIOS = project.folder + '/control/eyesy_presets.json'
PAGINAS_PRESET = ('Visual', 'Eyesy')
NO_PRESET = NO_PRESET | {'Intensity', 'Ganancia'}        # un preset no cambia el nivel ni la ganancia del audio


def aleatorio():
    """Un patch nuevo dentro de rangos que se ven bien (no toca nivel, ganancia ni colores)."""
    r = random.random
    b = B().par
    b.Modo.menuIndex = random.randrange(21)
    b.Cantidad.val = random.choice([4, 6, 8, 12, 16, 24])
    b.Tamano.val = round(0.2 + r() * 0.6, 2)
    b.Cambio.val = random.choice([0.0, 0.3, 0.8])
    b.Relleno.val = random.choice([0.0, 0.0, 1.0])
    b.Forma.menuIndex = random.randrange(3)
    b.Amplitud.val = round(0.6 + r() * 0.9, 2)
    b.Posicion.val = round(0.3 + r() * 0.4, 2)
    b.Grosor.val = random.choice([2, 4, 6, 10, 16])
    b.Espejo.val = r() < 0.3
    b.Puntos.val = random.choice([16, 24, 32, 50, 80])
    b.Sombra.val = random.choice([0.0, 0.0, 0.4])
    b.Punto.val = random.choice([0, 6, 10])
    b.Tono.val = round(r(), 2)
    b.Ciclo.val = round(r() * 2, 2)
    b.Fondo.val = random.choice([0.0, 0.0, 0.3])
    b.Colormix.val = 1.0
    b.Estela.val = random.choice([0.0, 0.0, 0.8, 0.92])
    b.Estzoom.val = round(1 + (r() - 0.5) * 0.04, 3)
    b.Estgiro.val = round((r() - 0.5) * 0.02, 3)
    b.Reticula.val = random.choice([0.0, 0.0, 0.4])
    b.Ventana.val = round(0.1 + r() * 0.4, 2)
    b.Preset = 'ninguno'
    soltar()
    if hasattr(b, 'Resetfb'):
        b.Resetfb.pulse()
