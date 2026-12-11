# waaaves_ctl.py — lo propio del WAAAVES en el control del MIDI Mix. waaaves.py lo pega AL FINAL de sinte_ctl.py
# (modulos/lzx_sinte): lo de aqui sobrescribe columnas, botones, curvas, presets y aleatorio; lo demas es igual.
#   1 FUENTE    Entrada A · Entrada B · Como se mezclan · MEZCLA A / B   MUTE = cambiar A / B
#   2 KEY       Umbral · Suavidad · Desenfoque · CUANTO ENTRA            MUTE = invertir key
#   3 BUCLE     Zoom · Giro · Centro · FEEDBACK                          MUTE = congelar · REC = reset
#   4 MOVER     Desplazar X · Desplazar Y · Delay · ECO
#   5 COLOR     Tono por vuelta · Imagen / paleta · Aberracion · NEGATIVO MUTE = invertir paleta
#   6 WARP      Ondas: velocidad · Ondas: frecuencia · Vortice · WARP
#   7 ESPEJO    Espejo · Segmentos · Pixelar · SANGRADO
#   8 AUDIO     Graves -> zoom · Agudos -> giro · Golpe -> negativo · AUDIO
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [
    ['Entradaa', 'Entradab', 'Modomezcla', 'Mezclaab'], ['Umbral', 'Suavidad', 'Desenfoque', 'Keycant'],
    ['Zoom', 'Giro', 'Centrox', 'Fbcant'], ['Desplazx', 'Desplazy', 'Delay', 'Eco'],
    ['Tonovuelta', 'Paletamix', 'Aberracion', 'Negativo'], ['Ondasvel', 'Ondasfrec', 'Vortice', 'Warpcant'],
    ['Espejo', 'Segmentos', 'Pixelar', 'Sangrado'], ['Audzoom', 'Audgiro', 'Audgolpe', 'Audiocant'],
]
MUTE = ['Cambiarab', 'Invkey', 'Congelar', None, 'Invpaleta', None, None, None]
REC = [None, None, 'Resetfb', None, None, None, None, None]
# perilla a la mitad = quieto en todo lo que se mueve por vuelta (fino cerca del centro, lo fuerte al final)
CURVAS = {'Zoom': ('bi', 1.0, 0.08, 2.0), 'Giro': ('bi', 0.0, 0.1, 2.0), 'Centrox': ('bi', 0.0, 0.5, 1.5),
          'Desplazx': ('bi', 0.0, 1.0, 2.0), 'Desplazy': ('bi', 0.0, 1.0, 2.0), 'Tonovuelta': ('bi', 0.0, 1.0, 2.0),
          'Ondasvel': ('bi', 0.0, 1.0, 2.0), 'Vortice': ('bi', 0.0, 1.0, 1.6), 'Ondasfrec': ('exp', 0.5, 12.0),
          'Suavidad': ('exp', 0.003, 0.5)}
FABRICA = project.folder + '/modulos/lzx_waaaves/presets.json'
PROPIOS = project.folder + '/control/waaaves_presets.json'
PAGINAS_PRESET = ('Visual', 'Fuente', 'Bucle', 'Color', 'Forma')
NO_PRESET = NO_PRESET | {'Entradaa', 'Entradab'}       # un preset no cambia de donde viene la imagen


def aleatorio():
    """Un bucle nuevo dentro de rangos que se ven bien (no toca entradas, nivel, colores ni audio)."""
    r = random.random
    b = B().par
    b.Modomezcla.menuIndex = random.choice([0, 0, 1, 3])
    b.Umbral.val = round(0.15 + r() * 0.5, 2)
    b.Suavidad.val = round(0.03 + r() * 0.2, 2)
    b.Zoom.val = round(1.0 + (r() - 0.35) * 0.08, 3)
    b.Giro.val = round((r() - 0.5) * 0.06, 3)
    b.Centrox.val = 0.0
    b.Fbcant.val = round(0.82 + r() * 0.14, 2)
    b.Desplazx.val = random.choice([0.0, 0.0, round((r() - 0.5) * 0.6, 2)])
    b.Desplazy.val = random.choice([0.0, 0.0, round((r() - 0.5) * 0.6, 2)])
    b.Eco.val = random.choice([0.0, 0.0, 0.4])
    b.Delay.val = random.choice([4, 8, 15, 24])
    b.Tonovuelta.val = round((r() - 0.5) * 0.6, 2)
    b.Paletamix.val = round(r(), 2)
    b.Aberracion.val = random.choice([0.0, 0.0, 0.3])
    b.Negativo.val = 0.0
    b.Warpcant.val = random.choice([0.0, 0.0, 0.3, 0.6])
    b.Ondasfrec.val = round(1.0 + r() * 6.0, 1)
    b.Vortice.val = random.choice([0.0, 0.0, round((r() - 0.5) * 1.0, 2)])
    b.Espejo.menuIndex = random.choice([0, 0, 0, 1, 3, 4])
    b.Segmentos.val = random.choice([4, 6, 8])
    b.Pixelar.val = random.choice([0.0, 0.0, 0.0, 0.4])
    b.Sangrado.val = round(r() * 0.5, 2)
    b.Preset = 'ninguno'
    soltar()
    if hasattr(b, 'Resetfb'):
        b.Resetfb.pulse()
