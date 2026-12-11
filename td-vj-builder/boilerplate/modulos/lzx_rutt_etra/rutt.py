# rutt.py — RUTT/ETRA (modulo lzx_rutt_etra): instrumento scan processor en una base de visuales.
# Lo usa builders/visuales/setup_baseN_rutt_etra.py (lo escribe instalar.py):
#   exec(open(project.folder + '/modulos/lzx_rutt_etra/rutt.py', encoding='utf-8').read()); construir('base6')
# La imagen de entrada (camara / escena / MAINBOW) se vuelve lineas de barrido que su brillo levanta, en 3D.
# Comparte con el MAINBOW (modulo lzx_sinte) todo lo del instrumento: pagina Sinte (presets, guardar, MIDI Mix),
# el control del MIDI Mix (sinte_ctl + rutt_ctl.py encima), el mapa del MIDI Mix y la vista MIDI MIX de la UI.
#
# Red dentro de la base:
#   ent_a / ent_b (entrada A y B) -> ent_mezcla (A/B) -> ent_suave (chica + suavizado) -> sampler del GLSL MAT
#   rutt_linea (grid: una cinta) -> rutt_lineas (Copy: una por linea) -> rutt_geo (giro, zoom) + rutt_mat
#   rutt_cam (perspectiva) -> rutt_render -> glsl1 (rutt_etra.glsl: fondo, estela, nivel) -> out1
#   mov_vel -> mov (Speed CHOP): scroll y "gira solo" ACUMULADOS (nunca tiempo x velocidad: brinca al mover la perilla)
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())
CARPETA_RUTT = project.folder + '/modulos/lzx_rutt_etra'
NOMBRE = 'Rutt/Etra'
CTL_EXTRA = CARPETA_RUTT + '/rutt_ctl.py'
PULSOS_EXTRA = 'Centrar'
CLASE = 'procesador'          # trabaja sobre video (camaras): la UI lo pone con los que PROCESAN VIDEO
MAX_LINEAS = 300           # la geometria se arma una vez con el maximo; el shader esconde las que sobran (mover LINEAS no recocina SOPs)
PUNTOS = 360               # puntos por linea (la cinta); 300 lineas x 360 x 2 = 216k vertices, barato

FIVE = [
    ('Intensity', 'u_intensity', 0.0, 1.5, 1.0, 'Nivel'),
    ('Speed', 'u_speed', 0.0, 3.0, 1.0, 'Velocidad general'),
    ('Relieve', 'u_relieve', 0.0, 2.0, 0.6, 'Relieve'),
    ('Tono', 'u_tono', 0.0, 1.0, 0.0, 'Tono (paleta)'),
    ('Lineas', 'u_lineas', 10.0, 300.0, 90.0, 'Lineas'),
]
ENTRADAS = (['camara', 'escena', 'mainbow'], ['Camara', 'Escena (con FX)', 'Mainbow'])

