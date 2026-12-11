# setup.py del paquete visuales/videomancer (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_videomancer.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] videomancer: corre builders/visuales/setup_baseN_videomancer.py, no este setup.py (falta BASE)')
# VIDEOMANCER: una caja, once programas (Sabattier, Stic, Glorious, Elastica, Isotherm, Scramble, V-Hold, Decay, Grabado,
# Parallax, Stipple). Como el aparato de LZX:
# 6 perillas + 5 switches que cambian de oficio con el programa; el mapa del MIDI Mix dice que hace cada uno ahora.
# Procesa las CAMARAS del rig (si el show tiene) o su patron propio (5 formas). 2026-12-10: antes eran seis pads sueltos.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())

PROGRAMAS = ['Sabattier (solarizado)', 'Stic (cuadros de consola)', 'Glorious (tres tiras)', 'Elastica (lineas corridas)',
             'Isotherm (camara termica)', 'Scramble (tele codificada)', 'V-Hold (barra rodando)', 'Decay (bits rotos)',
             'Grabado (trama)', 'Parallax (profundidad)', 'Stipple (pop art)']
NOSI = ['No', 'Si']
CONFIG = dict(
    base=BASE,
    shader='visuales/videomancer/videomancer.glsl',
    source=fuente_camaras(),                    # las camaras del rig -> sTD2DInputs[0]
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5, 1.0),     # S1 nivel
        ('Speed',     'u_speed',     0.0, 3.0, 1.0),     # S2 velocidad
        ('Perilla1',  'u_p1',        0.0, 1.0, 0.65),    # S3 la perilla principal del programa
        ('Tono',      'u_tono',      0.0, 1.0, 0.0),     # S4 tono de la paleta
        ('Perilla2',  'u_p2',        0.0, 1.0, 0.4),     # S5 firma: la segunda perilla del programa
    ],
    signature_extras=[
        ('Programa', 'u_programa', 'menu', PROGRAMAS, 0, 'Programa'),
        ('Perilla3', 'u_p3', 0.0, 1.0, 0.3, 'Perilla 3'),
        ('Perilla4', 'u_p4', 0.0, 1.0, 0.15, 'Perilla 4'),
        ('Perilla5', 'u_p5', 0.0, 1.0, 0.5, 'Perilla 5'),
        ('Perilla6', 'u_p6', 0.0, 1.0, 0.2, 'Perilla 6'),
        ('Switch1',  'u_s1', 'menu', ['Modo 1', 'Modo 2', 'Modo 3', 'Modo 4'], 0, 'Switch 1 (modo)'),
        ('Switch2',  'u_s2', 'menu', NOSI, 0, 'Switch 2'),
        ('Switch3',  'u_s3', 'menu', NOSI, 0, 'Switch 3'),
        ('Switch4',  'u_s4', 'menu', NOSI, 0, 'Switch 4'),
        ('Switch5',  'u_s5', 'menu', NOSI, 0, 'Switch 5'),
        ('Croma',    'u_croma', 0.0, 1.0, 0.7, 'Color (tinte / saturacion)'),
        ('Ciclo',    'u_ciclo', 0.1, 3.0, 0.8, 'Ciclo de la paleta'),
        ('Fuente',   'u_fuente', 'menu', ['Patron propio', 'Camaras', 'Camaras x patron'],
         1 if op(CAMARAS) is not None else 0, 'Fuente'),
        ('Patron',   'u_patron', 'menu', ['Manchas', 'Aros y barras', 'Calor', 'Carta de ajuste', 'Tiras'], 0, 'Patron propio'),
        ('Detalle',  'u_detalle', 0.0, 1.0, 0.4, 'Detalle del patron'),
        ('Mezcla',   'u_mezcla', 0.0, 1.0, 1.0, 'Mezcla (sin procesar / procesado)'),
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.18, 0.74, 0.90)),
        ('Color3', 'u_color3', (0.60, 0.15, 0.75)),
    ],
)

