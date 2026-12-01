# test_previz — PREVIZ: el show en un escenario 3D (pantalla LED, estructura, publico en silueta, camara)
# para que el cliente apruebe antes del show. /project1/previz (out1).
#   PLANOS DEL PROYECTO (pagina Escenario): CARGAR PLANOS lee la carpeta PLANOS/ del show (modelo 3D, XML de
#   Resolume, escena.json que arma Claude desde un PDF) y arma la escena. Sin planos = escenario de fabrica.
#   Fuente = la salida del show (/project1/color_final). Geometria de modulos/test_previz/previz_geo.py
#   (o la del show: proyecto.json -> previz.geo). Paginas Previz · Escenario · Camara.
#   VER (ventana) · GRABAR video · FOTOS de las vistas · FOTO de cada visual · REEL de visuales -> carpeta previz/.
# Solo cocina mientras alguien lo mira o graba: instalarlo no cambia lo que se ve ni gasta en show.
# Idempotente: reinstalar = actualizar; conserva los valores de las paginas.
# Idea y piezas del previz de Corona x Future x Ultra (setup_previz.py / setup_previz_luces.py, 2026-10).
import os
import json

AQUI = project.folder + '/modulos/test_previz'
P1 = op('/project1')
NOMBRE = 'previz'


def _proy():
    try:
        return json.load(open(project.folder + '/proyecto.json', encoding='utf-8'))
    except Exception:
        return {}


PJ = _proy()
PV = PJ.get('previz', {}) or {}
LED = PJ.get('led', {}) or {}
RES = PJ.get('resolucion', {}) or {}
PANT_W = LED.get('pantalla_w') or RES.get('w') or 1920
PANT_H = LED.get('pantalla_h') or RES.get('h') or 1080


def setp(o, nombre, valor=None, expr=None):
    p = getattr(o.par, nombre, None)
    if p is None:
        print('[previz] sin parametro', o.path, nombre)
        return
    if expr is not None:
        p.expr = expr
    else:
        p.val = valor


def nodo(padre, tipo, nombre, x, y):
    o = padre.op(nombre)
    if o is None:
        o = padre.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


# ---------- parametros ----------

def _pagina(c, nombre):
    return next((p for p in c.customPages if p.name == nombre), None) or c.appendCustomPage(nombre)


def _par(pg, tipo, nombre, label, default=None, rango=None, menu=None):
    c = pg.owner
    p = getattr(c.par, nombre, None)
    if p is None:
        p = getattr(pg, 'append' + tipo)(nombre, label=label)[0]
        if default is not None:
            p.default = default
            p.val = default
    p.label = label
    if rango:
        p.normMin, p.normMax = rango
    if menu:
        p.menuNames = [m[0] for m in menu]
        p.menuLabels = [m[1] for m in menu]
    return p


