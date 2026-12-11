# setup.py del paquete visuales/smoothlife (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_smoothlife.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] smoothlife: corre builders/visuales/setup_baseN_smoothlife.py, no este setup.py (falta BASE)')
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)

exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())
NOSI = ['No', 'Si']
COLORES = [('u_color%d' % i, ['parent().par.Color%d%s' % (i, c) for c in 'rgb']) for i in (1, 2, 3)]
# SMOOTHLIFE: juego de la vida continuo. GENERA su imagen; la camara, si hay, puede sembrar vida.
LINEAS = 360               # alto de la simulacion (625 lecturas por celda; con radios chicos las reglas dan laberinto)
CONFIG = dict(
    base=BASE,
    shader='visuales/smoothlife/smoothlife.glsl',
    source='vida',                                  # la simulacion que arma extra()
    five_slots=[
        ('Intensity', 'u_intensity', 0.0, 1.5, 1.0),     # S1 nivel
        ('Speed',     'u_speed',     0.0, 3.0, 1.0),     # S2 velocidad de la simulacion
        ('Radio',     'u_radio',     4.0, 12.0, 10.0),     # S3 tamano de los organismos
        ('Tono',      'u_tono',      0.0, 1.0, 0.0),     # S4 tono de la paleta
        ('Nacer',     'u_nacer',     0.0, 1.0, 0.5),     # S5 firma: que tan facil nace vida
    ],
    signature_extras=[
        ('Morir',   'u_morir',   0.0, 1.0, 0.5, 'Aguante (cuanta vecindad soporta)'),
        ('Filo',    'u_filo',    0.0, 1.0, 0.5, 'Filo de las reglas'),
        ('Lluvia',  'u_lluvia',  0.0, 1.0, 0.2, 'Lluvia de vida'),
        ('Camara',  'u_camara',  0.0, 1.0, 0.0, 'La camara siembra'),
        ('Estela',  'u_estela',  0.0, 1.0, 0.5, 'Estela'),
        ('Relieve', 'u_relieve', 0.0, 1.0, 0.5, 'Relieve'),
        ('Ciclo',   'u_ciclo',   0.2, 3.0, 1.0, 'Ciclo de la paleta'),
        ('Borde',   'u_borde',   0.0, 1.0, 0.2, 'Borde blanco'),
    ],
    color_uniforms=[
        ('Color1', 'u_color1', (0.98, 0.42, 0.18)),
        ('Color2', 'u_color2', (0.18, 0.74, 0.90)),
        ('Color3', 'u_color3', (0.60, 0.15, 0.75)),
    ],
)
COLS = [
    ('VIDA', [('Nacer', 'Nacer'), ('Morir', 'Aguante'), ('Radio', 'Tamano')], ('Speed', 'Velocidad'), None, 'Resetfb'),
    ('SIEMBRA', [('Lluvia', 'Lluvia'), ('Camara', 'Camara'), ('Filo', 'Filo')], None, None, None),
    ('COLOR', [('Tono', 'Tono'), ('Ciclo', 'Ciclo'), ('Borde', 'Borde')], ('Estela', 'Estela'), None, None),
    ('LUZ', [('Relieve', 'Relieve'), None, None], None, None, None),
]
_inst = instrumento_ligero('Smoothlife', 'visuales/smoothlife/smoothlife_ctl.py', COLS, botones={'Resetfb': 'SEMBRAR'},
                           clase='generador')


def extra(comp):
    rp = dict(red_procesador(comp))
    P = lambda n: ['parent().par.' + n]
    SIM = ['max(64, int(%d.0 * (%s) / (%s)))' % (LINEAS, T.RES_EXPRS[0], T.RES_EXPRS[1]), str(LINEAS)]
    d0, _ = T._shader_dat(comp, 'semilla_frag', 'visuales/smoothlife/smoothlife_semilla.glsl', -1000, -400)
    sem = T._glsl(comp, 'semilla', d0, -1000, -250, custom_res=SIM)
    T._bind_vectors(sem, [('u_time', ['absTime.seconds']), ('u_radio', P('Radio'))])
    d1, ab = T._shader_dat(comp, 'vida_frag', 'visuales/smoothlife/smoothlife_sim.glsl', -700, 200)
    sim = T._glsl(comp, 'vida', d1, -700, 0, custom_res=SIM)
    T._feedback(comp, sim, sem, 0, 'Visual')        # Resetfb = SEMBRAR: el feedback vuelve a tomar la semilla
    cam = T._new(comp, selectTOP, 'cam_in', -1000, 0)
    cam.par.top = fuente_camaras()
    sim.inputConnectors[1].connect(cam)
    T._bind_vectors(sim, [('u_time', ['absTime.seconds']), ('u_radio', P('Radio')), ('u_nacer', P('Nacer')),
                          ('u_morir', P('Morir')), ('u_filo', P('Filo')), ('u_dt', ['0.12 * parent().par.Speed']),
                          ('u_lluvia', P('Lluvia')), ('u_camara', P('Camara')), ('u_haycam', rp['u_haycam']),
                          ('u_estela', P('Estela'))] + T._optional_audio_specs(ab))
    return _inst(comp) or []


CONFIG['extra'] = extra
tdvj_core.build_visual(**CONFIG)
