# lzx_vveb -- VVeb como FX global entre curcuitBending1 y color_final.
#   /project1/lzx_vveb: contenedor con in1 -> (vveb .tox | dry) -> out1, con switch de bypass.
#   Reconecta color_final para que lea desde /project1/lzx_vveb/out1.
#   Paginas en /project2/show: VVeb (en show) y VVebmodos (ajustes).
# Modulo del boilerplate: modulos/lzx_vveb. Apagado por default (Vvebon = False).

import os
import shutil

TOX_ORIGEN = project.folder + '/_referencia/LZX/VVeb.tox'
TOX_DEST_REL = 'assets/tox_lzx/VVeb.tox'
TOX_DESTINO = project.folder + '/' + TOX_DEST_REL

S = op('/project2/show')
P1 = op('/project1')
CB = op('/project1/curcuitBending1')
COLOR = op('/project1/color_final')


def copiar_tox():
    d = os.path.dirname(TOX_DESTINO)
    if not os.path.exists(d):
        os.makedirs(d)
    if not os.path.exists(TOX_DESTINO):
        if not os.path.exists(TOX_ORIGEN):
            print('[fallo] no esta el .tox en', TOX_ORIGEN)
            return False
        shutil.copy2(TOX_ORIGEN, TOX_DESTINO)
    return True


def pagina(comp, nombre):
    for p in comp.customPages:
        if p.name == nombre:
            return p
    return comp.appendCustomPage(nombre)


def agregar(comp, pg, kind, nombre, label, default, rango=None):
    if not hasattr(comp.par, nombre):
        getattr(pg, 'append' + kind)(nombre, label=label)
        getattr(comp.par, nombre).default = default
        getattr(comp.par, nombre).val = default
    if rango is not None:
        getattr(comp.par, nombre).normMin, getattr(comp.par, nombre).normMax = rango
    return getattr(comp.par, nombre)


def nuevo(comp, tipo, nombre, x, y):
    o = comp.op(nombre)
    if o is None:
        o = comp.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


if S is None or CB is None or COLOR is None or P1 is None:
    print('[fallo] falta /project2/show, /project1/curcuitBending1 o /project1/color_final')
elif not copiar_tox():
    pass
