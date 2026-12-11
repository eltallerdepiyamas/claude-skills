# waaaves.py — WAAAVES (modulo lzx_waaaves): instrumento de feedback de video en una base de visuales.
# Lo usa builders/visuales/setup_baseN_waaaves.py (lo escribe instalar.py):
#   exec(open(project.folder + '/modulos/lzx_waaaves/waaaves.py', encoding='utf-8').read()); construir('base7')
# Dos entradas (camara / escena / MAINBOW / RUTT/ETRA) caen en un bucle: la imagen anterior regresa con zoom, giro,
# desplazamiento, delay de N cuadros, color de la paleta, warp y simetria; la key decide por donde entra la fuente.
# Reconstruccion inspirada en VIDEO_WAAAVES / WAAAVE_POOL de Andrei Jay (feedback de framebuffer); no es su codigo.
# Comparte con el MAINBOW (modulo lzx_sinte) todo lo del instrumento: pagina Sinte, MIDI Mix (sinte_ctl +
# waaaves_ctl.py encima), mapa del MIDI Mix y la vista MIDI MIX de la UI.
#
# Red dentro de la base:
#   ent_a / ent_b -> suave_a / suave_b (desenfoque) -> mezcla_ab (mezcla_ab.glsl: modo, A/B) -> glsl1 entrada 0
#   feedback1 (vuelta anterior) -> glsl1 entrada 1 ; feedback1 -> eco_chico (media resolucion) -> eco_cache
#   (ultimos 30 cuadros) -> glsl1 entrada 2 (la vuelta de hace DELAY cuadros)
#   (la GLSL TOP no deja conectar una 4a entrada desde Python en el mismo cuadro: por eso la mezcla va aparte)
#   glsl1 -> nivel (Nivel FUERA del bucle: bajarlo no apaga la estela) -> bypass -> out1
#   mov_vel -> mov (Speed CHOP): fase de las ondas ACUMULADA (nunca tiempo x velocidad)
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())
import math
CARPETA_WAAAVES = project.folder + '/modulos/lzx_waaaves'
NOMBRE = 'Waaaves'
CTL_EXTRA = CARPETA_WAAAVES + '/waaaves_ctl.py'
CLASE = 'procesador'          # trabaja sobre video (camaras): la UI lo pone con los que PROCESAN VIDEO
PULSOS_EXTRA = ''
MAX_DELAY = 30             # cuadros que guarda eco_cache (a media resolucion: ~120 MB en rgba16)

FIVE = [
    ('Intensity', 'u_intensity', 0.0, 1.5, 1.0, 'Nivel'),
    ('Speed', 'u_speed', 0.0, 3.0, 1.0, 'Velocidad general'),
    ('Warpcant', 'u_warp', 0.0, 1.0, 0.0, 'Warp'),
    ('Tono', 'u_tono', 0.0, 1.0, 0.0, 'Tono (paleta)'),
    ('Fbcant', 'u_fbcant', 0.0, 0.98, 0.9, 'Feedback (cuanto regresa)'),
]
ENTRADAS = (['camara', 'escena', 'mainbow', 'rutt'], ['Camara', 'Escena (con FX)', 'Mainbow', 'Rutt/Etra'])
MEZCLAS = (['cruce', 'lumakey', 'suma', 'diferencia', 'multiplica'],
           ['Cruce', 'B en lo oscuro de A', 'Suma', 'Diferencia', 'Multiplica'])
ESPEJOS = (['nada', 'horizontal', 'vertical', 'cuatro', 'caleido'],
           ['Nada', 'Horizontal', 'Vertical', 'Cuatro', 'Caleidoscopio'])
MENUS = {'Entradaa': ENTRADAS, 'Entradab': ENTRADAS, 'Modomezcla': MEZCLAS, 'Espejo': ESPEJOS}

