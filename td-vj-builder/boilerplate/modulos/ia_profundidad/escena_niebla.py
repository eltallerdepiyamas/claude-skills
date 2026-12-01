# ─────────────────────────────────────────────────────────────
# modulos/ia_profundidad/escena_niebla.py — "NIEBLA" (SINGLE CAM con la PROFUNDIDAD de la IA, 2026-12-01)
# Lo lejano se pierde en una niebla del color de la paleta y el artista (lo cercano) queda limpio; relieve 2.5D.
# Modos (slider 5): niebla · curvas de nivel · corte (solo lo cercano). Sin IA lista: la camara normal.
# Usa ia_profundidad (la niebla) e ia_recorte (protege al artista: la profundidad va ~10 por segundo y dejaba
# una silueta fantasma). En Modo Automatico las dos IA solo trabajan con esta escena al aire.
#
# Vive en su modulo (no en builders/layouts: build_all la meteria en TODOS los shows). instalar.py la construye;
# a mano: Text DAT con File = este .py → Run Script (o el MCP: correr_script).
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
    name='layout_sc_niebla',
    shader='shaders/layouts/layout_sc_niebla.frag',
    hero=False,
    sources=['SLOT_UNICA'],    # 1 camara: la que elige "Camara unica"
    audio_target='Niebla',     # la niebla respira con el audio
    five_slots=[
        ('Niebla',  'uNiebla',  0.0, 1.0, 0.65, 'Niebla'),               # 1 intensidad
        ('Vel',     'uVel',     0.0, 1.0, 0.3,  'Velocidad'),            # 2 velocidad (uPhase)
        ('Relieve', 'uRelieve', 0.0, 1.0, 0.3,  'Relieve 2.5D'),         # 3 distorsion
        ('Tint',    'uTint',    0.0, 1.0, 0.0,  'Tenir con la niebla'),  # 4 color
        ('Modo',    'uModo',    0.0, 2.0, 0.0,  'Modo'),                 # 5 firma: 0 niebla · 1 curvas de nivel · 2 corte
    ],
    extras=[
        ('Hue',    'uHue',    'paleta', None, 2, 'Color de la niebla'),
        ('Cerca',  'uCerca',  0.0, 1.0, 0.55, 'Donde empieza lo cercano'),
        ('Lineas', 'uLineas', 4.0, 40.0, 14.0, 'Curvas de nivel (cuantas)'),
        # los de la IA aqui mismo (pedido del usuario); mandan sobre show > Profundidad / Recorte con esta escena al aire
        ('Contraste',   'uContraste',   0.3, 3.0, 1.0, 'Contraste (mas = solo lo cercano sale de la niebla)'),
        ('Suaveprof',   'uSuaveprof',   0.0, 0.95, 0.3, 'Suavizado de la profundidad'),
        ('Invertirprof', 'uInvertirprof', 'menu', ['No', 'Si: la niebla queda adelante'], 0, 'Invertir la profundidad'),
        ('Dureza',      'uDureza',      0.0, 0.97, 0.3, 'Dureza del borde del artista (recorte)'),
    ],
    colors=[],
)


def run():
    comp = layout_core.build_layout(**CONFIG)
    # las dos: la profundidad pone la niebla y el recorte (mas rapido) protege al artista de la silueta fantasma
    ia_escena.conectar(comp, mascara=True, profundidad=True)
    ia_escena.ligar([('Iaprocontraste', 'Contraste', 'float'), ('Iaprosuave', 'Suaveprof', 'float'),
                     ('Iaproinvertir', 'Invertirprof', 'bool'), ('Iarecdureza', 'Dureza', 'float')])


run()