else:
    # --- Contenedor /project1/lzx_vveb ---
    C = P1.op('lzx_vveb')
    if C is None:
        C = P1.create(baseCOMP, 'lzx_vveb')
    C.comment = 'VVeb (LZX memory palace) - FX global - modulos/lzx_vveb'
    C.nodeX, C.nodeY = CB.nodeX + 220, CB.nodeY - 180

    inT = nuevo(C, inTOP, 'in1', -400, 0)
    outT = nuevo(C, outTOP, 'out1', 400, 0)

    # cargar el .tox adentro, reutilizar si ya existe
    V = C.op('vveb')
    if V is None:
        V = C.loadTox(TOX_DESTINO)
        V.name = 'vveb'
    V.nodeX, V.nodeY = 0, 100
    if V.inputConnectors:
        V.inputConnectors[0].connect(inT)

    # switch de bypass: 0 = dry (in1), 1 = vveb
    sw = nuevo(C, switchTOP, 'bypass', 200, 0)
    sw.inputConnectors[0].connect(inT)
    sw.inputConnectors[1].connect(V.outputConnectors[0])
    outT.inputConnectors[0].connect(sw)

    # --- Pagina VVeb en /project2/show (en vivo) ---
    pg_main = pagina(S, 'VVeb')
    specs_main = (
        ('Toggle', 'Vvebon',        'VVeb activo',           False, None),
        ('Toggle', 'Vvebfreeze',    'Freeze (congelar)',     False, None),
        ('Toggle', 'Vvebclear',     'Clear feedback',        False, None),
        ('Float',  'Vvebhue',       'Hue',                   0.5,   (0.0, 1.0)),
        ('Float',  'Vvebsat',       'Saturacion',            0.5,   (0.0, 1.0)),
        ('Float',  'Vvebcontrast',  'Contraste',             0.5,   (0.0, 1.0)),
        ('Float',  'Vvebwidth',     'Width (ancho de key)',  1.0,   (0.0, 1.0)),
        ('Float',  'Vvebcenter',    'Center (centro de key)',0.54,  (0.0, 1.0)),
        ('Float',  'Vvebzoom',      'Zoom',                  0.5,   (0.0, 1.0)),
        ('Float',  'Vvebrotation',  'Rotacion',              0.5,   (0.0, 1.0)),
        ('Float',  'Vvebx',         'X',                     0.5,   (0.0, 1.0)),
        ('Float',  'Vveby',         'Y',                     0.5,   (0.0, 1.0)),
        ('Float',  'Vvebdelaytime', 'Delay (feedback)',      0.0,   (0.0, 1.0)),
        ('Float',  'Vvebsoftness',  'Suavidad',              0.0,   (0.0, 1.0)),
    )
    for kind, n, lb, d, rg in specs_main:
        agregar(S, pg_main, kind, n, lb, d, rg)
    # menu A/B del preview propio de la pestana VVEB (antes = dry · despues = con VVeb)
    if not hasattr(S.par, 'Vvebpreview'):
        pg_main.appendMenu('Vvebpreview', label='Previo (A/B)')
    S.par.Vvebpreview.menuNames = ['despues', 'antes']
    S.par.Vvebpreview.menuLabels = ['CON efecto', 'SIN efecto (antes)']
    if S.par.Vvebpreview.eval() not in S.par.Vvebpreview.menuNames:
        S.par.Vvebpreview.val = 'despues'
    S.par.Vvebpreview.default = 'despues'

    # --- Pagina VVebmodos (ajustes) ---
    pg_mod = pagina(S, 'VVebmodos')
    specs_mod = (
        ('Toggle', 'Vvebxmirror',  'X mirror',       False),
        ('Toggle', 'Vvebymirror',  'Y mirror',       False),
        ('Toggle', 'Vvebreflect',  'Reflect',        False),
        ('Toggle', 'Vvebtile',     'Tile',           False),
        ('Toggle', 'Vvebspin',     'Spin',           False),
        ('Toggle', 'Vvebxscroll',  'X scroll',       False),
        ('Toggle', 'Vvebyscroll',  'Y scroll',       False),
        ('Toggle', 'Vvebscan',     'Scan',           False),
        ('Toggle', 'Vvebcolorize', 'Colorize',       False),
        ('Toggle', 'Vvebinvert',   'Invertir',       False),
    )
    for kind, n, lb, d in specs_mod:
        agregar(S, pg_mod, kind, n, lb, d, None)

    # menus (copian del .tox su menuNames / menuLabels)
    for par_nombre, lb, origen in (
        ('Vvebpatchmode', 'Modo (patch)', 'Patchmode'),
        ('Vvebkeytype',   'Key type',     'Keytype'),
    ):
        if not hasattr(S.par, par_nombre):
            pg_mod.appendMenu(par_nombre, label=lb)
        p = getattr(S.par, par_nombre)
        src = getattr(V.par, origen, None)
        if src is not None and hasattr(src, 'menuNames') and src.menuNames:
            try:
                p.menuNames = list(src.menuNames)
                p.menuLabels = list(src.menuLabels)
                if p.eval() not in p.menuNames:
                    p.val = p.menuNames[0]
                p.default = p.eval()
            except Exception as e:
                print('[aviso] no se pudieron copiar los menus de %s:' % origen, e)

    # --- Binds show.par -> vveb.par ---
    MAPEO = (
        ('Vvebhue',       'Hue'),
        ('Vvebsat',       'Saturation'),
        ('Vvebcontrast',  'Contrast'),
        ('Vvebwidth',     'Width'),
        ('Vvebcenter',    'Center'),
        ('Vvebzoom',      'Zoom'),
        ('Vvebrotation',  'Rotation'),
        ('Vvebx',         'X'),
        ('Vveby',         'Y'),
        ('Vvebdelaytime', 'Delaytime'),
        ('Vvebsoftness',  'Softness'),
        ('Vvebfreeze',    'Freeze'),
        ('Vvebclear',     'Clear'),
        ('Vvebcolorize',  'Colorize'),
        ('Vvebinvert',    'Invert'),
        ('Vvebscan',      'Scan'),
        ('Vvebtile',      'Tile'),
        ('Vvebreflect',   'Reflect'),
        ('Vvebspin',      'Spin'),
        ('Vvebxmirror',   'Xmirror2'),
        ('Vvebymirror',   'Ymirror2'),
        ('Vvebxscroll',   'Xscroll'),
        ('Vvebyscroll',   'Yscroll'),
        ('Vvebpatchmode', 'Patchmode'),
        ('Vvebkeytype',   'Keytype'),
    )
    for src, dst in MAPEO:
        p = getattr(V.par, dst, None)
        if p is None:
            continue
        p.mode = ParMode.EXPRESSION
        p.expr = "op('/project2/show').par.%s.eval()" % src

    # switch de bypass ligado a Vvebon
    sw.par.index.mode = ParMode.EXPRESSION
    sw.par.index.expr = "1 if op('/project2/show').par.Vvebon.eval() else 0"

    # --- Insertar /project1/lzx_vveb entre curcuitBending1 y color_final ---
    #     (si ya estaba insertado otra fuente, la toma como entrada del contenedor)
    actual = COLOR.inputConnectors[0].connections[0].owner if COLOR.inputConnectors[0].connections else None
    if actual is not None and actual.name == 'titulos_sw':      # con show_titulos: VVeb va ANTES de los titulos
        COLOR = actual                                          # (las letras no pasan por el efecto)
        actual = COLOR.inputConnectors[0].connections[0].owner if COLOR.inputConnectors[0].connections else None
    if actual is not None and actual.name == 'fxg_cantidad':
        # con la MEZCLA (setup_mezcla.py): color_final lee el cruce de CANTIDAD DE FX. VVeb va ANTES del cruce,
        # en su entrada "con FX" (1); si se metiera despues, setup_mezcla lo reconecta en circulo -> salida negra
        # (2026-12-02, MIDI_LAB).
        cr = actual
        pre = cr.inputs[1] if len(cr.inputs) > 1 else None
        if pre is C or pre is None:
            pre = op('/project1/curcuitBending1')
        C.inputConnectors[0].connect(pre.outputConnectors[0])
        cr.inputConnectors[1].connect(C.outputConnectors[0])
    elif actual is not None and actual is not C:
        src = actual.outputConnectors[0] if hasattr(actual, 'outputConnectors') and actual.outputConnectors else actual
        C.inputConnectors[0].connect(src)
        COLOR.inputConnectors[0].connect(C.outputConnectors[0])

    # --- CONTROL: MIDI Mix en modo VVEB + valores al Stream Deck (Companion) ---
    # Mientras la pestana VVEB esta abierta (o siempre / nunca, show.Vvebmidimix) las filas 2 y 3 de perillas del
    # MIDI Mix dejan el visual / FX activos y mueven el VVeb, en el orden del Beatstep de Macario Martinez (CH11):
    #   fila 2 (CC 17 21 25 29 47): Hue · Saturacion · Contraste · Width · Center
    #   fila 3 (CC 18 22 26 30 48): Softness · Delay · Rotacion · X · Y
    # Toma suave: una perilla no brinca el valor hasta pasar por donde esta.
    if not hasattr(S.par, 'Vvebmidimix'):
        pg_main.appendMenu('Vvebmidimix', label='MIDI Mix filas 2-3')
        S.par.Vvebmidimix.menuNames = ['pestana', 'siempre', 'nunca']
        S.par.Vvebmidimix.menuLabels = ['Con la pestana VVEB abierta', 'Siempre', 'Nunca']
        S.par.Vvebmidimix = 'pestana'
        S.par.Vvebmidimix.default = 'pestana'
    for n in ('Vvebhue', 'Vvebsat', 'Vvebcontrast', 'Vvebwidth', 'Vvebcenter', 'Vvebzoom', 'Vvebrotation',
              'Vvebx', 'Vveby', 'Vvebdelaytime', 'Vvebsoftness'):
        p = getattr(S.par, n)                      # 0..1: las perillas del Stream Deck suman / restan sin pasarse
        p.min, p.max, p.clampMin, p.clampMax = 0.0, 1.0, True, True

    CTL = r'''# vveb_ctl — MIDI Mix en modo VVEB y valores al Stream Deck (lo escribe modulos/lzx_vveb/instalar.py)
PERILLAS = {'ch1ctrl17': 'Vvebhue', 'ch1ctrl21': 'Vvebsat', 'ch1ctrl25': 'Vvebcontrast', 'ch1ctrl29': 'Vvebwidth',
            'ch1ctrl47': 'Vvebcenter', 'ch1ctrl18': 'Vvebsoftness', 'ch1ctrl22': 'Vvebdelaytime',
            'ch1ctrl26': 'Vvebrotation', 'ch1ctrl30': 'Vvebx', 'ch1ctrl48': 'Vveby'}
VENTANA = 0.04      # toma suave: la perilla agarra el parametro cuando pasa a esta distancia


def S():
    return op('/project2/show')


def activo():
    """MIDI Mix filas 2-3 = VVeb? (lo leen vis_knobs_exec / fx_knobs_exec para apagarse)."""
    m = S().par.Vvebmidimix.eval()
    if m == 'siempre':
        return True
    if m == 'nunca':
        return False
    u = op('/project2/ui_perform')
    t = u.fetch('tab_show', '', search=False) if u is not None else ''
    return t == 'vveb' or (t == 'fxg' and u.fetch('fxg_sel', '', search=False) == 'vveb')


def on_knob(canal, val):
    a = activo()
    if parent().fetch('modo', None, search=False) != a:     # se entro o se salio del modo: toma suave de nuevo
        parent().store('modo', a)
        soltar()
    if not a or canal not in PERILLAS:
        return
    p = getattr(S().par, PERILLAS[canal])
    v = min(max(val / 127.0, 0.0), 1.0)
    agarrada = parent().fetch('agarradas', {}, search=False)
    if not agarrada.get(canal):
        if abs(v - float(p.eval())) > VENTANA:
            return
        agarrada[canal] = True
        parent().store('agarradas', agarrada)
    p.val = v


def soltar():
    """Al entrar o salir del modo: las perillas vuelven a tomar suave."""
    parent().store('agarradas', {})


def avisar(par):
    """Valor de un parametro VVeb a Companion (variable vveb_<nombre>): % en los continuos, ON en los toggles."""
    o = op('cmp_out')
    if o is None:
        return
    v = par.eval()
    txt = ('ON' if v else '') if par.isToggle else ('%d%%' % round(float(v) * 100) if par.isFloat else str(v))
    try:
        o.sendOSC('/custom-variable/vveb_%s/value' % par.name[4:].lower(), [txt])
    except Exception:
        pass


def avisar_todo():
    for g in S().customPages:
        if g.name in ('VVeb', 'VVebmodos'):
            for p in g.pars:
                if p.name.startswith('Vveb') and not p.isPulse and p.style != 'Header':
                    avisar(p)
'''
    lib2 = nuevo(C, textDAT, 'vveb_ctl', -400, -300)
    lib2.text = CTL
    mm = nuevo(C, selectCHOP, 'midimix_in', -400, -450)
    mm.par.chops = '/project2/midi_midiin1'
    mm.par.channames = ' '.join(lib2.module.PERILLAS.keys())
    mx = nuevo(C, chopexecuteDAT, 'midimix_exec', -200, -450)
    mx.par.chop = mm.name
    mx.par.valuechange = True
    for pn in ('offtoon', 'ontooff', 'whileon', 'whileoff'):
        if hasattr(mx.par, pn):
            setattr(mx.par, pn, False)
    mx.text = ("def onValueChange(channel, sampleIndex, val, prev):\n"
               "    op('vveb_ctl').module.on_knob(channel.name, val)\n"
               "    return\n")
    # mientras manda VVeb, las filas 2-3 no mueven el visual / FX (sus exec se apagan solos)
    apaga = "not (op('/project1/lzx_vveb/vveb_ctl') is not None and op('/project1/lzx_vveb/vveb_ctl').module.activo())"
    for n in ('vis_knobs_exec', 'fx_knobs_exec'):
        o = op('/project2/' + n)
        if o is not None:
            o.par.active.expr = apaga
    # valores al Stream Deck: Companion en esta compu, su puerto OSC (proyecto.json -> companion.companion_escucha)
    import json as _json
    _pj = project.folder + '/proyecto.json'
    _port = 12321
    if os.path.exists(_pj):
        _port = int(_json.load(open(_pj, encoding='utf-8')).get('companion', {}).get('companion_escucha', 12321))
    co = nuevo(C, oscoutDAT, 'cmp_out', -200, -300)
    co.par.address = '127.0.0.1'
    co.par.port = _port
    fd = nuevo(C, parameterexecuteDAT, 'vveb_avisos', 0, -300)
    fd.par.op = S.path
    fd.par.pars = 'Vveb*'
    fd.par.valuechange = True
    fd.text = ("def onValueChange(par, prev):\n"
               "    m = op('vveb_ctl').module\n"
               "    if par.name == 'Vvebmidimix':\n"
               "        m.soltar()\n"
               "    m.avisar(par)\n"
               "    return\n")
    lib2.module.avisar_todo()

    # --- UI legible: secciones con titulo ---
    exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
    secciones(S, 'VVeb', [
        ('Hvvebshow',  'En show',   ['Vvebon', 'Vvebfreeze', 'Vvebclear', 'Vvebpreview', 'Vvebmidimix']),
        ('Hvvebcolor', 'Color',     ['Vvebhue', 'Vvebsat', 'Vvebcontrast']),
        ('Hvvebkey',   'Key',       ['Vvebwidth', 'Vvebcenter']),
        ('Hvvebforma', 'Forma',     ['Vvebzoom', 'Vvebrotation', 'Vvebx', 'Vveby']),
        ('Hvvebfb',    'Feedback',  ['Vvebdelaytime', 'Vvebsoftness']),
    ])
    secciones(S, 'VVebmodos', [
        ('Hvvebsim', 'Simetria',   ['Vvebxmirror', 'Vvebymirror', 'Vvebreflect', 'Vvebtile']),
        ('Hvvebmov', 'Movimiento', ['Vvebspin', 'Vvebxscroll', 'Vvebyscroll', 'Vvebscan']),
        ('Hvvebcol', 'Color y key', ['Vvebcolorize', 'Vvebinvert', 'Vvebpatchmode', 'Vvebkeytype']),
    ])

    print('[ok] /project1/lzx_vveb insertado entre curcuitBending1 y color_final | Vvebon=%s' % S.par.Vvebon.eval())
