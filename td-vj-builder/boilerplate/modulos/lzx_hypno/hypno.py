# hypno.py — HYPNO (modulo lzx_hypno): instrumento de dos osciladores de formas en una base de visuales.
# Lo usa builders/visuales/setup_baseN_hypno.py (lo escribe instalar.py):
#   exec(open(project.folder + '/modulos/lzx_hypno/hypno.py', encoding='utf-8').read()); construir('base7')
# Dos osciladores (A y B) dibujan una forma cada uno (barras, circulos, poligono, rafaga, cuadricula, espiral), giran
# solos, se mueven la fase uno al otro (FM cruzada) y se mezclan; la paleta del show los pinta y la imagen anterior
# regresa (feedback) con zoom y giro. HYPER = el feedback tambien mueve la fase de los osciladores.
# Reconstruccion inspirada en el Hypno de Sleepy Circuits; no es su firmware.
# Comparte con el MAINBOW (modulo lzx_sinte) todo lo del instrumento: pagina Sinte, MIDI Mix (sinte_ctl +
# hypno_ctl.py encima), mapa del MIDI Mix (que se toca en la UI) y la vista MIDI MIX.
#
# Red dentro de la base: feedback1 -> glsl1 (shaders/visuales/hypno.glsl) -> bypass -> out1
#   src_in = las camaras del rig (forma CAMARAS; idea del Hypno 2: un canal puede ser video)
#   hyp_vel -> hyp_mov (Speed CHOP): giro de A, giro de B y deriva ACUMULADOS (nunca tiempo x velocidad: mover la
#   perilla no brinca)
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())
import math
CARPETA_HYPNO = project.folder + '/modulos/lzx_hypno'
NOMBRE = 'Hypno'
CTL_EXTRA = CARPETA_HYPNO + '/hypno_ctl.py'
PULSOS_EXTRA = ''

FIVE = [
    ('Intensity', 'u_intensity', 0.0, 1.5, 1.0, 'Nivel'),
    ('Speed', 'u_speed', 0.0, 3.0, 1.0, 'Velocidad general'),
    ('Foldfinal', 'u_fold', 0.0, 1.0, 0.0, 'Pliegue'),
    ('Tono', 'u_tono', 0.0, 1.0, 0.0, 'Tono (paleta)'),
    ('Escala', 'u_escala', 0.25, 4.0, 1.0, 'Escala (frecuencias)'),
]
FORMAS = (['barras', 'circulos', 'poligono', 'rafaga', 'cuadricula', 'espiral', 'camaras'],
          ['Barras', 'Circulos', 'Poligono', 'Rafaga (rayos)', 'Cuadricula', 'Espiral', 'Camaras (su luz)'])
KEYS = (['nada', 'luces', 'tapa'], ['Nada', 'Solo regresan las luces', 'La anterior tapa a la nueva'])
CAMARAS = '/project2/base17/switch1'       # la ESCENA (camaras) del rig: la forma CAMARAS de los osciladores
MODOS_H = (['suma', 'multiplica', 'diferencia', 'max', 'recorta'],
           ['Suma', 'Multiplica', 'Diferencia', 'Max', 'B recorta a A'])
ESPEJOS = (['nada', 'horizontal', 'vertical', 'cuatro', 'caleido'],
           ['Nada', 'Horizontal', 'Vertical', 'Cuatro', 'Caleidoscopio'])
MENUS = {'Formaa': FORMAS, 'Formab': FORMAS, 'Modo': MODOS_H, 'Espejo': ESPEJOS, 'Fbkeymodo': KEYS}

