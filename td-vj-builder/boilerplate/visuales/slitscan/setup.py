# setup.py del paquete visuales/slitscan (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_slitscan.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] slitscan: corre builders/visuales/setup_baseN_slitscan.py, no este setup.py (falta BASE)')
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())
NOSI = ['No', 'Si']
COLORES = [('u_color%d' % i, ['parent().par.Color%d%s' % (i, c) for c in 'rgb']) for i in (1, 2, 3)]
# SLITSCAN / VORTICE TEMPORAL: 60 cuadros de memoria y un mapa que dice de que momento sale cada pixel.
CUADROS = 60               # memoria a media resolucion (960 x 540 rgba8 x 60 = ~125 MB de GPU)
MAPAS = ['Vertical', 'Horizontal', 'Radial (vortice)', 'Reloj', 'Ruido', 'Cuadros']
CONFIG = dict(
    base=BASE,
    shader='visuales/slitscan/slitscan.glsl',
    source='tiempo',                                # la Time Machine TOP que arma extra()
    five_slots=[
        ('Intensity',   'u_intensity', 0.0, 1.5, 1.0),   # S1 nivel
        ('Speed',       'u_speed',     0.0, 3.0, 1.0),   # S2 velocidad del patron propio y de la onda
        ('Profundidad', 'u_prof',      0.0, 1.0, 0.7),   # S3 cuanto tiempo abarca el mapa (hasta 60 cuadros)
        ('Tono',        'u_tono',      0.0, 1.0, 0.0),   # S4 tono de la paleta
        ('Torsion',     'u_torsion',   -2.0, 2.0, 0.0),  # S5 firma: espiral del mapa (vortice)
    ],
    signature_extras=[
        ('Mapa',      'u_mapa',      'menu', MAPAS, 0, 'Mapa de tiempo'),
        ('Angulo',    'u_angulo',    0.0, 1.0, 0.0, 'Angulo del mapa'),
        ('Repetir',   'u_repetir',   1.0, 6.0, 1.0, 'Repetir'),
        ('Escalones', 'u_escalones', 1.0, 24.0, 1.0, 'Escalones (1 = liso)'),
        ('Luzmap',    'u_luzmap',    0.0, 1.0, 0.0, 'La luz corre el tiempo'),
        ('Onda',      'u_onda',      0.0, 1.0, 0.0, 'Onda'),
        ('Centrox',   'u_cx',        -0.5, 0.5, 0.0, 'Centro X'),
        ('Centroy',   'u_cy',        -0.5, 0.5, 0.0, 'Centro Y'),
        ('Invertir',  'u_invertir',  'menu', NOSI, 0, 'Invertir el tiempo'),
        ('Espejo',    'u_espejo',    'menu', NOSI, 0, 'Ida y vuelta'),
        ('Congelar',  'u_congelar',  'menu', NOSI, 0, 'Congelar la memoria'),
        ('Croma',     'u_croma',     0.0, 1.0, 0.5, 'Saturacion'),
        ('Tinte',     'u_tinte',     0.0, 1.0, 0.0, 'Tinte por edad'),
        ('Ciclo',     'u_ciclo',     0.2, 3.0, 1.0, 'Ciclo de la paleta'),
        ('Brillo',    'u_brillo',    0.3, 1.5, 1.0, 'Brillo'),
        ('Mezcla',    'u_mezcla',    0.0, 1.0, 1.0, 'Mezcla'),
        ('Fuente',    'u_fuente',    'menu', ['Patron propio', 'Camaras'], 1 if op(CAMARAS) is not None else 0, 'Fuente'),
        ('Detalle',   'u_detalle',   0.0, 1.0, 0.4, 'Detalle del patron'),
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.18, 0.74, 0.90)),
        ('Color3', 'u_color3', (0.60, 0.15, 0.75)),
    ],
)
COLS = [
    ('TIEMPO', [('Mapa', '@Mapa'), ('Profundidad', 'Profundidad'), ('Escalones', 'Escalones')], ('Mezcla', 'Mezcla'), 'Invertir', 'Congelar'),
    ('FORMA', [('Angulo', 'Angulo'), ('Torsion', 'Torsion'), ('Repetir', 'Repetir')], ('Onda', 'Onda'), 'Espejo', None),
    ('LUZ', [('Luzmap', 'Luz = tiempo'), ('Centrox', 'Centro X'), ('Centroy', 'Centro Y')], None, None, None),
    ('COLOR', [('Tono', 'Tono'), ('Croma', 'Saturacion'), ('Tinte', 'Tinte')], ('Brillo', 'Brillo'), None, None),
    ('FUENTE', [('Detalle', 'Detalle'), ('Ciclo', 'Ciclo'), None], ('Speed', 'Velocidad'), 'Fuente', None),
]
_inst = instrumento_ligero('Slitscan', 'visuales/slitscan/slitscan_ctl.py', COLS,
                           botones={'Invertir': 'INVERTIR', 'Congelar': 'CONGELAR', 'Espejo': 'VAIVEN', 'Fuente': 'FUENTE'},
                           clase='procesador')