# (pagina, [(encabezado, [(nombre, etiqueta, min, max, default) | ('T', nombre, etiqueta, default)
#                         | ('M', nombre, etiqueta, default) | ('P', nombre, etiqueta)])])
PAGINAS = [
    ('Lineas', [
        ('LINEAS  (columna 1)', [('Grosor', 'Grosor (px)', 0.5, 6.0, 1.5), ('Suavizado', 'Suavizado', 0.0, 1.0, 0.2),
                                 ('Brillo', 'Brillo', 0.0, 2.0, 1.0), ('T', 'Vertical', 'Lineas verticales (MUTE 1)', False)]),
        ('RELIEVE  (columna 2)', [('Umbral', 'Umbral', 0.0, 1.0, 0.1), ('Curva', 'Curva', 0.3, 3.0, 1.0),
                                  ('Ruido', 'Ruido', 0.0, 1.0, 0.0), ('T', 'Invertir', 'Invertir relieve (MUTE 2)', False)]),
    ]),
    ('Camara', [
        ('GIRO  (columna 3)', [('Girox', 'Giro X', -180.0, 180.0, -25.0), ('Giroy', 'Giro Y', -180.0, 180.0, 0.0),
                               ('Giroz', 'Giro Z', -180.0, 180.0, 0.0), ('Zoom', 'Zoom', 0.3, 3.0, 1.0),
                               ('T', 'Autogiro', 'Gira solo (MUTE 3)', False), ('P', 'Centrar', 'Centrar (REC 3)')]),
        ('MOVIMIENTO  (columna 4)', [('Scroll', 'Scroll', -1.0, 1.0, 0.0),
                                     ('Autogirovel', 'Gira solo: velocidad', -1.0, 1.0, 0.15),
                                     ('Perspectiva', 'Perspectiva', 0.0, 1.0, 0.4),
                                     ('Profundidad', 'Profundidad (plano / 3D)', 0.0, 1.0, 0.5)]),
    ]),
    ('Imagen', [
        ('ENTRADA  (columna 5)', [('M', 'Entradaa', 'Entrada A', 'camara'), ('M', 'Entradab', 'Entrada B', 'escena'),
                                  ('Escalaent', 'Escala de la entrada', 0.5, 3.0, 1.0),
                                  ('Mezclaab', 'Mezcla A / B', 0.0, 1.0, 0.0), ('T', 'Espejo', 'Espejo (MUTE 5)', False)]),
        ('COLOR  (columna 6)', [('Ciclo', 'Ciclo de paleta', 0.25, 4.0, 1.0), ('Colorimg', 'Color de la imagen', 0.0, 1.0, 0.0),
                                ('Fondo', 'Fondo (la imagen detras)', 0.0, 1.0, 0.0),
                                ('T', 'Invpaleta', 'Invertir paleta (MUTE 6)', False)]),
    ]),
    ('Estela', [
        ('ESTELA  (columna 7)', [('Fbzoom', 'Zoom', 0.9, 1.1, 1.0), ('Fbrot', 'Giro', -0.1, 0.1, 0.0),
                                 ('Fbcorr', 'Corrimiento de color', 0.0, 1.0, 0.0), ('Fbcant', 'Cantidad', 0.0, 0.98, 0.0)]),
        ('AUDIO  (columna 8)', [('Audrelieve', 'Graves levantan el relieve', 0.0, 2.0, 0.6),
                                ('Audruido', 'Agudos hacen ruido', 0.0, 2.0, 0.0),
                                ('Audgolpe', 'Golpe da zoom', 0.0, 1.0, 0.0), ('Audiocant', 'Audio (todo)', 0.0, 1.0, 1.0)]),
    ]),
]