# (pagina, [(encabezado, [(nombre, etiqueta, min, max, default) | ('T', nombre, etiqueta, default)
#                         | ('M', nombre, etiqueta, default)])])
PAGINAS = [
    ('Osc', [
        ('OSCILADOR A  (columna 1)', [('M', 'Formaa', 'Forma', 'circulos'), ('Freca', 'Frecuencia (ciclos)', 0.5, 24.0, 4.0),
                                      ('Giroa', 'Giro (gira solo)', -1.0, 1.0, 0.05), ('Gananciaa', 'Ganancia', 0.0, 1.0, 1.0),
                                      ('T', 'Duraa', 'Borde duro (MUTE 1)', False),
                                      ('T', 'Restaa', 'Resta: A le quita a B (REC 1)', False)]),
        ('OSCILADOR B  (columna 2)', [('M', 'Formab', 'Forma', 'barras'), ('Frecb', 'Frecuencia (ciclos)', 0.5, 24.0, 6.0),
                                      ('Girob', 'Giro (gira solo)', -1.0, 1.0, -0.08), ('Gananciab', 'Ganancia', 0.0, 1.0, 0.6),
                                      ('T', 'Durab', 'Borde duro (MUTE 2)', False),
                                      ('T', 'Restab', 'Resta: B le quita a A (REC 2)', False)]),
        ('MODULACION  (columna 3)', [('Fmab', 'FM: B mueve a A', 0.0, 2.0, 0.3), ('Fmba', 'FM: A mueve a B', 0.0, 2.0, 0.0),
                                     ('Lados', 'Lados (poligono / brazos)', 3.0, 12.0, 6.0),
                                     ('T', 'Hyper', 'Hyper: el feedback mueve la fase (MUTE 3)', False)]),
    ]),
    ('Mezcla', [
        ('MEZCLA  (columna 4)', [('M', 'Modo', 'Modo', 'suma'), ('Balance', 'Balance A / B', 0.0, 1.0, 0.5),
                                 ('Deriva', 'Deriva (corre la fase)', -1.0, 1.0, 0.1), ('Contraste', 'Contraste', 0.3, 3.0, 1.0),
                                 ('T', 'Invertir', 'Invertir (MUTE 4)', False)]),
        ('COLOR  (columna 5)', [('Tonob', 'Tono de B (B corre la paleta)', 0.0, 1.0, 0.25), ('Ciclo', 'Ciclo de paleta', 0.25, 4.0, 1.0),
                                ('Colormix', 'Color (0 = luma)', 0.0, 1.0, 1.0),
                                ('T', 'Invpaleta', 'Invertir paleta (MUTE 5)', False)]),
    ]),
    ('Bucle', [
        ('FEEDBACK  (columna 6)', [('Fbzoom', 'Zoom', 0.9, 1.1, 1.01), ('Fbrot', 'Giro', -0.1, 0.1, 0.0),
                                   ('Fbcorr', 'Corrimiento de color', 0.0, 1.0, 0.0), ('Fbcant', 'Cantidad', 0.0, 0.98, 0.0),
                                   ('M', 'Fbkeymodo', 'Key del feedback (MUTE 6)', 'nada'),
                                   ('Fbkey', 'Umbral del key', 0.0, 1.0, 0.4)]),
        ('FORMA  (columna 7)', [('M', 'Espejo', 'Espejo', 'nada'), ('Segmentos', 'Segmentos (caleido)', 2.0, 12.0, 6.0),
                                ('Escalones', 'Escalones (0 = liso)', 0.0, 16.0, 0.0), ('Brillo', 'Brillo', 0.0, 1.5, 1.0)]),
        ('AUDIO  (columna 8)', [('Audfrec', 'Graves dan frecuencia', 0.0, 2.0, 0.3), ('Audgiro', 'Agudos dan giro', 0.0, 2.0, 0.0),
                                ('Audgolpe', 'Golpe da destello', 0.0, 1.0, 0.0), ('Audiocant', 'Audio (todo)', 0.0, 1.0, 1.0)]),
    ]),
]

MAPA_INST = dict(
    nombre='HYPNO',
    cols=[('OSC A', ['@Formaa', 'Frecuencia', 'Giro'], 'Ganancia', 'Duraa', 'Restaa'),
          ('OSC B', ['@Formab', 'Frecuencia', 'Giro'], 'Ganancia', 'Durab', 'Restab'),
          ('MODULA', ['FM B > A', 'FM A > B', 'Lados'], 'Pliegue', 'Hyper', None),
          ('MEZCLA', ['@Modo', 'Balance', 'Deriva'], 'Contraste', 'Invertir', None),
          ('COLOR', ['Tono', 'Tono de B', 'Ciclo'], 'Color', 'Invpaleta', None),
          ('FEEDBACK', ['Zoom', 'Giro', 'Corrimiento'], 'Cantidad', 'Fbkeymodo', 'Resetfb'),
          ('FORMA', ['@Espejo', 'Segmentos', 'Escalones'], 'Brillo', None, None),
          ('AUDIO', ['Graves', 'Agudos', 'Golpe'], 'Audio', None, None)],
    pars=[['Formaa', 'Freca', 'Giroa', 'Gananciaa'], ['Formab', 'Frecb', 'Girob', 'Gananciab'],
          ['Fmab', 'Fmba', 'Lados', 'Foldfinal'], ['Modo', 'Balance', 'Deriva', 'Contraste'],
          ['Tono', 'Tonob', 'Ciclo', 'Colormix'], ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant'],
          ['Espejo', 'Segmentos', 'Escalones', 'Brillo'], ['Audfrec', 'Audgiro', 'Audgolpe', 'Audiocant']],
    botones={'Duraa': 'BORDE DURO', 'Durab': 'BORDE DURO', 'Hyper': 'HYPER', 'Invertir': 'INVERTIR',
             'Invpaleta': 'INV PAL', 'Resetfb': 'RESET FB', 'Restaa': 'RESTA', 'Restab': 'RESTA', 'Fbkeymodo': 'KEY'},
)