# (pagina, [(encabezado, [(nombre, etiqueta, min, max, default) | ('T', nombre, etiqueta, default)
#                         | ('M', nombre, etiqueta, default) | ('P', nombre, etiqueta)])])
PAGINAS = [
    ('Fuente', [
        ('FUENTE  (columna 1)', [('M', 'Entradaa', 'Entrada A', 'camara'), ('M', 'Entradab', 'Entrada B', 'escena'),
                                 ('M', 'Modomezcla', 'Como se mezclan', 'cruce'),
                                 ('Mezclaab', 'Mezcla A / B', 0.0, 1.0, 0.0),
                                 ('T', 'Cambiarab', 'Cambiar A / B (MUTE 1)', False)]),
        ('KEY  (columna 2)', [('Umbral', 'Umbral', 0.0, 1.0, 0.55), ('Suavidad', 'Suavidad', 0.0, 0.5, 0.12),
                              ('Desenfoque', 'Desenfoque de la fuente', 0.0, 1.0, 0.0),
                              ('Keycant', 'Cuanto entra la fuente', 0.0, 1.0, 1.0),
                              ('T', 'Invkey', 'Invertir key (MUTE 2)', False)]),
    ]),
    ('Bucle', [
        ('ZOOM Y GIRO  (columna 3)', [('Zoom', 'Zoom por vuelta', 0.9, 1.1, 1.02), ('Giro', 'Giro por vuelta', -0.1, 0.1, 0.01),
                                      ('Centrox', 'Centro (izquierda / derecha)', -0.5, 0.5, 0.0),
                                      ('T', 'Congelar', 'Congelar (MUTE 3)', False)]),
        ('MOVER Y DELAY  (columna 4)', [('Desplazx', 'Desplazar X', -1.0, 1.0, 0.0), ('Desplazy', 'Desplazar Y', -1.0, 1.0, 0.0),
                                        ('Delay', 'Delay (cuadros)', 1.0, float(MAX_DELAY), 8.0),
                                        ('Eco', 'Eco (cuanto del delay)', 0.0, 1.0, 0.0)]),
    ]),
    ('Color', [
        ('COLOR  (columna 5)', [('Tonovuelta', 'Tono por vuelta', -1.0, 1.0, 0.0),
                                ('Paletamix', 'Imagen / paleta', 0.0, 1.0, 0.5),
                                ('Aberracion', 'Aberracion RGB', 0.0, 1.0, 0.0), ('Negativo', 'Negativo', 0.0, 1.0, 0.0),
                                ('T', 'Invpaleta', 'Invertir paleta (MUTE 5)', False)]),
        ('WARP  (columna 6)', [('Ondasvel', 'Ondas: velocidad', -1.0, 1.0, 0.2), ('Ondasfrec', 'Ondas: frecuencia', 0.5, 12.0, 3.0),
                               ('Vortice', 'Vortice', -1.0, 1.0, 0.0)]),
    ]),
    ('Forma', [
        ('SIMETRIA  (columna 7)', [('M', 'Espejo', 'Espejo', 'nada'), ('Segmentos', 'Segmentos (caleido)', 2.0, 12.0, 6.0),
                                   ('Pixelar', 'Pixelar', 0.0, 1.0, 0.0), ('Sangrado', 'Sangrado', 0.0, 1.0, 0.2)]),
        ('AUDIO  (columna 8)', [('Audzoom', 'Graves dan zoom', 0.0, 2.0, 0.5), ('Audgiro', 'Agudos dan giro', 0.0, 2.0, 0.0),
                                ('Audgolpe', 'Golpe da negativo', 0.0, 1.0, 0.0), ('Audiocant', 'Audio (todo)', 0.0, 1.0, 1.0)]),
    ]),
]