def parametros(c):
    pg = _pagina(c, 'Previz')
    _par(pg, 'Pulse', 'Ver', 'Abrir ventana')
    _par(pg, 'Menu', 'Vista', 'Vista', 'orbita', menu=[('orbita', 'Orbita (se mueve)'), ('frente', 'Frente'),
         ('publico', 'Publico (persona)'), ('foh', 'FOH / consola'), ('iso', 'Iso'), ('dron', 'Dron'), ('lado', 'Lado')])
    _par(pg, 'Str', 'Fuente', 'Fuente (TOP)', '/project1/color_final')
    _par(pg, 'Pulse', 'Grabar', 'Grabar video')
    _par(pg, 'Float', 'Duracion', 'Duracion (s)', 20.0, (3, 120))
    _par(pg, 'Pulse', 'Fotos', 'Fotos de las vistas')
    _par(pg, 'Pulse', 'Fotosvisuales', 'Foto de cada visual')
    _par(pg, 'Pulse', 'Reel', 'Reel de visuales (video)')
    _par(pg, 'Float', 'Porvisual', 'Reel: segundos por visual', 6.0, (2, 20))
    _par(pg, 'Str', 'Bases', 'Visuales (vacio = todos los que tienen contenido)', '')
    _par(pg, 'Int', 'Cuadros', 'Foto: cuadros antes de la foto', 60, (1, 300))
    _par(pg, 'Toggle', 'Conaudio', 'Video con audio', True)
    _par(pg, 'Str', 'Audio', 'Audio (CHOP)', '/project2/audio/audio_fuente')
    _par(pg, 'Str', 'Carpeta', 'Carpeta', 'previz')
    _par(pg, 'Toggle', 'Leyenda', 'Leyenda en la imagen', True)
    _par(pg, 'Str', 'Leyendatexto', 'Leyenda', 'PREVIZ')
    _par(pg, 'Int', 'Previzw', 'Ancho del render (px)', 1920, (640, 3840))
    _par(pg, 'Int', 'Previzh', 'Alto del render (px)', 1080, (360, 2160))
    _par(pg, 'Str', 'Estado', 'Estado', '').readOnly = True
    _par(pg, 'Str', 'Ultimo', 'Ultimo archivo', '').readOnly = True
    _par(pg, 'Toggle', 'Abierta', 'Ventana abierta', False).readOnly = True
    _par(pg, 'Toggle', 'Grabando', 'Grabando', False).readOnly = True

    pe = _pagina(c, 'Escenario')
    _par(pe, 'Pulse', 'Cargarplanos', 'CARGAR PLANOS')
    _par(pe, 'Pulse', 'Quitarplanos', 'Escenario de fabrica')
    _par(pe, 'Str', 'Planos', 'Carpeta de planos', PV.get('planos', 'PLANOS'))
    _par(pe, 'Float', 'Pitch', 'Pitch del LED (mm, para el XML)', float(PV.get('pitch_mm', 3.9)), (1, 20))
    _par(pe, 'Str', 'Escena', 'Escena de los planos (escena.json)', PV.get('escena', ''))
    _par(pe, 'Str', 'Pantallasusar', 'Usar solo estas pantallas (1 3 5, de izq. a der.; vacio = todas)', PV.get('pantallas_usar', ''))
    _par(pe, 'Float', 'Ancho', 'Ancho de la pantalla (m)', float(PV.get('ancho_m', 10.0)), (2, 40))
    _par(pe, 'Int', 'Pantallaw', 'Pantalla W (px)', int(PANT_W), (64, 8192))
    _par(pe, 'Int', 'Pantallah', 'Pantalla H (px)', int(PANT_H), (64, 8192))
    _par(pe, 'Float', 'Elevacion', 'Pantalla: altura sobre el escenario (m)', float(PV.get('elevacion_m', 1.0)), (0, 8))
    _par(pe, 'Float', 'Escalto', 'Escenario: alto (m)', float(PV.get('escenario_alto_m', 1.2)), (0, 3))
    _par(pe, 'Float', 'Escprof', 'Escenario: fondo (m)', float(PV.get('escenario_fondo_m', 8.0)), (2, 20))
    _par(pe, 'Int', 'Publico', 'Publico (personas, 0 = nadie)', int(PV.get('publico', 350)), (0, 1500))
    _par(pe, 'Float', 'Manos', 'Manos arriba (0-1)', 0.12, (0, 1))
    _par(pe, 'Int', 'Semilla', 'Semilla del publico', 7, (0, 100))
    _par(pe, 'Str', 'Geo', 'Geometria del show (.py, vacio = escenario de fabrica)', PV.get('geo', ''))
    _par(pe, 'Float', 'Brillo', 'Brillo de la pantalla', 1.0, (0, 3))
    _par(pe, 'Float', 'Reflejo', 'Reflejo en el piso del escenario (0-1)', 0.5, (0, 1))
    _par(pe, 'Float', 'Halo', 'Halo (bloom)', 0.7, (0, 3))
    _par(pe, 'Float', 'Humo', 'Humo (glow grande)', 0.6, (0, 2))
    _par(pe, 'Float', 'Spill', 'Luz de la pantalla en el escenario', 3.0, (0, 5))
    _par(pe, 'Float', 'Ambiente', 'Luz ambiente', 0.08, (0, 1))

    pc = _pagina(c, 'Camara')
    _par(pc, 'Float', 'Lente', 'Lente (grados)', 50.0, (15, 110))
    _par(pc, 'Float', 'Angulo', 'Orbita: abre (grados a cada lado)', 25.0, (0, 90))
    _par(pc, 'Float', 'Vuelta', 'Orbita: ida y vuelta (s)', 24.0, (4, 120))
    _par(pc, 'Float', 'Distancia', 'Orbita: distancia (m)', 22.0, (4, 80))
    _par(pc, 'Float', 'Altura', 'Orbita: altura (m)', 2.6, (0.5, 30))
    _par(pc, 'Float', 'Povx', 'Publico: X (m, 0 = centro)', 1.5, (-20, 20))
    _par(pc, 'Float', 'Povz', 'Publico: Z (m desde el escenario)', 9.0, (2, 40))
    _par(pc, 'Float', 'Povh', 'Publico: altura de ojos (m)', 1.7, (1, 4))

    exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read(), globals())
    secciones(c, 'Previz', [
        ('Hver', 'VER', ['Ver', 'Vista', 'Fuente']),
        ('Hgrabar', 'PARA EL CLIENTE', ['Grabar', 'Duracion', 'Fotos', 'Fotosvisuales', 'Reel', 'Porvisual']),
        ('Hajustes', 'AJUSTES', ['Bases', 'Cuadros', 'Conaudio', 'Audio', 'Carpeta', 'Leyenda', 'Leyendatexto',
                                 'Previzw', 'Previzh']),
        ('Hlectura', 'LECTURA', ['Estado', 'Ultimo', 'Abierta', 'Grabando']),
    ])
    secciones(c, 'Escenario', [
        ('Hplanos', 'PLANOS DEL PROYECTO', ['Cargarplanos', 'Quitarplanos', 'Planos', 'Pitch', 'Escena', 'Pantallasusar']),
        ('Hpantalla', 'PANTALLA DE FABRICA (SIN PLANOS)', ['Ancho', 'Pantallaw', 'Pantallah', 'Elevacion']),
        ('Hesc', 'ESCENARIO Y PUBLICO', ['Escalto', 'Escprof', 'Publico', 'Manos', 'Semilla', 'Geo']),
        ('Hluz', 'LUZ', ['Brillo', 'Reflejo', 'Halo', 'Humo', 'Spill', 'Ambiente']),
    ])
    secciones(c, 'Camara', [
        ('Hlente', 'LENTE', ['Lente']),
        ('Horbita', 'ORBITA', ['Angulo', 'Vuelta', 'Distancia', 'Altura']),
        ('Hpov', 'PUBLICO (PERSONA)', ['Povx', 'Povz', 'Povh']),
    ])
    orden_paginas(c, ['Previz', 'Escenario', 'Camara'])


