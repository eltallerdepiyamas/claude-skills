# rutt_ctl.py — lo propio del RUTT/ETRA en el control del MIDI Mix. rutt.py lo pega AL FINAL de sinte_ctl.py
# (modulos/lzx_sinte): lo de aqui sobrescribe columnas, botones, curvas, presets y aleatorio; lo demas es igual.
#   1 LINEAS    Lineas · Grosor · Suavizado · BRILLO          MUTE = lineas verticales
#   2 RELIEVE   Umbral · Curva · Ruido · RELIEVE              MUTE = invertir relieve
#   3 GIRO      Giro X · Giro Y · Giro Z · ZOOM               MUTE = gira solo · REC = centrar
#   4 CAMARA    Velocidad · Scroll · Perspectiva · 3D (profundidad)
#   5 ENTRADA   Entrada A · Entrada B · Escala · MEZCLA A / B MUTE = espejo
#   6 COLOR     Tono · Ciclo · Color de la imagen · FONDO     MUTE = invertir paleta
#   7 ESTELA    Zoom · Giro · Corrimiento · CANTIDAD          REC = reset estela
#   8 AUDIO     Graves -> relieve · Agudos -> ruido · Golpe -> zoom · AUDIO
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [
    ['Lineas', 'Grosor', 'Suavizado', 'Brillo'], ['Umbral', 'Curva', 'Ruido', 'Relieve'],
    ['Girox', 'Giroy', 'Giroz', 'Zoom'], ['Speed', 'Scroll', 'Perspectiva', 'Profundidad'],
    ['Entradaa', 'Entradab', 'Escalaent', 'Mezclaab'], ['Tono', 'Ciclo', 'Colorimg', 'Fondo'],
    ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant'], ['Audrelieve', 'Audruido', 'Audgolpe', 'Audiocant'],
]
MUTE = ['Vertical', 'Invertir', 'Autogiro', None, 'Espejo', 'Invpaleta', None, None]
REC = [None, None, 'Centrar', None, None, None, 'Resetfb', None]
CURVAS = {'Lineas': ('exp', 10.0, 300.0), 'Grosor': ('exp', 0.5, 6.0), 'Curva': ('exp', 0.3, 3.0),
          'Girox': ('bi', 0.0, 180.0, 1.6), 'Giroy': ('bi', 0.0, 180.0, 1.6), 'Giroz': ('bi', 0.0, 180.0, 1.6),
          'Zoom': ('exp', 0.3, 3.0), 'Scroll': ('bi', 0.0, 1.0, 2.0), 'Escalaent': ('exp', 0.5, 3.0),
          'Ciclo': ('exp', 0.25, 4.0), 'Fbzoom': ('bi', 1.0, 0.06, 2.5), 'Fbrot': ('bi', 0.0, 0.05, 2.5)}
FABRICA = project.folder + '/modulos/lzx_rutt_etra/presets.json'
PROPIOS = project.folder + '/control/rutt_etra_presets.json'
PAGINAS_PRESET = ('Visual', 'Lineas', 'Camara', 'Imagen', 'Estela')
NO_PRESET = NO_PRESET | {'Entradaa', 'Entradab'}       # un preset no cambia de donde viene la imagen


def aleatorio():
    """Un relieve nuevo dentro de rangos que se ven bien (no toca entradas, nivel, colores ni audio)."""
    r = random.random
    b = B().par
    b.Lineas.val = random.choice([40, 60, 90, 120, 160, 220])
    b.Grosor.val = round(1.0 + r() * 2.0, 2)
    b.Suavizado.val = round(r() * 0.5, 2)
    b.Vertical.val = r() < 0.2
    b.Umbral.val = round(r() * 0.4, 2)
    b.Curva.val = round(0.6 + r() * 1.4, 2)
    b.Relieve.val = round(0.3 + r() * 0.9, 2)
    b.Ruido.val = random.choice([0.0, 0.0, 0.0, 0.2])
    b.Girox.val = round(-60 + r() * 60, 1)
    b.Giroy.val = round((r() - 0.5) * 60, 1)
    b.Giroz.val = round((r() - 0.5) * 20, 1)
    b.Perspectiva.val = round(0.2 + r() * 0.5, 2)
    b.Profundidad.val = round(0.3 + r() * 0.7, 2)
    b.Tono.val = round(r(), 2)
    b.Ciclo.val = round(0.5 + r() * 2.0, 2)
    b.Colorimg.val = random.choice([0.0, 0.0, 0.5, 1.0])
    b.Fbcant.val = random.choice([0.0, 0.0, 0.5, 0.8])
    b.Fbzoom.val = round(1 + (r() - 0.5) * 0.03, 3)
    b.Fbrot.val = round((r() - 0.5) * 0.02, 3)
    b.Preset = 'ninguno'
    soltar()
    if hasattr(b, 'Resetfb'):
        b.Resetfb.pulse()


_boton_comun = boton


def boton(nombre):
    if nombre == 'Centrar':                       # de frente: sin giro y "gira solo" de regreso a 0
        b = B().par
        b.Girox.val = b.Giroy.val = b.Giroz.val = 0.0
        m = B().op('mov')
        if m is not None:
            m.par.resetpulse.pulse()
        return
    _boton_comun(nombre)