MAPA_INST = dict(
    nombre='RUTT/ETRA',
    cols=[('LINEAS', ['Lineas', 'Grosor', 'Suavizado'], 'Brillo', 'Vertical', None),
          ('RELIEVE', ['Umbral', 'Curva', 'Ruido'], 'Relieve', 'Invertir', None),
          ('GIRO', ['Giro X', 'Giro Y', 'Giro Z'], 'Zoom', 'Autogiro', 'Centrar'),
          ('CAMARA', ['Velocidad', 'Scroll', 'Perspectiva'], '3D', None, None),
          ('ENTRADA', ['@Entradaa', '@Entradab', 'Escala'], 'A / B', 'Espejo', None),
          ('COLOR', ['Tono', 'Ciclo', 'Color img'], 'Fondo', 'Invpaleta', None),
          ('ESTELA', ['Zoom', 'Giro', 'Corrimiento'], 'Cantidad', None, 'Resetfb'),
          ('AUDIO', ['Graves', 'Agudos', 'Golpe'], 'Audio', None, None)],
    pars=[['Lineas', 'Grosor', 'Suavizado', 'Brillo'], ['Umbral', 'Curva', 'Ruido', 'Relieve'],
          ['Girox', 'Giroy', 'Giroz', 'Zoom'], ['Speed', 'Scroll', 'Perspectiva', 'Profundidad'],
          ['Entradaa', 'Entradab', 'Escalaent', 'Mezclaab'], ['Tono', 'Ciclo', 'Colorimg', 'Fondo'],
          ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant'], ['Audrelieve', 'Audruido', 'Audgolpe', 'Audiocant']],
    botones={'Vertical': 'VERTICAL', 'Invertir': 'INVERTIR', 'Autogiro': 'GIRA SOLO', 'Centrar': 'CENTRAR',
             'Espejo': 'ESPEJO', 'Invpaleta': 'INV PAL', 'Resetfb': 'RESET FB'},
)


def paginas_rutt(comp):
    pagina_instrumento(comp, [('Centrar', 'Centrar el giro (REC 3)')])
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
                    T.menu_par(pg, d[1], d[2], ENTRADAS[0], ENTRADAS[1], d[3])
                elif d[0] == 'P':
                    T.pulse_par(pg, d[1], d[2])
                else:
                    T.float_par(pg, *d)
                keep.append(d[1] if d[0] in 'TMP' and len(d[0]) == 1 else d[0])
        T.prune_and_sort(pg, keep)
    comp.store('ui_paginas', ('Sinte', 'Lineas', 'Camara', 'Imagen', 'Estela'))


def _mainbow():
    b = next((b for b in op('/project2').findChildren(name='base*', depth=1)
              if b.op('sinte_ctl') is not None and b.op('fases') is not None), None)     # fases = solo el MAINBOW
    return b.path + '/out1' if b is not None else T.CAMERA_SWITCH


def red(comp):
    """Entrada, lineas, render y movimiento acumulado. Devuelve los uniforms del acabado (glsl1)."""
    P = 'parent().par.'
    fuentes = {'camara': T.CAMERA_SWITCH, 'escena': '/project2/master_fx', 'mainbow': _mainbow()}
    sel = []
    for i, n in enumerate(('Entradaa', 'Entradab')):
        s = T._new(comp, selectTOP, 'ent_' + 'ab'[i], -1400, 300 - 150 * i)
        s.par.top.expr = '%r.get(%s%s.eval(), %r)' % (fuentes, P, n, T.CAMERA_SWITCH)
        sel.append(s)
    cr = T._new(comp, crossTOP, 'ent_mezcla', -1200, 225)
    cr.inputConnectors[0].connect(sel[0])
    cr.inputConnectors[1].connect(sel[1])
    cr.par.cross.expr = P + 'Mezclaab'
    bl = T._new(comp, blurTOP, 'ent_suave', -1000, 225)
    bl.inputConnectors[0].connect(cr)
    bl.par.outputresolution = 'custom'
    bl.par.resolutionw, bl.par.resolutionh = 640, 360
    bl.par.size.expr = P + 'Suavizado * 12'

    # una cinta (2 filas x PUNTOS) y una copia por linea, de -1 a 1
    g = T._new(comp, gridSOP, 'rutt_linea', -1400, -100)
    g.par.type, g.par.surftype, g.par.orient = 'poly', 'quads', 'xy'
    g.par.rows, g.par.cols = 2, PUNTOS
    g.par.sizex, g.par.sizey = 2.0, 0.0
    g.par.ty = -1.0
    g.par.texture = 'rowcol'
    cp = T._new(comp, copySOP, 'rutt_lineas', -1200, -100)
    cp.inputConnectors[0].connect(g)
    cp.par.ncy = MAX_LINEAS
    cp.par.ty = 2.0 / (MAX_LINEAS - 1)

    # material
    vd, _ = T._shader_dat(comp, 'rutt_vert', 'modulos/lzx_rutt_etra/rutt_vert.glsl', -1000, -250)
    pd, _ = T._shader_dat(comp, 'rutt_frag', 'modulos/lzx_rutt_etra/rutt_frag.glsl', -850, -250)
    m = T._new(comp, glslMAT, 'rutt_mat', -1000, -100)
    m.par.vdat, m.par.pdat = vd.name, pd.name
    m.par.sampler0name, m.par.sampler0top = 'sEntrada', bl.name
    m.par.sampler0extendu = m.par.sampler0extendv = 'mirror'
    au = T.OPTIONAL_AUDIO
    graves = '(%s) * %sAudrelieve * %sAudiocant' % (au['u_low'], P, P)
    agudos = '(%s) * %sAudruido * %sAudiocant' % (au['u_high'], P, P)
    T.bind_vectors(m, [
        ('uRel', ['%sRelieve * (1 + %s)' % (P, graves), P + 'Umbral', P + 'Curva', '%sRuido + %s' % (P, agudos)]),
        ('uLin', [P + 'Grosor', P + 'Profundidad', "op('mov')['scroll']", 'float(%sVertical)' % P]),
        ('uImg', [P + 'Escalaent', 'float(%sEspejo)' % P, 'float(%sInvertir)' % P, '%sResw / max(%sResh, 1)' % (P, P)]),
        ('uCol', [P + 'Tono', P + 'Ciclo', P + 'Colorimg', P + 'Brillo']),
        ('uPal', ['float(%sInvpaleta)' % P, 'absTime.seconds', 'max(int(%sLineas), 2)' % P, MAX_LINEAS]),
        ('uColor1', [P + 'Color1r', P + 'Color1g', P + 'Color1b']),
        ('uColor2', [P + 'Color2r', P + 'Color2g', P + 'Color2b']),
        ('uColor3', [P + 'Color3r', P + 'Color3g', P + 'Color3b']),
        ('uRes', T.RES_EXPRS),
        ('uFit', [P + 'Relieve']),
    ])

    # geometria con giro / zoom (el golpe da zoom) y camara
    geo = T._new(comp, geometryCOMP, 'rutt_geo', -800, -100)
    for c in list(geo.children):
        c.destroy()
    s = geo.create(selectSOP, 'lineas')
    s.par.sop = '../rutt_lineas'
    s.render = s.display = True
    geo.par.material = m.name
    geo.par.rx.expr = P + 'Girox'
    geo.par.ry.expr = "%sGiroy + op('mov')['giro']" % P
    geo.par.rz.expr = P + 'Giroz'
    geo.par.scale.expr = '%sZoom * (1 + (%s) * %sAudgolpe * %sAudiocant * 0.3)' % (P, au['u_kick'], P, P)
    cam = T._new(comp, cameraCOMP, 'rutt_cam', -800, -250)
    cam.par.fov.expr = '10 + 80 * %sPerspectiva' % P
    cam.par.tz.expr = '1.0 / math.tan(math.radians(10 + 80 * %sPerspectiva) / 2)' % P
    r = T._new(comp, renderTOP, 'rutt_render', -600, -100)
    r.par.camera, r.par.geometry = cam.name, geo.name
    r.par.lights = ''
    r.par.outputresolution = 'custom'
    r.par.resolutionw.expr, r.par.resolutionh.expr = T.RES_EXPRS
    cam.par.bgcolora = 0                           # el fondo transparente va en la camara
    if hasattr(r.par, 'antialias'):
        r.par.antialias = 'aa4x' if 'aa4x' in r.par.antialias.menuNames else r.par.antialias.menuNames[-1]

    # scroll y gira solo: velocidad -> Speed CHOP (se acumula; Centrar lo regresa a 0)
    k = T._new(comp, constantCHOP, 'mov_vel', -1400, -450)
    k.par.name0, k.par.name1 = 'scroll', 'giro'
    k.par.value0.expr = '%sScroll * %sSpeed * 0.1' % (P, P)
    k.par.value1.expr = 'float(%sAutogiro) * %sAutogirovel * %sSpeed * 60' % (P, P, P)
    mv = T._new(comp, speedCHOP, 'mov', -1200, -450)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = -3600, 3600           # vueltas enteras (360 y 1): no se nota el salto
    mv.par.resetonstart = False

    # el acabado (glsl1) recibe la entrada en su 3a entrada (fondo)
    gl = comp.op('glsl1')
    if gl is not None:
        gl.inputConnectors[2].connect(cr)
    return [('u_fb', [P + 'Fbcant', P + 'Fbzoom', P + 'Fbrot', P + 'Fbcorr']),
            ('u_post', [P + 'Fondo', 0, 0, 0])]


def uniforms_rutt(comp):
    paginas_rutt(comp)
    specs = red(comp)
    _control(comp)
    return specs


def construir(base):
    T.build_visual(
        base=base,
        shader='shaders/visuales/rutt_etra.glsl',
        source='/project2/%s/rutt_render' % base,
        feedback=True,
        extra=uniforms_rutt,
        five_slots=FIVE,
        signature_extras=[],
        color_uniforms=COLORES,
    )
    b = op('/project2/' + base)
    b.store('nombre_fijo', NOMBRE)
    return b