def extra(comp):
    out = _inst(comp) or []
    rp = dict(red_procesador(comp))
    P = lambda n: ['parent().par.' + n]
    M = lambda n: ['parent().par.%s.menuIndex' % n]
    R2 = ['max(16, int(%s) // 2)' % e for e in T.RES_EXPRS]
    cam = T._new(comp, selectTOP, 'cam_in', -1000, 0)
    cam.par.top = fuente_camaras()
    d1, _ = T._shader_dat(comp, 'fuente_frag', 'visuales/slitscan/slit_fuente.glsl', -800, 200)
    gf = T._glsl(comp, 'fuente', d1, -800, 0, custom_res=R2)
    T._set(gf, 'format', 'rgba8fixed')
    gf.inputConnectors[0].connect(cam)
    T._bind_vectors(gf, [('u_res', R2), ('u_fase', rp['u_fase']), ('u_haycam', rp['u_haycam']), ('u_fuente', M('Fuente')),
                         ('u_detalle', P('Detalle'))] + COLORES)
    mem = T._new(comp, texture3dTOP, 'memoria', -600, 0)
    mem.inputConnectors[0].connect(gf)
    mem.par.cachesize = CUADROS
    mem.par.active.expr = 'parent().par.Congelar.menuIndex == 0'
    d2, _ = T._shader_dat(comp, 'tmapa_frag', 'visuales/slitscan/slit_mapa.glsl', -800, -400)
    gm = T._glsl(comp, 'tmapa', d2, -800, -250, custom_res=R2)
    gm.inputConnectors[0].connect(gf)
    T._bind_vectors(gm, [('u_res', R2), ('u_fase', rp['u_fase']), ('u_bass', P('Energy')), ('u_mapa', M('Mapa')),
                         ('u_angulo', P('Angulo')), ('u_torsion', P('Torsion')), ('u_repetir', P('Repetir')),
                         ('u_escalones', P('Escalones')), ('u_luzmap', P('Luzmap')), ('u_onda', P('Onda')),
                         ('u_centro', ['parent().par.Centrox', 'parent().par.Centroy']),
                         ('u_invertir', M('Invertir')), ('u_espejo', M('Espejo'))])
    tm = T._new(comp, timemachineTOP, 'tiempo', -400, 0)
    tm.inputConnectors[0].connect(mem)
    tm.inputConnectors[1].connect(gm)
    tm.par.blackoffset.expr = '-parent().par.Profundidad * %d' % (CUADROS - 1)
    tm.par.whiteoffset = 0
    g = comp.op('glsl1')
    g.inputConnectors[1].connect(gm)
    g.inputConnectors[2].connect(gf)
    return out


CONFIG['extra'] = extra
tdvj_core.build_visual(**CONFIG)