# INSTRUMENTO. Columnas del MIDI Mix: (titulo, 3 perillas, fader, MUTE, REC ARM); mismo orden en videomancer_ctl.py.
# '@Param' = la perilla dice la opcion puesta del menu; '#Param' = la etiqueta sale de DIN segun el programa.
COLS = [
    ('PROGRAMA', [('Programa', '@Programa'), ('Perilla1', '#Perilla1'), ('Perilla2', '#Perilla2')], ('Mezcla', 'Mezcla'),
     'Switch1', 'Switch2'),
    ('AJUSTE', [('Perilla3', '#Perilla3'), ('Perilla4', '#Perilla4'), ('Perilla5', '#Perilla5')], ('Perilla6', '#Perilla6'),
     'Switch3', 'Switch4'),
    ('COLOR', [('Tono', 'Tono'), ('Croma', '#Croma'), ('Ciclo', '#Ciclo')], None, 'Switch5', None),
    ('FUENTE', [('Patron', '@Patron'), ('Detalle', 'Detalle'), None], ('Speed', 'Velocidad'), 'Fuente', None),
]
DIN = ('Programa', {
    'Perilla1': ['Solarizado', 'Tamano', 'Desfase', 'Frec H', 'Escalones', 'Corte', 'Barra', 'Bits 1', 'Paso', 'Profundidad', 'Punto'],
    'Perilla2': ['Linea', 'Umbral', 'Contraste', 'Amp H', 'Isotermas', 'Banda', 'Alto', 'Bits 2', 'Tinta', 'Foco', 'Niveles'],
    'Perilla3': ['Ancho', 'Paso', 'Tira 1', 'Cross', 'Ancho', 'Decodifica', 'Jello', 'Bits 3', 'Relieve', 'Vaiven', 'Angulo'],
    'Perilla4': ['Umbral', 'Lineas', 'Tira 3', 'Frec V', 'Contraste', 'Semilla', 'Colapso', 'Bloque', 'Angulo', 'Camara', 'Contraste'],
    'Perilla5': ['Color solar', 'Brillo', 'Sangrado', 'Amp V', 'Brillo', 'Negativo', 'Croma tarde', 'Quemar', 'Contraste', 'Separacion', 'Contorno'],
    'Perilla6': ['-', '-', 'GRANO', '-', 'SUAVE', 'JITTER', 'NIEVE', 'RITMO', 'BORDES', 'CAPAS', 'SUAVE'],
    'Croma': ['Tinte', 'Saturacion', 'Saturacion', 'Tinte', '-', 'Saturacion', 'Saturacion', 'Saturacion', 'Color', 'Saturacion', 'Color'],
    'Ciclo': ['Ciclo', '-', '-', 'Ciclo', 'Ciclo', '-', '-', '-', '-', '-', 'Ciclo'],
    'Switch1': [['CURVA S', 'CURVA W'], ['STACK', 'CUADROS'], ['3 TIRAS', '1 TIRA'], ['SENO', 'TRIANGULO', 'SIERRA', 'CUADRADA'], ['CALIENTE', 'BLANCO', 'CICLO', 'NEGRO'], ['AZAR', 'SIERRA'], ['LIMPIO', 'TEAR'], ['AND', 'XOR', 'OR', 'MULT'], ['LINEAS', 'CRUZADO', 'PUNTOS', 'ONDAS'], ['CLARO', 'OSCURO'], ['PUNTOS', 'PLANO', 'LINEAS']],
    'Switch2': ['NEGATIVO', 'REJILLA', 'SOMBRAS', 'V-WARP', 'INVERTIR', 'INV TODO', 'ESTIRAR', 'LINEAS', 'INVERTIR', 'VERTICAL', 'NEGATIVO'],
    'Switch3': ['DOBLE', 'PARPADEO', 'B Y N', 'BORDE NEG', 'HUD', 'DERIVA', 'RODAR', 'CRUZAR', '-', 'CRUZAR', '-'],
    'Switch4': ['METAL', '-', 'DESTENIDA', '-', '-', 'DOBLE', '-', 'REBANAR', '-', '-', '-'],
    'Switch5': ['-', '-', 'NEGATIVO', '-', '-', '-', '-', 'ALTERNAS', '-', '-', '-'],
})
_inst = instrumento_ligero('Videomancer', 'visuales/videomancer/videomancer_ctl.py', COLS,
                           botones={'Fuente': 'FUENTE'}, din=DIN, clase='procesador', avisar='Programa')


def extra(comp):
    return (_inst(comp) or []) + red_procesador(comp)


CONFIG['extra'] = extra
tdvj_core.build_visual(**CONFIG)
