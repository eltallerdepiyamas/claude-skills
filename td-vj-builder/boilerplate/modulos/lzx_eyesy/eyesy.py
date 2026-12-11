# eyesy.py — EYESY (modulo lzx_eyesy): instrumento de osciloscopio en una base de visuales.
# Lo usa builders/visuales/setup_baseN_eyesy.py (lo escribe instalar.py):
#   exec(open(project.folder + '/modulos/lzx_eyesy/eyesy.py', encoding='utf-8').read()); construir('base8')
# La onda del audio crudo dibuja la imagen: 11 modos (linea, rayos, area, barras, paneles, espectro, anillo, rejilla).
# Viene del proyecto EYESY del usuario (2026-07): las familias scope / barras / spectrum de los modes de fabrica del
# EYESY de Critter & Guitari, re-interpretadas en GLSL. Aqui: un solo shader con MODO, la paleta del show y estela.
# Comparte con el MAINBOW (modulo lzx_sinte) todo lo del instrumento: pagina Sinte, MIDI Mix, mapa que se toca.
#
# Red dentro de la base: ey_audio (audio crudo del rig) -> ey_onda (TOP de una fila) -> src_in -> glsl1
#   (shaders/visuales/eyesy.glsl; feedback1 = la estela) -> bypass -> out1 ;  ey_vel -> ey_mov = fase acumulada
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())
CARPETA_EYESY = project.folder + '/modulos/lzx_eyesy'
NOMBRE = 'Eyesy'
CTL_EXTRA = CARPETA_EYESY + '/eyesy_ctl.py'
PULSOS_EXTRA = ''
AUDIO_CRUDO = '/project2/audio/audio_gain'      # la onda (muestras), no las bandas

FIVE = [
    ('Intensity', 'u_intensity', 0.0, 1.5, 1.0, 'Nivel'),
    ('Speed', 'u_speed', 0.0, 3.0, 1.0, 'Velocidad'),
    ('Amplitud', 'u_amp', 0.0, 2.0, 1.0, 'Amplitud de la onda'),
    ('Tono', 'u_tono', 0.0, 1.0, 0.0, 'Tono (paleta)'),
    ('Grosor', 'u_grosor', 1.0, 40.0, 6.0, 'Grosor del trazo'),
]
MODOS_E = (['linea', 'rayos', 'area', 'barras', 'acostadas', 'paneles', 'tres', 'bordes', 'centro', 'anillo', 'rejilla',
            'radial', 'brazos', 'perimetro', 'lineasgolpe', 'figurasgolpe', 'fila', 'gusano', 'red', 'cara', 'rebote'],
           ['Linea', 'Rayos', 'Area rellena', 'Barras', 'Barras acostadas', 'Dos paneles', 'Tres espejos',
            'Espectro en los bordes', 'Espectro al centro', 'Anillo', 'Rejilla de figuras',
            'Rayos radiales', 'Brazos que giran', 'Perimetro', 'Lineas al golpe', 'Figuras al golpe', 'Fila que rebota',
            'Gusano', 'Red', 'Cara', 'Rebote'])
FORMAS_E = (['circulo', 'triangulo', 'cuadro'], ['Circulo', 'Triangulo', 'Cuadro'])
MENUS = {'Modo': MODOS_E, 'Forma': FORMAS_E}

PAGINAS = [
    ('Eyesy', [
        ('ONDA  (columna 1)', [('M', 'Modo', 'Modo', 'linea'), ('Posicion', 'Posicion (linea base)', 0.0, 1.0, 0.5),
                               ('T', 'Espejo', 'Espejo (MUTE 1)', False)]),
        ('DETALLE  (columna 2)', [('Puntos', 'Puntos', 8.0, 100.0, 50.0), ('Sombra', 'Sombra (modo Linea)', 0.0, 1.0, 0.0),
                                  ('Punto', 'Bolita', 0.0, 20.0, 6.0), ('Ganancia', 'Ganancia del audio', 0.0, 8.0, 2.0)]),
        ('COLOR  (columna 3)', [('Ciclo', 'Ciclo de paleta', 0.0, 4.0, 1.0), ('Fondo', 'Fondo', 0.0, 1.0, 0.0),
                                ('Colormix', 'Color (0 = blanco)', 0.0, 1.0, 1.0),
                                ('T', 'Invpaleta', 'Invertir paleta (MUTE 3)', False)]),
        ('ESTELA  (columna 4)', [('Estzoom', 'Zoom', 0.9, 1.1, 1.0), ('Estgiro', 'Giro', -0.1, 0.1, 0.0),
                                 ('Reticula', 'Reticula', 0.0, 1.0, 0.0), ('Estela', 'Estela', 0.0, 0.97, 0.0)]),
        ('MOVIMIENTO  (columna 5)', [('Ventana', 'Ventana (cuanta onda entra)', 0.02, 1.0, 0.25),
                                     ('Ondapropia', 'Onda propia (vive sin audio)', 0.0, 1.0, 0.25),
                                     ('Golpe', 'Golpe engorda el trazo', 0.0, 1.0, 0.0)]),
        ('FIGURAS  (columna 6: rejilla, brazos, al golpe, fila, gusano, red, cara, rebote)', [
            ('Cantidad', 'Cantidad', 1.0, 32.0, 8.0), ('Tamano', 'Tamano', 0.0, 1.0, 0.4),
            ('Cambio', 'Cambio solo (sin golpe)', 0.0, 2.0, 0.3), ('Relleno', 'Relleno', 0.0, 1.0, 0.0),
            ('M', 'Forma', 'Forma (MUTE 6; en Lineas: horizontal / vertical / las dos)', 'circulo')]),
    ]),
]