MAPA_INST = dict(
    nombre='WAAAVES',
    cols=[('FUENTE', ['@Entradaa', '@Entradab', '@Modomezcla'], 'A / B', 'Cambiarab', None),
          ('KEY', ['Umbral', 'Suavidad', 'Desenfoque'], 'Entra', 'Invkey', None),
          ('BUCLE', ['Zoom', 'Giro', 'Centro'], 'Feedback', 'Congelar', 'Resetfb'),
          ('MOVER', ['Mover X', 'Mover Y', 'Delay'], 'Eco', None, None),
          ('COLOR', ['Tono vuelta', 'Paleta', 'Aberracion'], 'Negativo', 'Invpaleta', None),
          ('WARP', ['Ondas vel', 'Frecuencia', 'Vortice'], 'Warp', None, None),
          ('ESPEJO', ['@Espejo', 'Segmentos', 'Pixelar'], 'Sangrado', None, None),
          ('AUDIO', ['Graves', 'Agudos', 'Golpe'], 'Audio', None, None)],
    pars=[['Entradaa', 'Entradab', 'Modomezcla', 'Mezclaab'], ['Umbral', 'Suavidad', 'Desenfoque', 'Keycant'],
          ['Zoom', 'Giro', 'Centrox', 'Fbcant'], ['Desplazx', 'Desplazy', 'Delay', 'Eco'],
          ['Tonovuelta', 'Paletamix', 'Aberracion', 'Negativo'], ['Ondasvel', 'Ondasfrec', 'Vortice', 'Warpcant'],
          ['Espejo', 'Segmentos', 'Pixelar', 'Sangrado'], ['Audzoom', 'Audgiro', 'Audgolpe', 'Audiocant']],
    botones={'Cambiarab': 'CAMBIAR A/B', 'Invkey': 'INV KEY', 'Congelar': 'CONGELAR', 'Resetfb': 'RESET FB',
             'Invpaleta': 'INV PAL'},
)


def paginas_waaaves(comp):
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
                elif d[0] == 'P':
                    T.pulse_par(pg, d[1], d[2])
                else:
                    T.float_par(pg, *d)
                keep.append(d[1] if d[0] in 'TMP' and len(d[0]) == 1 else d[0])
        T.prune_and_sort(pg, keep)
    comp.store('ui_paginas', ('Sinte', 'Fuente', 'Bucle', 'Color', 'Forma'))


def _instrumento(marca):
    """Salida de otro instrumento: marca = un nodo que solo el tiene (fases = MAINBOW, rutt_render = RUTT/ETRA)."""
    b = next((b for b in op('/project2').findChildren(name='base*', depth=1)
              if b.op('sinte_ctl') is not None and b.op(marca) is not None), None)
    return b.path + '/out1' if b is not None else T.CAMERA_SWITCH


