# setup.py del paquete visuales/spectre (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_spectre.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] spectre: corre builders/visuales/setup_baseN_spectre.py, no este setup.py (falta BASE)')
# SPECTRE: imagen hecha con logica (idea del EMS Spectre de 1974): contadores H y V, dos osciladores enganchados, una
# forma y compuertas AND / OR / XOR / NAND; las salidas logicas son los bits del color. GENERA: no necesita camaras.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())

OPS = ['AND', 'OR', 'XOR', 'NAND']
NOSI = ['No', 'Si']
CONFIG = dict(
    base=BASE,
    shader='visuales/spectre/spectre.glsl',
    source=None,
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5, 1.0),     # S1 nivel
        ('Speed',     'u_speed',     0.0, 3.0, 1.0),     # S2 velocidad general
        ('Freca',     'u_freca',     1.0, 24.0, 3.0),    # S3 frecuencia del oscilador A
        ('Tono',      'u_tono',      0.0, 1.0, 0.0),     # S4 tono de la paleta
        ('Hbits',     'u_hbits',     1.0, 7.0, 3.0),     # S5 firma: bits del contador H
    ],
    signature_extras=[
        ('Vbits',   'u_vbits',   1.0, 7.0, 2.0, 'Bits del contador V'),
        ('Hinc',    'u_hinc',    -2.0, 2.0, 0.0, 'Inclinacion H'),
        ('Vinc',    'u_vinc',    -2.0, 2.0, 0.0, 'Inclinacion V'),
        ('Hvel',    'u_hvel',    -0.5, 0.5, 0.05, 'Corrimiento H'),
        ('Vvel',    'u_vvel',    -0.5, 0.5, 0.0, 'Corrimiento V'),
        ('Frecb',   'u_frecb',   1.0, 24.0, 2.0, 'Frecuencia B'),
        ('Pulso',   'u_pulso',   0.05, 0.95, 0.5, 'Ancho de pulso'),
        ('Deriva',  'u_deriva',  -0.5, 0.5, 0.1, 'Deriva de los osciladores'),
        ('Tamano',  'u_tamano',  0.0, 1.2, 0.6, 'Tamano de la forma'),
        ('Norma',   'u_norma',   0.0, 1.0, 0.5, 'Forma (rombo / circulo / cuadro)'),
        ('Repetir', 'u_repetir', 1.0, 8.0, 1.0, 'Mosaico de la forma'),
        ('Op1',     'u_op1',     'menu', OPS, 2, 'Logica H con V'),
        ('Op2',     'u_op2',     'menu', OPS, 2, 'Logica con los osciladores'),
        ('Op3',     'u_op3',     'menu', OPS, 0, 'Logica A con B'),
        ('Aradial', 'u_aradial', 'menu', NOSI, 0, 'Oscilador A radial'),
        ('Bdiag',   'u_bdiag',   'menu', NOSI, 0, 'Oscilador B diagonal'),
        ('Invh',    'u_invh',    'menu', NOSI, 0, 'Invertir H'),
        ('Invv',    'u_invv',    'menu', NOSI, 0, 'Invertir V'),
        ('Formaon', 'u_formaon', 'menu', NOSI, 1, 'Forma'),
        ('Ciclo',   'u_ciclo',   0.2, 3.0, 1.0, 'Ciclo de la paleta'),
        ('Brillo',  'u_brillo',  0.3, 1.5, 1.0, 'Brillo'),
        ('Invpal',  'u_invpal',  'menu', NOSI, 0, 'Invertir colores'),
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.18, 0.74, 0.90)),
        ('Color3', 'u_color3', (0.60, 0.15, 0.75)),
    ],
)

# INSTRUMENTO. Columnas del MIDI Mix: (titulo, 3 perillas, fader, MUTE, REC ARM); mismo orden en spectre_ctl.py.
COLS = [
    ('BARRAS H', [('Hbits', 'Bits'), ('Hinc', 'Inclinacion'), ('Op1', '@Op1')], ('Hvel', 'Corre'), 'Invh', None),
    ('BARRAS V', [('Vbits', 'Bits'), ('Vinc', 'Inclinacion'), None], ('Vvel', 'Corre'), 'Invv', None),
    ('OSCILA', [('Freca', 'Frec A'), ('Frecb', 'Frec B'), ('Pulso', 'Pulso')], ('Deriva', 'Deriva'), 'Aradial', 'Bdiag'),
    ('FORMA', [('Tamano', 'Tamano'), ('Norma', 'Forma'), ('Repetir', 'Mosaico')], None, 'Formaon', None),
    ('LOGICA', [('Op2', '@Op2'), ('Op3', '@Op3'), None], ('Speed', 'Velocidad'), None, None),
    ('COLOR', [('Tono', 'Tono'), ('Ciclo', 'Ciclo'), None], ('Brillo', 'Brillo'), 'Invpal', None),
]
_inst = instrumento_ligero('Spectre', 'visuales/spectre/spectre_ctl.py', COLS,
                           botones={'Invh': 'INVERTIR', 'Invv': 'INVERTIR', 'Aradial': 'A RADIAL', 'Bdiag': 'B DIAG',
                                    'Formaon': 'FORMA', 'Invpal': 'INV PAL'}, clase='generador')


def extra(comp):
    out = _inst(comp) or []
    for k, (par, uni) in enumerate((('Hvel', 'u_fh'), ('Vvel', 'u_fv'), ('Deriva', 'u_fd'))):
        e = fase_de(comp, par, y=-950 - 150 * k)
        comp.op('fase_%s_vel' % par.lower()).par.value0.expr = 'parent().par.%s * parent().par.Speed' % par
        out.append((uni, [e]))
    return out


CONFIG['extra'] = extra
tdvj_core.build_visual(**CONFIG)
