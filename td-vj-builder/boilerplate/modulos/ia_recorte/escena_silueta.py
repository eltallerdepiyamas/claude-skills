# ─────────────────────────────────────────────────────────────
# modulos/ia_recorte/escena_silueta.py — "SILUETA" (SINGLE CAM con el RECORTE de la IA, 2026-12-01)
# El artista recortado sin pantalla verde (modulo ia_recorte) sobre un fondo de la paleta, con contorno de luz y
# ecos de color de su silueta. Si la IA no esta lista, la camara normal (nunca negro).
# Necesita el modulo ia_recorte (en Modo Automatico la IA solo trabaja con esta escena al aire).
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
    name='layout_sc_silueta',
    shader='shaders/layouts/layout_sc_silueta.frag',
    hero=False,
    sources=['SLOT_UNICA'],    # 1 camara: la que elige "Camara unica"
    audio_target='Contorno',   # el contorno respira con el audio
    five_slots=[
        # (Par, uniform, min, max, default[, etiqueta]) — orden de ROL
        ('Contorno', 'uContorno', 0.0, 1.0, 0.6, 'Contorno de luz'),     # 1 intensidad
        ('Vel',      'uVel',      0.0, 1.0, 0.3, 'Velocidad'),           # 2 velocidad (uPhase)
        ('Ecos',     'uEcos',     0.0, 1.0, 0.4, 'Ecos de color'),       # 3 distorsion
        ('Tint',     'uTint',     0.0, 1.0, 0.0, 'Tenir al artista'),    # 4 color
        ('Fondo',    'uFondo',    0.0, 3.0, 1.0, 'Fondo'),               # 5 firma: 0 plano · 1 bandas · 2 trama · 3 camara oscura
    ],
    extras=[
        ('Hue',      'uHue',      'paleta', None, 0, 'Color del contorno'),
        ('Huefondo', 'uHuefondo', 'paleta', None, 3, 'Color del fondo'),
        ('Oscuro',   'uOscuro',   0.0, 1.0, 0.6, 'Oscurecer fondo (modo camara)'),
        # los del RECORTE aqui mismo (pedido del usuario); mandan sobre show > Recorte con esta escena al aire
        ('Dureza',   'uDureza',   0.0, 0.97, 0.3, 'Dureza del borde (0 = suave, 1 = duro)'),
        ('Suave',    'uSuave',    0.0, 0.9, 0.2, 'Suavizado del borde'),
        ('Invertir', 'uInvertir', 'menu', ['No', 'Si: quitar al artista, dejar el fondo'], 0, 'Invertir'),
        ('Recortes', 'uRecortes', 4.0, 30.0, 15.0, 'Recortes por segundo (menos = mas GPU para TD)'),
    ],
    colors=[],
)


LIGAS = [('Iarecdureza', 'Dureza', 'float'), ('Iarecsuave', 'Suave', 'float'),
         ('Iarecinvertir', 'Invertir', 'bool'), ('Iarecvel', 'Recortes', 'int')]


def run():
    comp = layout_core.build_layout(**CONFIG)
    ia_escena.conectar(comp, mascara=True)
    ia_escena.ligar(LIGAS)


run()