def red(comp):
    """Entradas, delay, nivel y fase de las ondas. Devuelve los uniforms del bucle (glsl1)."""
    P = 'parent().par.'
    fuentes = {'camara': T.CAMERA_SWITCH, 'escena': '/project2/master_fx',
               'mainbow': _instrumento('fases'), 'rutt': _instrumento('rutt_render')}
    gl = comp.op('glsl1')
    # A y B, desenfocadas, se mezclan en su propio GLSL; llega a glsl1 por src_in (build_visual source=mezcla_ab)
    suaves = []
    for i, n in enumerate(('Entradaa', 'Entradab')):
        s = T._new(comp, selectTOP, 'ent_' + 'ab'[i], -1400, 300 - 150 * i)
        s.par.top.expr = '%r.get(%s%s.eval(), %r)' % (fuentes, P, n, T.CAMERA_SWITCH)
        bl = T._new(comp, blurTOP, 'suave_' + 'ab'[i], -1200, 300 - 150 * i)
        bl.inputConnectors[0].connect(s)
        bl.par.size.expr = P + 'Desenfoque * 24'
        suaves.append(bl)
    md, _ = T._shader_dat(comp, 'mezcla_frag', 'modulos/lzx_waaaves/mezcla_ab.glsl', -1000, 400)
    mz = T._new(comp, glslTOP, 'mezcla_ab', -1000, 225)
    mz.par.pixeldat = md.name
    mz.par.outputresolution = 'custom'
    mz.par.resolutionw.expr, mz.par.resolutionh.expr = T.RES_EXPRS
    mz.inputConnectors[0].connect(suaves[0])
    mz.inputConnectors[1].connect(suaves[1])
    T.bind_vectors(mz, [('u_mez', ['%sModomezcla.menuIndex' % P, P + 'Mezclaab', 'float(%sCambiarab)' % P, 0])])
    src = comp.op('src_in')
    if src is not None:
        src.par.top = mz.name

    # delay: las ultimas MAX_DELAY vueltas a media resolucion; glsl1 lee la de hace Delay cuadros
    fb = comp.op('feedback1')
    ch = T._new(comp, resolutionTOP, 'eco_chico', -200, -450)
    ch.inputConnectors[0].connect(fb)
    ch.par.outputresolution = 'half'
    ca = T._new(comp, cacheTOP, 'eco_cache', 0, -450)
    ca.inputConnectors[0].connect(ch)
    ca.par.cachesize = MAX_DELAY
    ca.par.outputindex.expr = '-min(max(int(%sDelay) - 1, 0), %d)' % (P, MAX_DELAY - 1)
    ca.par.active.expr = '%sEco > 0' % P              # sin eco no graba (no gasta)
    if gl is not None:
        gl.inputConnectors[2].connect(ca)
        gl.par.inputextenduv = 'mirror'             # al girar / alejar, las orillas se llenan en espejo, no en negro

    # Nivel FUERA del bucle: glsl1 -> nivel -> bypass (si fuera dentro, bajar el nivel apagaria la estela)
    nv = T._new(comp, levelTOP, 'nivel', 200, 150)
    nv.inputConnectors[0].connect(gl)
    nv.par.brightness1.expr = P + 'Intensity'
    comp.op('bypass').inputConnectors[0].connect(nv)

    # fase de las ondas, acumulada
    k = T._new(comp, constantCHOP, 'mov_vel', -1400, -600)
    k.par.name0 = 'ondas'
    k.par.value0.expr = '%sOndasvel * %sSpeed * 3' % (P, P)
    mv = T._new(comp, speedCHOP, 'mov', -1200, -600)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = -2000 * math.pi, 2000 * math.pi    # vueltas enteras de 2 pi: el salto no se ve
    mv.par.resetonstart = False

    return [
        ('u_key', [P + 'Umbral', P + 'Suavidad', 'float(%sInvkey)' % P, P + 'Keycant']),
        ('u_bucle', [P + 'Zoom', P + 'Giro', P + 'Centrox', 'float(%sCongelar)' % P]),
        ('u_mov', [P + 'Desplazx', P + 'Desplazy', P + 'Eco', 0]),
        ('u_col', [P + 'Tonovuelta', P + 'Paletamix', P + 'Aberracion', P + 'Negativo']),
        ('u_ondas', ["op('mov')['ondas']", P + 'Ondasfrec', P + 'Vortice', 'float(%sInvpaleta)' % P]),
        ('u_sim', ['%sEspejo.menuIndex' % P, P + 'Segmentos', P + 'Pixelar', P + 'Sangrado']),
        ('u_aud', [P + 'Audzoom', P + 'Audgiro', P + 'Audgolpe', P + 'Audiocant']),
    ]


def uniforms_waaaves(comp):
    paginas_waaaves(comp)
    specs = red(comp)
    _control(comp)
    return specs


def construir(base):
    T.build_visual(
        base=base,
        shader='shaders/visuales/waaaves.glsl',
        source='/project2/%s/mezcla_ab' % base,
        feedback=True,
        extra=uniforms_waaaves,
        five_slots=FIVE,
        signature_extras=[],
        color_uniforms=COLORES,
    )
    b = op('/project2/' + base)
    b.store('nombre_fijo', NOMBRE)
    return b
