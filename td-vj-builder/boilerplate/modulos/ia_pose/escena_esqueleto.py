# ─────────────────────────────────────────────────────────────
# modulos/ia_pose/escena_esqueleto.py — "ESQUELETO" (SINGLE CAM con la POSE de la IA, 2026-12-01, Issue #11)
# El cuerpo del artista dibujado con luz encima de su camara: esqueleto neon, constelacion o aura, con pulsos que
# corren por los huesos. Si la IA no esta lista, la camara normal.
# Necesita el modulo ia_pose (en Modo Automatico la IA solo trabaja con esta escena al aire).
# Vive en su modulo (no en builders/layouts: build_all la meteria en TODOS los shows). instalar.py la construye.
# Idempotente: conserva valores/MIDI de los sliders; rehace solo nodos con tag 'tdvj'.
# ─────────────────────────────────────────────────────────────
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core, layout_core, ia_escena
importlib.reload(tdvj_core)
importlib.reload(layout_core)
importlib.reload(ia_escena)

CONFIG = dict(
    name='layout_sc_esqueleto',
    shader='shaders/layouts/layout_sc_esqueleto.frag',
    hero=False,
    sources=['SLOT_UNICA'],    # 1 camara: la que elige "Camara unica"
    audio_target='Brillo',     # el cuerpo de luz respira con el audio
    five_slots=[
        # (Par, uniform, min, max, default[, etiqueta]) — orden de ROL
        ('Brillo', 'uBrillo', 0.0, 1.0, 0.8, 'Brillo del cuerpo de luz'),   # 1 intensidad
        ('Vel',    'uVel',    0.0, 1.0, 0.3, 'Velocidad'),                  # 2 velocidad (uPhase)
        ('Onda',   'uOnda',   0.0, 1.0, 0.2, 'Huesos que ondulan'),         # 3 distorsion
        ('Tint',   'uTint',   0.0, 1.0, 0.0, 'Tenir la camara'),            # 4 color
        ('Modo',   'uModo',   0.0, 2.0, 0.0, 'Modo'),                       # 5 firma: 0 esqueleto · 1 constelacion · 2 aura
    ],
    extras=[
        ('Hue',    'uHue',    'paleta', None, 1, 'Color de la luz'),
        ('Fondo',  'uFondo',  0.0, 1.0, 0.6, 'Oscurecer la camara detras'),
        ('Grosor', 'uGrosor', 0.0, 1.0, 0.3, 'Grosor de las lineas'),
        # los de la IA aqui mismo (mandan sobre show > Pose con esta escena al aire)
        ('Conf',       'uConf',       0.0, 1.0, 0.3, 'Confianza minima (puntos dudosos se apagan)'),
        ('Suavepose',  'uSuavePose',  0.0, 0.9, 0.5, 'Suavizado de la pose'),
        ('Poses',      'uPoses',      5.0, 30.0, 30.0, 'Poses por segundo'),
        ('Sincro',     'uSincro',     'menu', ['No', 'Si: la camara espera al esqueleto'], 1, 'Retrasar la camara para que empate'),
    ],
    colors=[],
)


def run():
    comp = layout_core.build_layout(**CONFIG)
    ia_escena.conectar(comp, pose=True)
    ia_escena.ligar([('Iaposconf', 'Conf', 'float'), ('Iapossuave', 'Suavepose', 'float'), ('Iaposvel', 'Poses', 'int'),
                     ('Iapossync', 'Sincro', 'bool')])


run()