# ---------- red ----------

SOP_CB = '''# generado por modulos/test_previz: no editar
def onCook(scriptOp):
    scriptOp.parent(2).op('previz_lib').module.cocinar_sop(scriptOp, %r)
'''

PAREXEC = '''# generado por modulos/test_previz: no editar
ACCION = {'Ver': 'ver', 'Grabar': 'grabar', 'Fotos': 'fotos_vistas', 'Fotosvisuales': 'fotos_visuales', 'Reel': 'reel',
          'Cargarplanos': 'cargar_planos', 'Quitarplanos': 'quitar_planos'}


def onPulse(par):
    f = ACCION.get(par.name)
    if f:
        getattr(op('previz_lib').module, f)()


def onValueChange(par, prev):
    return
'''


def geo(c, nombre, grupo, x, y, mat, normales=False):
    g = nodo(c, geometryCOMP, 'geo_' + grupo, x, y)
    for h in list(g.children):
        if h.name not in ('sop', 'sop_cb', 'normales'):
            h.destroy()
    cb = g.op('sop_cb') or g.create(textDAT, 'sop_cb')
    cb.text = SOP_CB % grupo
    s = g.op('sop') or g.create(scriptSOP, 'sop')
    s.par.callbacks = cb.name
    cb.nodeX, cb.nodeY = 0, 150
    ult = s
    if normales:
        f = g.op('normales') or g.create(facetSOP, 'normales')
        f.inputConnectors[0].connect(s)
        for pn in ('unique', 'computenormals'):
            if getattr(f.par, pn, None) is not None:
                setattr(f.par, pn, True)
        f.nodeX = 200
        ult = f
    ult.render = ult.display = True
    g.par.material = mat.path
    return g