MAPA_INST = dict(
    nombre='EYESY',
    cols=[('ONDA', ['@Modo', 'Amplitud', 'Posicion'], 'Grosor', 'Espejo', None),
          ('DETALLE', ['Puntos', 'Sombra', 'Bolita'], 'Ganancia', None, None),
          ('COLOR', ['Tono', 'Ciclo', 'Fondo'], 'Color', 'Invpaleta', None),
          ('ESTELA', ['Zoom', 'Giro', 'Reticula'], 'Estela', None, 'Resetfb'),
          ('MOVIMIENTO', ['Ventana', 'Onda propia', 'Golpe'], 'Velocidad', None, None),
          ('FIGURAS', ['Cantidad', 'Tamano', 'Cambio'], 'Relleno', 'Forma', None), ('-', ['-', '-', '-'], '-', None, None),
          ('-', ['-', '-', '-'], '-', None, None)],
    pars=[['Modo', 'Amplitud', 'Posicion', 'Grosor'], ['Puntos', 'Sombra', 'Punto', 'Ganancia'],
          ['Tono', 'Ciclo', 'Fondo', 'Colormix'], ['Estzoom', 'Estgiro', 'Reticula', 'Estela'],
          ['Ventana', 'Ondapropia', 'Golpe', 'Speed'], ['Cantidad', 'Tamano', 'Cambio', 'Relleno'], [None] * 4, [None] * 4],
    botones={'Espejo': 'ESPEJO', 'Invpaleta': 'INV PAL', 'Resetfb': 'BORRAR ESTELA'},
)


def paginas_eyesy(comp):
    pagina_instrumento(comp)
    for nombre_pg, secciones in PAGINAS:
        pg = T.page(comp, nombre_pg)
        keep = []
        for k, (titulo, pars) in enumerate(secciones):
            h = 'H%s%d' % (nombre_pg.lower(), k)
            T._header(pg, h, titulo)
            keep.append(h)
            for d in pars:
                if d[0] == 'T':
                    T.toggle_par(pg, d[1], d[2], d[3])
                elif d[0] == 'M':
                    nombres, etiquetas = MENUS[d[1]]
                    T.menu_par(pg, d[1], d[2], nombres, etiquetas, d[3])
                else:
                    T.float_par(pg, *d)
                keep.append(d[1] if d[0] in ('T', 'M') else d[0])
        T.prune_and_sort(pg, keep)
    comp.store('ui_paginas', ('Sinte', 'Eyesy'))


def red(comp):
    """La onda del audio como TOP de una fila + la fase acumulada. Devuelve los uniforms del shader."""
    P = 'parent().par.'
    a = T._new(comp, selectCHOP, 'ey_audio', -800, 150)
    if op(AUDIO_CRUDO) is not None:
        a.par.chops = AUDIO_CRUDO
    else:
        print('[lzx_eyesy] no encontre %s: el EYESY queda solo con la ONDA PROPIA' % AUDIO_CRUDO)
    o = T._new(comp, choptoTOP, 'ey_onda', -600, 150)
    o.par.chop = 'ey_audio'
    for n, v in (('dataformat', 'r'), ('format', 'r32float')):
        p = getattr(o.par, n, None)
        if p is not None:
            try:
                p.val = v
            except Exception:
                pass
    k = T._new(comp, constantCHOP, 'ey_vel', -600, -950)
    k.par.name0 = 'fase'
    k.par.value0.expr = P + 'Speed'
    mv = T._new(comp, speedCHOP, 'ey_mov', -400, -950)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = 0, 2000 * 3.141592653589793      # vueltas enteras: el salto no se ve
    mv.par.resetonstart = False
    # golpes contados (kick del audio del rig): los modos AL GOLPE reparten sus figuras de nuevo con cada uno
    sk = T._new(comp, selectCHOP, 'ey_kick', -800, -100)
    sk.par.chops = 'audio_in'
    sk.par.channames = 'kick'
    ct = T._new(comp, countCHOP, 'ey_trig', -600, -100)
    ct.inputConnectors[0].connect(sk)
    for n, v in (('threshold', True), ('threshup', 0.5), ('output', 'loop'), ('limitmin', 0), ('limitmax', 999)):
        setattr(ct.par, n, v)
    return [
        ('u_ey1', ['%sModo.menuIndex' % P, P + 'Posicion', P + 'Puntos', 'float(%sEspejo)' % P]),
        ('u_ey2', [P + 'Sombra', P + 'Punto', P + 'Ganancia', P + 'Ventana']),
        ('u_ey3', [P + 'Ciclo', P + 'Fondo', P + 'Colormix', 'float(%sInvpaleta)' % P]),
        ('u_ey4', [P + 'Estela', P + 'Estzoom', P + 'Estgiro', P + 'Reticula']),
        ('u_ey5', [P + 'Ondapropia', P + 'Golpe', 0, 0]),
        ('u_mov', ["op('ey_mov')['fase']", 0, 0, 0]),
        ('u_ey6', [P + 'Cantidad', P + 'Tamano', P + 'Cambio', P + 'Relleno']),
        ('u_ey7', ['%sForma.menuIndex' % P, "(op('ey_trig')[0] if op('ey_trig').numChans else 0)", 0, 0]),
    ]


def uniforms_eyesy(comp):
    paginas_eyesy(comp)
    specs = red(comp)
    _control(comp)
    return specs


def construir(base):
    T.build_visual(
        base=base,
        shader='shaders/visuales/eyesy.glsl',
        source='ey_onda',
        feedback=True,
        extra=uniforms_eyesy,
        five_slots=FIVE,
        signature_extras=[],
        color_uniforms=COLORES,
    )
    b = op('/project2/' + base)
    b.store('nombre_fijo', NOMBRE)
    return b