def paginas_hypno(comp):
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
    for n in ('Escalones',):
        getattr(comp.par, n).normMin = 0
    comp.store('ui_paginas', ('Sinte', 'Osc', 'Mezcla', 'Bucle'))


def red(comp):
    """Giros y deriva acumulados. Devuelve los uniforms del shader."""
    P = 'parent().par.'
    k = T._new(comp, constantCHOP, 'hyp_vel', -600, -950)
    for i, (n, e) in enumerate((('ga', '%sGiroa * %sSpeed * 1.5' % (P, P)), ('gb', '%sGirob * %sSpeed * 1.5' % (P, P)),
                                ('deriva', '%sDeriva * %sSpeed * %f' % (P, P, 2 * math.pi)))):
        getattr(k.par, 'name%d' % i).val = n
        getattr(k.par, 'value%d' % i).expr = e
    mv = T._new(comp, speedCHOP, 'hyp_mov', -400, -950)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = -2000 * math.pi, 2000 * math.pi    # vueltas enteras de 2 pi: el salto no se ve
    mv.par.resetonstart = False
    if op(CAMARAS) is None:                 # show sin camaras: la forma CAMARAS da negro
        n = T._new(comp, constantTOP, 'sin_camaras', -600, 0)
        for pn, v in (('colorr', 0), ('colorg', 0), ('colorb', 0), ('alpha', 1)):
            setattr(n.par, pn, v)
    return [
        ('u_a', ['%sFormaa.menuIndex' % P, P + 'Freca', P + 'Gananciaa', 'float(%sDuraa)' % P]),
        ('u_b', ['%sFormab.menuIndex' % P, P + 'Frecb', P + 'Gananciab', 'float(%sDurab)' % P]),
        ('u_mod', [P + 'Fmab', P + 'Fmba', P + 'Lados', 'float(%sHyper)' % P]),
        ('u_mez', ['%sModo.menuIndex' % P, P + 'Balance', P + 'Contraste', 'float(%sInvertir)' % P]),
        ('u_col', [P + 'Tonob', P + 'Ciclo', P + 'Colormix', 'float(%sInvpaleta)' % P]),
        ('u_fb', [P + 'Fbcant', P + 'Fbzoom', P + 'Fbrot', P + 'Fbcorr']),
        ('u_sim', ['%sEspejo.menuIndex' % P, P + 'Segmentos', P + 'Escalones', P + 'Brillo']),
        ('u_aud', [P + 'Audfrec', P + 'Audgiro', P + 'Audgolpe', P + 'Audiocant']),
        ('u_mov', ["op('hyp_mov')['ga']", "op('hyp_mov')['gb']", "op('hyp_mov')['deriva']", 0]),
        ('u_h2', ['float(%sRestaa)' % P, 'float(%sRestab)' % P, '%sFbkeymodo.menuIndex' % P, P + 'Fbkey']),
    ]


def uniforms_hypno(comp):
    paginas_hypno(comp)
    specs = red(comp)
    _control(comp)
    return specs


def construir(base):
    T.build_visual(
        base=base,
        shader='shaders/visuales/hypno.glsl',
        source=CAMARAS if op(CAMARAS) is not None else 'sin_camaras',      # sTD2DInputs[0]; el feedback va en [1]
        feedback=True,
        extra=uniforms_hypno,
        five_slots=FIVE,
        signature_extras=[],
        color_uniforms=COLORES,
    )
    b = op('/project2/' + base)
    b.store('nombre_fijo', NOMBRE)
    return b