def phong(c, nombre, x, y, dif, spec, brillo=30):
    m = nodo(c, phongMAT, nombre, x, y)
    for ch, v in zip('rgb', dif):
        setp(m, 'diff' + ch, v)
    for ch in 'rgb':
        setp(m, 'spec' + ch, spec)
        setp(m, 'amb' + ch, 1.0)
    setp(m, 'shininess', brillo)
    return m


def constante(c, nombre, x, y, gris=0.0, mapa=None):
    m = nodo(c, constantMAT, nombre, x, y)
    for ch in 'rgb':
        if mapa:
            setp(m, 'color' + ch, expr='parent().par.Brillo')
        else:
            setp(m, 'color' + ch, gris)
    if mapa:
        setp(m, 'colormap', mapa)
    return m


def red(c):
    lib = nodo(c, textDAT, 'previz_lib', -900, -100)
    lib.text = open(AQUI + '/previz_lib.py', encoding='utf-8').read()
    # fuente
    negro = nodo(c, constantTOP, 'negro', -900, 400)
    for ch in 'rgb':
        setp(negro, 'color' + ch, 0.0)
    ent = nodo(c, selectTOP, 'entrada', -700, 400)
    ent.par.top.expr = "parent().par.Fuente.eval() if op(parent().par.Fuente.eval()) is not None else 'negro'"
    chico = nodo(c, fitTOP, 'chico', -500, 250)
    chico.inputConnectors[0].connect(ent)
    setp(chico, 'outputresolution', 'custom')
    setp(chico, 'resolutionw', 16)
    setp(chico, 'resolutionh', 9)
    prom = nodo(c, analyzeTOP, 'promedio', -300, 250)
    prom.inputConnectors[0].connect(chico)
    setp(prom, 'op', 'average')
    col = nodo(c, toptoCHOP, 'color_prom', -100, 250)
    setp(col, 'top', prom.name)

    # materiales
    m_pant = constante(c, 'mat_pantalla', -500, 50, mapa=ent.name)
    m_marco = phong(c, 'mat_marco', -500, -100, (0.35, 0.35, 0.38), 0.6, 40)
    m_est = phong(c, 'mat_estructura', -500, -250, (0.12, 0.12, 0.13), 0.2, 20)
    m_deck = phong(c, 'mat_deck', -500, -400, (0.12, 0.12, 0.13), 1.0, 60)
    m_piso = phong(c, 'mat_piso', -500, -550, (0.18, 0.18, 0.2), 0.35, 12)
    m_gente = constante(c, 'mat_publico', -500, -700, gris=0.0)

    m_ref = constante(c, 'mat_reflejo', -500, 200, mapa=ent.name)
    for ch in 'rgb':
        setp(m_ref, 'color' + ch, expr='parent().par.Brillo * 0.55')
    geo(c, 'geo_pantallas', 'pantallas', -250, 50, m_pant)
    geo(c, 'geo_reflejo', 'reflejo', -250, 200, m_ref)
    setp(m_deck, 'alphafront', expr='1 - parent().par.Reflejo * 0.8')
    setp(m_deck, 'alphaside', expr='1 - parent().par.Reflejo * 0.8')
    setp(m_deck, 'blending', True)
    geo(c, 'geo_marco', 'marco', -250, -100, m_marco, True)
    geo(c, 'geo_estructura', 'estructura', -250, -250, m_est, True)
    geo(c, 'geo_deck', 'deck', -250, -400, m_deck, True)
    geo(c, 'geo_piso', 'piso', -250, -550, m_piso, True)
    geo(c, 'geo_publico', 'publico', -250, -700, m_gente)

    # camara y luces
    mira = nodo(c, nullCOMP, 'mira', 0, -150)
    cam = nodo(c, cameraCOMP, 'cam', 0, 0)
    for i, ax in enumerate('xyz'):
        setp(cam, 't' + ax, expr="op('previz_lib').module.ojo(%d)" % i)
        setp(mira, 't' + ax, expr="op('previz_lib').module.mira(%d)" % i)
    cam.par.lookat = mira.name
    setp(cam, 'fov', expr='parent().par.Lente')
    setp(cam, 'near', 0.1)
    setp(cam, 'far', 400)
    luz = nodo(c, lightCOMP, 'luz_pantalla', 0, -300)
    setp(luz, 'lighttype', 'point')
    for i, ax in enumerate('xyz'):
        setp(luz, 't' + ax, expr="op('previz_lib').module.funcion('mira')(op('previz_lib').module.medidas())[%d]%s"
             % (i, ' + 2.5' if ax == 'z' else ''))
    for ch in 'rgb':
        setp(luz, 'c' + ch, expr="op('color_prom')['%s'] * parent().par.Spill if op('color_prom').numChans else 0" % ch)
    setp(luz, 'attenuated', True)
    setp(luz, 'attenuationstart', 2)
    setp(luz, 'attenuationend', 50)
    amb = nodo(c, ambientlightCOMP, 'luz_ambiente', 0, -450)
    for ch in 'rgb':
        setp(amb, 'c' + ch, expr='parent().par.Ambiente')

    # render
    r = nodo(c, renderTOP, 'render', 250, 0)
    r.par.camera = cam.name
    r.par.geometry = 'geo_*'
    r.par.lights = 'luz_pantalla luz_ambiente'
    setp(r, 'outputresolution', 'custom')
    setp(r, 'resolutionw', expr='parent().par.Previzw')
    setp(r, 'resolutionh', expr='parent().par.Previzh')
    setp(r, 'antialias', 'aa4')
    setp(r, 'cullface', 'neither')
    setp(r, 'transparency', 'orderind')
    r.tags.add('res_propia')
    fondo = nodo(c, constantTOP, 'fondo', 250, 200)
    for ch, v in zip('rgb', (0.006, 0.007, 0.012)):
        setp(fondo, 'color' + ch, v)
    setp(fondo, 'outputresolution', 'custom')
    setp(fondo, 'resolutionw', expr='parent().par.Previzw')
    setp(fondo, 'resolutionh', expr='parent().par.Previzh')
    esc = nodo(c, overTOP, 'escena', 450, 100)
    esc.inputConnectors[0].connect(r)
    esc.inputConnectors[1].connect(fondo)

    halo = nodo(c, bloomTOP, 'halo', 450, 0)
    halo.inputConnectors[0].connect(esc)
    setp(halo, 'output', 'inputplusbloom')
    setp(halo, 'bloomthreshold', 0.35)
    setp(halo, 'bloomintensity', expr='parent().par.Halo')
    hc = nodo(c, fitTOP, 'humo_chico', 450, -150)
    hc.inputConnectors[0].connect(esc)
    setp(hc, 'outputresolution', 'custom')
    setp(hc, 'resolutionw', 240)
    setp(hc, 'resolutionh', 135)
    hb = nodo(c, blurTOP, 'humo_blur', 650, -150)
    hb.inputConnectors[0].connect(hc)
    setp(hb, 'size', 40)
    hn = nodo(c, levelTOP, 'humo_nivel', 850, -150)
    hn.inputConnectors[0].connect(hb)
    setp(hn, 'brightness1', expr='parent().par.Humo')
    mezcla = nodo(c, compositeTOP, 'mezcla', 850, 0)
    mezcla.inputConnectors[0].connect(halo)
    mezcla.inputConnectors[1].connect(hn)
    setp(mezcla, 'operand', 'add')
    setp(mezcla, 'outputresolution', 'custom')
    setp(mezcla, 'resolutionw', expr='parent().par.Previzw')
    setp(mezcla, 'resolutionh', expr='parent().par.Previzh')

    txt = nodo(c, textTOP, 'leyenda', 850, 200)
    setp(txt, 'outputresolution', 'custom')
    setp(txt, 'resolutionw', expr='parent().par.Previzw')
    setp(txt, 'resolutionh', expr='parent().par.Previzh')
    setp(txt, 'text', expr="parent().par.Leyendatexto.eval()")
    setp(txt, 'alignx', 'left')
    setp(txt, 'aligny', 'bottom')
    setp(txt, 'positionx', expr='parent().par.Previzh * 0.03')
    setp(txt, 'positiony', expr='parent().par.Previzh * 0.03')
    setp(txt, 'fontsizex', expr='parent().par.Previzh * 0.022')
    setp(txt, 'fontsizexunit', 'pixels')
    setp(txt, 'fontalpha', 0.7)
    setp(txt, 'bgalpha', 0.0)
    sw = nodo(c, overTOP, 'con_leyenda', 1050, 100)
    sw.inputConnectors[0].connect(txt)
    sw.inputConnectors[1].connect(mezcla)
    fin = nodo(c, switchTOP, 'leyenda_sw', 1050, 0)
    fin.inputConnectors[0].connect(mezcla)
    fin.inputConnectors[1].connect(sw)
    setp(fin, 'index', expr='int(parent().par.Leyenda)')
    out = nodo(c, nullTOP, 'out1', 1250, 0)
    out.inputConnectors[0].connect(fin)

    # salidas: ventana y grabar
    w = nodo(c, windowCOMP, 'ventana', 1450, 150)
    setp(w, 'winop', out.name)
    setp(w, 'winw', 1280)
    setp(w, 'winh', 720)
    setp(w, 'borders', True)
    setp(w, 'title', 'PREVIZ')
    g = nodo(c, moviefileoutTOP, 'grabar', 1450, 0)
    g.inputConnectors[0].connect(out)
    setp(g, 'type', 'movie')
    setp(g, 'videocodec', 'h264nvgpu')
    setp(g, 'record', False)

    pe = nodo(c, parameterexecuteDAT, 'previz_par', -900, -250)
    pe.text = PAREXEC
    setp(pe, 'op', '..')
    setp(pe, 'pars', '*')
    setp(pe, 'valuechange', False)
    setp(pe, 'onpulse', True)
    setp(pe, 'custom', True)
    setp(pe, 'builtin', False)


def instalar():
    c = P1.op(NOMBRE)
    if c is None:
        c = P1.create(baseCOMP, NOMBRE)
        c.nodeX, c.nodeY = 0, -1600
    c.color = (0.25, 0.3, 0.45)
    c.comment = 'PREVIZ (modulo test_previz): el show en el escenario 3D. Mira out1 o pagina Previz > Abrir ventana.'
    parametros(c)
    red(c)
    c.store('show', PJ.get('nombre') or '')
    if not c.par.Leyendatexto.eval() or c.par.Leyendatexto.eval() == 'PREVIZ':
        partes = [x for x in (PJ.get('artista'), PJ.get('nombre'), PJ.get('venue')) if x]
        c.par.Leyendatexto = 'PREVIZ' + ('  ·  ' + '  ·  '.join(partes) if partes else '')
    c.par.Estado = 'instalado'
    if c.par.Escena.eval():
        run("op('/project1/previz/previz_lib').module.montar_modelo()", delayFrames=2)
    c.par.Grabando = False
    c.par.Abierta = c.op('ventana').isOpen
    print('[ok] test_previz en %s (mira out1; pagina Previz)' % c.path)


instalar()
