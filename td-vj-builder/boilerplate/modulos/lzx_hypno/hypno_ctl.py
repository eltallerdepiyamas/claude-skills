# hypno_ctl.py — lo propio del HYPNO en el control del MIDI Mix. hypno.py lo pega AL FINAL de sinte_ctl.py
# (modulos/lzx_sinte): lo de aqui sobrescribe columnas, botones, curvas, presets y aleatorio; lo demas es igual.
#   1 OSC A      Forma · Frecuencia · Giro · GANANCIA                  MUTE = borde duro · REC = resta (A le quita a B)
#   2 OSC B      Forma · Frecuencia · Giro · GANANCIA                  MUTE = borde duro · REC = resta (B le quita a A)
#   3 MODULA     FM B > A · FM A > B · Lados · PLIEGUE                 MUTE = hyper (el feedback mueve la fase)
#   4 MEZCLA     Modo · Balance A / B · Deriva · CONTRASTE             MUTE = invertir
#   5 COLOR      Tono · Tono de B · Ciclo · COLOR (vs luma)            MUTE = invertir paleta
#   6 FEEDBACK   Zoom · Giro · Corrimiento · CANTIDAD                  MUTE = key (nada / luces / tapa) · REC = reset feedback
#   7 FORMA      Espejo · Segmentos · Escalones · BRILLO
#   8 AUDIO      Graves -> frecuencia · Agudos -> giro · Golpe -> destello · AUDIO
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [
    ['Formaa', 'Freca', 'Giroa', 'Gananciaa'], ['Formab', 'Frecb', 'Girob', 'Gananciab'],
    ['Fmab', 'Fmba', 'Lados', 'Foldfinal'], ['Modo', 'Balance', 'Deriva', 'Contraste'],
    ['Tono', 'Tonob', 'Ciclo', 'Colormix'], ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant'],
    ['Espejo', 'Segmentos', 'Escalones', 'Brillo'], ['Audfrec', 'Audgiro', 'Audgolpe', 'Audiocant'],
]
MUTE = ['Duraa', 'Durab', 'Hyper', 'Invertir', 'Invpaleta', 'Fbkeymodo', None, None]
REC = ['Restaa', 'Restab', None, None, None, 'Resetfb', None, None]
# perilla a la mitad = quieto en lo que gira o corre solo; frecuencias y tiempos exponenciales
CURVAS = {'Freca': ('exp', 0.5, 24.0), 'Frecb': ('exp', 0.5, 24.0),
          'Giroa': ('bi', 0.0, 1.0, 2.0), 'Girob': ('bi', 0.0, 1.0, 2.0), 'Deriva': ('bi', 0.0, 1.0, 2.0),
          'Fbzoom': ('bi', 1.0, 0.06, 2.5), 'Fbrot': ('bi', 0.0, 0.05, 2.5),
          'Ciclo': ('exp', 0.25, 4.0), 'Contraste': ('exp', 0.3, 3.0)}
FABRICA = project.folder + '/modulos/lzx_hypno/presets.json'
PROPIOS = project.folder + '/control/hypno_presets.json'
PAGINAS_PRESET = ('Visual', 'Osc', 'Mezcla', 'Bucle')


def aleatorio():
    """Un patch nuevo dentro de rangos que se ven bien (no toca nivel, colores ni audio)."""
    r = random.random
    b = B().par
    b.Formaa.menuIndex = random.randrange(6)
    b.Formab.menuIndex = random.randrange(6)
    b.Freca.val = round(1.0 + 11 * r() ** 2, 2)
    b.Frecb.val = round(1.0 + 11 * r() ** 2, 2)
    b.Giroa.val = round((r() - 0.5) * 0.4, 3)
    b.Girob.val = round((r() - 0.5) * 0.4, 3)
    b.Gananciaa.val = 1.0
    b.Gananciab.val = round(0.4 + 0.6 * r(), 2)
    b.Duraa.val = r() < 0.25
    b.Durab.val = r() < 0.25
    b.Fmab.val = round(r() * 1.2, 2)
    b.Fmba.val = random.choice([0.0, 0.0, round(r() * 0.8, 2)])
    b.Lados.val = random.choice([3, 4, 5, 6, 8])
    b.Hyper.val = False
    b.Restaa.val = False
    b.Restab.val = r() < 0.15
    b.Fbkeymodo.menuIndex = random.choice([0, 0, 0, 1, 2])
    b.Fbkey.val = round(0.3 + 0.3 * r(), 2)
    b.Foldfinal.val = random.choice([0.0, 0.0, round(r() * 0.4, 2)])
    b.Modo.menuIndex = random.choice([0, 0, 1, 2, 3, 4])
    b.Balance.val = round(0.35 + 0.3 * r(), 2)
    b.Deriva.val = round((r() - 0.5) * 0.4, 3)
    b.Contraste.val = round(0.9 + r() * 0.8, 2)
    b.Tono.val = round(r(), 2)
    b.Tonob.val = round(r() * 0.5, 2)
    b.Ciclo.val = round(0.5 + r() * 1.5, 2)
    b.Fbcant.val = random.choice([0.0, 0.0, 0.5, 0.8])
    b.Fbzoom.val = round(1 + (r() - 0.5) * 0.04, 3)
    b.Fbrot.val = round((r() - 0.5) * 0.02, 3)
    b.Espejo.menuIndex = random.choice([0, 0, 0, 1, 3, 4])
    b.Segmentos.val = random.choice([4, 6, 8])
    b.Escalones.val = random.choice([0, 0, 0, 4, 6])
    b.Preset = 'ninguno'
    soltar()
    if hasattr(b, 'Resetfb'):
        b.Resetfb.pulse()
