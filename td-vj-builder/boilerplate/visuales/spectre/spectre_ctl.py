# spectre_ctl.py — lo propio de SPECTRE en el control del MIDI Mix (instrumento ligero: modulos/lzx_sinte/ligero.py lo
# pega AL FINAL de sinte_ctl.py). Mismo orden que COLS de setup.py.
#   1 BARRAS H  Bits · Inclinacion · Logica H con V · CORRE          MUTE = invertir
#   2 BARRAS V  Bits · Inclinacion · CORRE                           MUTE = invertir
#   3 OSCILA    Frec A · Frec B · Pulso · DERIVA                     MUTE = A radial · REC = B diagonal
#   4 FORMA     Tamano · Forma (rombo / circulo / cuadro) · Mosaico  MUTE = forma si / no
#   5 LOGICA    con los osciladores · A con B · VELOCIDAD
#   6 COLOR     Tono · Ciclo · BRILLO                                MUTE = invertir colores
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
COLUMNAS = [['Hbits', 'Hinc', 'Op1', 'Hvel'], ['Vbits', 'Vinc', None, 'Vvel'], ['Freca', 'Frecb', 'Pulso', 'Deriva'],
            ['Tamano', 'Norma', 'Repetir', None], ['Op2', 'Op3', None, 'Speed'], ['Tono', 'Ciclo', None, 'Brillo']]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = ['Invh', 'Invv', 'Aradial', 'Formaon', None, 'Invpal', None, None]
REC = [None, None, 'Bdiag', None, None, None, None, None]
CURVAS = {}
FABRICA = project.folder + '/visuales/spectre/presets.json'
PROPIOS = project.folder + '/control/spectre_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity'}


def aleatorio():
    aleatorio_rangos()
    b = B().par
    for n in ('Hbits', 'Vbits', 'Freca', 'Frecb', 'Repetir'):      # enteros: los pasos se ven limpios
        p = getattr(b, n)
        p.val = round(p.eval())
    b.Hbits = min(b.Hbits.eval(), 5)
    b.Vbits = min(b.Vbits.eval(), 5)
    b.Brillo = 1.0
    b.Speed = 1.0
    for n in ('Hvel', 'Vvel', 'Deriva'):                           # lento: rapido es un parpadeo de barras
        p = getattr(b, n)
        p.val = round(max(-0.15, min(0.15, p.eval())), 3)
    for n in ('Invh', 'Invv', 'Aradial', 'Bdiag', 'Invpal'):
        getattr(b, n).menuIndex = int(random.random() < 0.3)
    b.Formaon.menuIndex = int(random.random() < 0.7)
