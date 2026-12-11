# mapa.py — MAPA DEL MIDI MIX de un instrumento (MAINBOW, RUTT/ETRA): el aparato con lo que hace cada control y su valor.
# construir_mapa(comp, inst): inst = dict(cols=, pars=, botones=, nombre=) del instrumento; None = MAINBOW.
# En cols una perilla '@Param' muestra la opcion puesta del menu Param (p. ej. la entrada del RUTT/ETRA).
# Lo llama sinte.py al construir. Nodos dentro de la base: mapa_fondo (GLSL) + mapa_txt / mapa_tit (etiquetas)
# -> mapa_midimix (TOP) -> mapa_panel + mapa_ventana. Pagina Sinte -> "Ver mapa del MIDI Mix" abre la ventana.
# Lo que se mueve en el MIDI Mix se ilumina un momento. Gris = el MIDI Mix no esta tocando el SINTE ahora.
MAPA_W, MAPA_H = 1640, 880
# (encabezado, [perilla 1, 2, 3], fader, mute, rec) — mismo orden que COLUMNAS de sinte_ctl.py
MAPA_COL = [
    ('GEN A', ['Frecuencia', 'Velocidad', 'Fold'], 'Nivel', 'Cv1', 'Rampa1'),
    ('GEN B', ['Frecuencia', 'Velocidad', 'Fold'], 'Nivel', 'Cv2', 'Rampa2'),
    ('GEN C', ['Frecuencia', 'Velocidad', 'Fold'], 'Nivel', 'Cv3', 'Rampa3'),
    ('GEN D', ['Frecuencia', 'Velocidad', 'Fold'], 'Nivel', 'Cv4', 'Rampa4'),
    ('MEZCLA', ['Modo', 'Pliegue', 'Escalones'], 'Contraste', 'Invertir', 'Resetfases'),
    ('KEY', ['Umbral', 'Suavidad', 'Bandas'], 'Cantidad', 'Keyinv', None),
    ('COLOR', ['Tono', 'Ciclo', 'Color/luma'], 'Brillo', 'Invpaleta', None),
    ('FEEDBACK', ['Zoom', 'Giro', 'Corrimiento'], 'Cantidad', None, 'Resetfb'),
]
MAPA_PARS = [['Freq1', 'Vel1', 'Fold1', 'Nivel1'], ['Freq2', 'Vel2', 'Fold2', 'Nivel2'],
             ['Freq3', 'Vel3', 'Fold3', 'Nivel3'], ['Freq4', 'Vel4', 'Fold4', 'Nivel4'],
             ['Modo', 'Foldfinal', 'Escalones', 'Contraste'], ['Umbral', 'Suavidad', 'Bandas', 'Key'],
             ['Tono', 'Ciclo', 'Colormix', 'Brillo'], ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant']]
# texto de los botones que no son menu (toggle / pulso); caben ~9 letras
MAPA_BOTONES = {'Invertir': 'INVERTIR', 'Keyinv': 'INV KEY', 'Invpaleta': 'INV PAL', 'Resetfb': 'RESET FB',
                'Resetfases': 'REINICIAR'}

# etiquetas: Script DAT que se recalcula solo cuando cambia algo que lee (menus, estado del MIDI Mix)
MAPA_SCRIPT = r'''# mapa_txt / mapa_tit — etiquetas del mapa del MIDI Mix (lo escribe modulos/lzx_sinte/mapa.py)
COLS = %r
# botones: caben ~9 letras en su caja (2026-12-02: "MOD GRAVES" / "RAMPA DIAG" se salian y se encimaban)
CORTO = {'nada': 'SIN MOD', 'lfo': 'LFO', 'graves': 'GRAVES', 'horizontal': 'HORIZ', 'vertical': 'VERTICAL',
         'radial': 'RADIAL', 'polar': 'POLAR', 'diamante': 'DIAMANTE', 'diagonal': 'DIAGONAL'}
TITULO = %r
BOTONES = %r
NOMBRE = %r
# etiquetas que cambian con un menu (VIDEOMANCER: con el programa): (menu, {parametro: [una por opcion]}); una entrada
# que es lista = las opciones de ESE parametro (un switch de varios modos). En cols la perilla o el fader va como '#Param'.
DIN = %r
FS = 22 if TITULO else 20   # letra de cada capa (mapa_tit / mapa_txt): la misma que pone construir_mapa
# (2026-12-02: de 17 a 20, pedido del usuario; mas grande ya no cabe en columnas de 180 px: DIAGONAL, CONTRASTE)


def _cx(c):
    return 20 + 90 + c * 180


def _din(k):
    if not DIN or k not in DIN[1]:
        return None
    t = DIN[1][k][getattr(parent().par, DIN[0]).menuIndex]
    if isinstance(t, (list, tuple)):
        t = t[getattr(parent().par, k).menuIndex %% len(t)]
    return t


def _pon(s, txt, x, y, fs=FS):
    k = 0.40 if txt.upper() == txt else 0.355      # medio ancho por letra (medido); mayusculas mas anchas
    s.appendRow([txt, int(x - len(txt) * fs * k), int(y)])


def onCook(scriptOp):
    s = scriptOp
    s.clear()
    s.appendRow(['text', 'x', 'y'])
    b = parent()
    if TITULO:
        try:
            manda = op('sinte_ctl').module.manda('knobs')
        except Exception:
            manda = False
        m = b.par.Midimix.eval()
        estado = 'MANDA AQUI' if manda else ('EN ESPERA: no esta al aire' if m == 'aire' else 'APAGADO (MIDI Mix = nunca)')
        s.appendRow(['MIDI MIX  >  %%s    %%s' %% (NOMBRE, estado), 30, 838])
        der = 'BANK < >  preset     SOLO  aleatorio'       # el nombre del preset sale abajo en la UI
        s.appendRow([der, int(1615 - len(der) * FS * 0.74), 838])
        for c, (h, kn, fd, mu, rc) in enumerate(COLS):
            _pon(s, '%%d %%s' %% (c + 1, h), _cx(c), 762)
        _pon(s, 'MASTER', _cx(8), 762)
        return
    for c, (h, kn, fd, mu, rc) in enumerate(COLS):
        for f, t in enumerate(kn):
            if t == 'Modo':                       # la perilla dice el modo que esta puesto
                t = b.par.Modo.menuLabels[b.par.Modo.menuIndex].split(' (')[0]
                t = 'Cuadrantes' if t.startswith('4 ') else t
            elif t.startswith('@'):              # perilla de menu: dice la opcion puesta
                p = getattr(b.par, t[1:])
                t = p.menuLabels[p.menuIndex].split(' (')[0]
            elif t.startswith('#'):              # etiqueta que cambia con el programa
                t = _din(t[1:]) or '-'
            _pon(s, t, _cx(c), 690 - 145 * f - 70)
        _pon(s, ((_din(fd[1:]) or '-') if fd.startswith('#') else fd).upper(), _cx(c), 30)
        if mu:
            p = getattr(b.par, mu)
            t = _din(mu) or (CORTO.get(p.eval(), p.eval()) if p.isMenu and mu not in BOTONES else BOTONES.get(mu, mu.upper()))
            _pon(s, t, _cx(c), 281)
        else:
            _pon(s, '-', _cx(c), 281)
        if rc:
            p = getattr(b.par, rc)
            t = _din(rc) or (CORTO.get(p.eval(), p.eval()) if p.isMenu and rc not in BOTONES else BOTONES.get(rc, rc.upper()))
            _pon(s, t, _cx(c), 236)
        else:
            _pon(s, '-', _cx(c), 236)
    _pon(s, 'NIVEL', _cx(8), 30)
    return
'''


def _norm_expr(comp, n):
    if not n or getattr(comp.par, n, None) is None:           # control sin uso: el dibujo lo deja apagado
        return '-1'
    p = getattr(comp.par, n)
    ctl = comp.op('sinte_ctl')
    if not p.isMenu and not p.isToggle and ctl is not None and n in getattr(ctl.module, 'CURVAS', {}):
        return "op('sinte_ctl').module.perilla(%r)" % n       # perilla con curva: el dibujo sigue a la perilla fisica
    if p.isMenu:
        return "parent().par.%s.menuIndex / %d" % (n, max(len(p.menuNames) - 1, 1))
    if p.isToggle:
        return "float(parent().par.%s)" % n
    return "(parent().par.%s - %r) / %r" % (n, float(p.normMin), float(max(p.normMax - p.normMin, 1e-6)))


def construir_mapa(comp, inst=None):
    inst = inst or {}
    cols = inst.get('cols', MAPA_COL)
    cpars = inst.get('pars', MAPA_PARS)
    botones = dict(MAPA_BOTONES, **inst.get('botones', {}))
    nombre_inst = inst.get('nombre', 'MAINBOW')
    T = tdvj_core
    # fondo
    pix, _ = T._shader_dat(comp, 'mapa_frag', 'modulos/lzx_sinte/midimix.frag', 600, -900)
    g = T._new(comp, glslTOP, 'mapa_fondo', 800, -900)
    g.par.pixeldat = pix.name
    g.par.outputresolution = 'custom'
    g.par.resolutionw, g.par.resolutionh = MAPA_W, MAPA_H
    specs = [('u_res', [MAPA_W, MAPA_H])]
    for c, pars in enumerate(cpars):
        specs.append(('u_k%d' % c, [_norm_expr(comp, n) for n in pars]))
    mute_on = []
    for h, kn, fd, mu, rc in cols:
        if mu is None:
            mute_on.append('0')
        elif getattr(comp.par, mu).isMenu:
            mute_on.append("float(parent().par.%s.menuIndex > 0)" % mu)
        else:
            mute_on.append("float(parent().par.%s)" % mu)
    specs.append(('u_m0', mute_on[:4]))
    specs.append(('u_m1', mute_on[4:]))
    specs.append(('u_r0', [0, 0, 0, 0]))
    specs.append(('u_r1', [0, 0, 0, 0]))
    specs.append(('u_master', [_norm_expr(comp, 'Intensity')]))
    specs.append(('u_activo', ["float(op('sinte_ctl').module.manda('knobs')) + 0 * absTime.frame"]))
    specs.append(('u_ult', ["parent().fetch('ult', (-1, -1))[0]", "parent().fetch('ult', (-1, -1))[1]",
                            "absTime.seconds - parent().fetch('ult_t', -100.0)"]))
    T.bind_vectors(g, specs)
    # etiquetas
    tops = []
    for nombre, titulo, x, fs, rgb in (('mapa_txt', None, 1000, 20, (0.70, 0.70, 0.74)),
                                       ('mapa_tit', True, 1150, 22, (0.95, 0.95, 0.96))):
        sd = T._new(comp, scriptDAT, nombre + '_dat', x, -1050)
        cb = T._new(comp, textDAT, nombre + '_cb', x, -1200)
        cb.text = MAPA_SCRIPT % (cols, bool(titulo), botones, nombre_inst, inst.get('din'))
        sd.par.callbacks = cb.name
        t = T._new(comp, textTOP, nombre, x, -900)
        t.par.outputresolution = 'custom'
        t.par.resolutionw, t.par.resolutionh = MAPA_W, MAPA_H
        t.par.specdat = sd.name
        t.par.fontsizex = fs
        t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = rgb
        t.par.bgalpha = 0
        tops.append(t)
    comp_top = T._new(comp, compositeTOP, 'mapa_comp', 1350, -900)
    comp_top.par.operand = 'over'
    for i, o in enumerate(tops[::-1] + [g]):        # arriba: titulos, etiquetas; abajo: el dibujo
        comp_top.inputConnectors[i].connect(o)
    n = T._new(comp, nullTOP, 'mapa_midimix', 1500, -900)
    n.inputConnectors[0].connect(comp_top)
    # ventana
    pnl = T._new(comp, containerCOMP, 'mapa_panel', 1650, -900)
    VW, VH = int(MAPA_W * 0.8), int(MAPA_H * 0.8)     # 1312 x 704: grande y cabe en una pantalla de 1080 con su barra
    pnl.par.w, pnl.par.h = VW, VH
    pnl.par.top = n.name                 # hermano del panel (con '../mapa_midimix' no lo hallaba: ventana en negro)
    # la ventana tambien SE TOCA, igual que el mapa de la UI (mientras este instrumento este al aire)
    tq = T._new(comp, panelexecuteDAT, 'mapa_toque', 1650, -1050)
    tq.par.panels = pnl.name
    tq.par.panelvalue = 'lselect u v'
    tq.par.offtoon = True
    tq.par.ontooff = True
    tq.par.valuechange = True
    tq.text = ("# ventana del mapa del MIDI Mix (modulos/lzx_sinte/mapa.py): tocar / arrastrar = mover ese control\n"
               "def _m():\n"
               "    d = op('/project2/ui_perform/uimod_sinte')\n"
               "    return d.module if d is not None and d.module.instrumento() == parent() else None\n\n"
               "def onOffToOn(panelValue):\n"
               "    m = _m()\n"
               "    if m and panelValue.name == 'lselect':\n"
               "        p = panelValue.owner.panel\n"
               "        m.tocar(p.u.val, p.v.val, True)\n"
               "    return\n\n"
               "def onOnToOff(panelValue):\n"
               "    m = _m()\n"
               "    if m and panelValue.name == 'lselect':\n"
               "        m.soltar_toque()\n"
               "    return\n\n"
               "def onValueChange(panelValue, prev):\n"
               "    m = _m()\n"
               "    if m and panelValue.name in ('u', 'v') and panelValue.owner.panel.lselect.val:\n"
               "        p = panelValue.owner.panel\n"
               "        m.tocar(p.u.val, p.v.val, False)\n"
               "    return\n")
    w = T._new(comp, windowCOMP, 'mapa_ventana', 1800, -900)
    w.par.winop = pnl.path
    w.par.winw, w.par.winh = VW, VH              # antes a la mitad (820 x 440) y en negro
    w.par.title = 'MIDI MIX  >  ' + nombre_inst
    w.par.justifyh, w.par.justifyv = 'center', 'center'      # abajo a la izquierda la tapaba la barra de Windows
    return n
