# videomancer_ctl.py — lo propio del VIDEOMANCER en el control del MIDI Mix (instrumento ligero: modulos/lzx_sinte/ligero.py
# lo pega AL FINAL de sinte_ctl.py). Mismo orden que COLS de setup.py.
#   1 PROGRAMA  Programa · Perilla 1 · Perilla 2 · MEZCLA      MUTE = switch 1 (modo) · REC = switch 2
#   2 AJUSTE    Perilla 3 · 4 · 5 · PERILLA 6                  MUTE = switch 3 · REC = switch 4
#   3 COLOR     Tono · Tinte / Saturacion · Ciclo              MUTE = switch 5
#   4 FUENTE    Patron (forma) · Detalle · VELOCIDAD           MUTE = fuente (patron / camaras / las dos)
#   MASTER = Nivel · BANK < > = preset · SOLO = aleatorio
# Que hace cada perilla y switch en cada programa (0-5: Sabattier, Stic, Glorious, Elastica, Isotherm, Scramble):
#   P1 solarizado · tamano · desfase · frec H · escalones · corte        S1 curva S/W · stack/cuadros · 3/1 tiras · onda x4 · mapa x4 · azar/sierra
#   P2 linea · umbral · contraste · amp H · isotermas · banda            S2 negativo · rejilla · sombras · V-warp · invertir · inv todo
#   P3 ancho · paso · tira 1 · cross · ancho · decodifica                S3 doble · parpadeo · b y n · borde negro · HUD · deriva
#   P4 umbral · lineas · tira 3 · frec V · contraste · semilla           S4 metal · - · destenida · - · - · doble
#   P5 color solar · brillo · sangrado · amp V · brillo · negativo       S5 - · - · negativo · - · - · -
#   P6 - · - · grano · - · suave · jitter
# Programas 6-10 (2026-12-10): la misma tabla esta en DIN de setup.py y en los comentarios de videomancer.glsl.
#   6 V-HOLD    barra · alto · jello · colapso · croma tarde · nieve         S tear · estirar · rodar
#   7 DECAY     bits 1 · 2 · 3 · bloque · quemar · ritmo                     S operador x4 · por lineas · cruzar canales · rebanar a 45 · lineas alternas
#   8 GRABADO   paso · tinta · relieve · angulo · contraste · bordes         S trama x4 · invertir
#   9 PARALLAX  profundidad · foco · vaiven · camara · separacion · capas    S oscuro al frente · vertical · cruzar canales
#   10 STIPPLE  punto · niveles · angulo · contraste · contorno · suave      S relleno x3 · negativo
COLUMNAS = [['Programa', 'Perilla1', 'Perilla2', 'Mezcla'], ['Perilla3', 'Perilla4', 'Perilla5', 'Perilla6'],
            ['Tono', 'Croma', 'Ciclo', None], ['Patron', 'Detalle', None, 'Speed']]
COLUMNAS += [[None, None, None, None]] * (8 - len(COLUMNAS))
MUTE = ['Switch1', 'Switch3', 'Switch5', 'Fuente', None, None, None, None]
REC = ['Switch2', 'Switch4', None, None, None, None, None, None]
CURVAS = {}
FABRICA = project.folder + '/visuales/videomancer/presets.json'
PROPIOS = project.folder + '/control/videomancer_presets.json'
PAGINAS_PRESET = ('Visual',)
NO_PRESET = NO_PRESET | {'Intensity', 'Fuente', 'Mezcla'}     # un preset no cambia la fuente (camaras / patron)
MODOS = [2, 2, 2, 4, 4, 2, 2, 4, 4, 2, 3]     # cuantas opciones tiene el switch 1 en cada programa
PARPADEO = 1                          # programa donde el switch 3 es un estrobo de 20 Hz (Stic)

_ciclar_base = _ciclar


def _ciclar(nombre):
    """Switch 1 da la vuelta en las opciones que el programa tiene (2 o 4), no en las 4 del menu."""
    if nombre == 'Switch1':
        p = B().par.Switch1
        p.menuIndex = (p.menuIndex + 1) % MODOS[B().par.Programa.menuIndex]
        return
    _ciclar_base(nombre)


def _visto():
    B().store('vm_programa', B().par.Programa.menuIndex)


def al_cambiar(nombre):
    """Al girar a otro PROGRAMA los 5 switches se apagan: lo que era DOBLE en Sabattier es el PARPADEO (estrobo) de Stic.
    Un preset o el aleatorio ponen sus switches y avisan con _visto(), asi que aqui no se les borran."""
    if nombre != 'Programa':
        return
    b = B()
    if b.fetch('vm_programa', -1, search=False) == b.par.Programa.menuIndex:
        return
    for i in range(1, 6):
        getattr(b.par, 'Switch%d' % i).menuIndex = 0
    _visto()


_cargar_base = cargar


def cargar(clave):
    _cargar_base(clave)
    _visto()


def aleatorio():
    """Patch nuevo: tambien cambia de PROGRAMA y de patron (antes cada procesador daba vueltas sobre la misma imagen)."""
    aleatorio_rangos()
    b = B().par
    g = b.Programa.menuIndex
    b.Mezcla = 1.0
    b.Switch1.menuIndex = random.randrange(MODOS[g])
    for i in (2, 3, 4, 5):
        getattr(b, 'Switch%d' % i).menuIndex = int(random.random() < 0.25)
    if g == PARPADEO:
        b.Switch3.menuIndex = 0                     # el aleatorio nunca prende el estrobo
        b.Perilla4 = min(b.Perilla4.eval(), 0.5)    # lineas de barrido
        b.Perilla5 = max(b.Perilla5.eval(), 0.4)    # brillo
    if g == 5:
        b.Perilla3 = min(b.Perilla3.eval(), 0.4)    # decodificar: si sube mucho ya no hay corte
    if g == 6:
        b.Switch3.menuIndex = 1                     # V-Hold: que ruede (quieta en el centro no se ve nada)
        b.Perilla2 = min(b.Perilla2.eval(), 0.6)
    if g == 7:
        b.Perilla6 = min(b.Perilla6.eval(), 0.45)   # Decay: ritmo tranquilo (rapido es un parpadeo de bloques)
        b.Perilla5 = min(b.Perilla5.eval(), 0.5)
    if g == 9:
        b.Perilla3 = max(b.Perilla3.eval(), 0.4)    # Parallax: con vaiven (sin el, camara quieta = imagen igual)
    b.Croma = max(b.Croma.eval(), 0.4)
    _visto()
