# ─────────────────────────────────────────────────────────────
# modulos/ia_pintura/escena_pintura.py — "PINTURA" (SINGLE CAM con la camara PINTADA por la IA, 2026-12-01)
# La camara convertida en pintura (mosaico, caramelo, lluvia, cubista o puntillismo; show > Pintura > Estilo),
# con trazo que se mueve, tinta en los bordes y tinte de la paleta. Si la IA no esta lista, la camara normal.
# Necesita el modulo ia_pintura (en Modo Automatico la IA solo trabaja con esta escena al aire).
#
# Vive en su modulo (no en builders/layouts: build_all la meteria en TODOS los shows). instalar.py la construye;
# a mano: Text DAT con File = este .py -> Run Script (o el MCP: correr_script).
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
    name='layout_sc_pintura',
    shader='shaders/layouts/layout_sc_pintura.frag',
    hero=False,
    sources=['SLOT_UNICA'],    # 1 camara: la que elige "Camara unica"
    audio_target='Trazo',      # el trazo tiembla con el audio
    five_slots=[
        # (Par, uniform, min, max, default[, etiqueta]) — orden de ROL
        ('Pintura', 'uPintura', 0.0, 1.0, 0.9, 'Cuanta pintura'),      # 1 intensidad
        ('Vel',     'uVel',     0.0, 1.0, 0.3, 'Velocidad'),           # 2 velocidad (uPhase)
        ('Trazo',   'uTrazo',   0.0, 1.0, 0.25, 'Trazo que se mueve'), # 3 distorsion
        ('Tint',    'uTint',    0.0, 1.0, 0.0, 'Tenir con la paleta'), # 4 color
        ('Tinta',   'uTinta',   0.0, 1.0, 0.3, 'Tinta en los bordes'), # 5 firma
    ],
    extras=[
        ('Hue',      'uHue',      'paleta', None, 0, 'Color del tinte'),
        ('Huetinta', 'uHuetinta', 'paleta', None, 3, 'Color de la tinta'),
        # los de la IA, aqui mismo (pedido del usuario: lo importante de cada componente a la mano en la UI);
        # mandan sobre show > Pintura (alla quedan de lectura)
        ('Estilo',   'uEstilo',   'menu', ['Mosaico', 'Caramelo', 'Lluvia (princesa)', 'Udnie (cubista)', 'Puntillismo'], 0, 'Estilo de la pintura'),
        ('Pinturas', 'uPinturas', 4.0, 30.0, 15.0, 'Pinturas por segundo (menos = mas GPU para TD)'),
    ],
    colors=[],
)


def run():
    comp = layout_core.build_layout(**CONFIG)
    ia_escena.conectar(comp, pintura=True)
    ia_escena.ligar([('Iapinestilo', 'Estilo', 'menu'), ('Iapinvel', 'Pinturas', 'int')])


run()
