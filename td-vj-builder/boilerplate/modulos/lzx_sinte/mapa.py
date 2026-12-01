# mapa.py — MAPA DEL MIDI MIX del SINTE: un dibujo del aparato con lo que hace cada control y su valor en vivo.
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
    ('MEZCLA', ['Modo', 'Pliegue', 'Escalones'], 'Contraste', 'Invertir', None),
    ('KEY', ['Umbral', 'Suavidad', 'Bandas'], 'Cuanto key', 'Keyinv', None),
    ('COLOR', ['Tono', 'Ciclo', 'Color / luma'], 'Brillo', 'Invpaleta', None),
    ('FEEDBACK', ['Zoom', 'Giro', 'Corrimiento'], 'Cantidad', None, 'Resetfb'),
]
MAPA_PARS = [['Freq1', 'Vel1', 'Fold1', 'Nivel1'], ['Freq2', 'Vel2', 'Fold2', 'Nivel2'],
             ['Freq3', 'Vel3', 'Fold3', 'Nivel3'], ['Freq4', 'Vel4', 'Fold4', 'Nivel4'],
             ['Modo', 'Foldfinal', 'Escalones', 'Contraste'], ['Umbral', 'Suavidad', 'Bandas', 'Key'],
             ['Tono', 'Ciclo', 'Colormix', 'Brillo'], ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant']]

# etiquetas: Script DAT que se recalcula solo cuando cambia algo que lee (menus, estado del MIDI Mix)
MAPA_SCRIPT = r'''# mapa_txt / mapa_tit — etiquetas del mapa del MIDI Mix (lo escribe modulos/lzx_sinte/mapa.py)
COLS = %r
CORTO = {'nada': 'NO', 'lfo': 'LFO', 'graves': 'GRAVES', 'horizontal': 'H', 'vertical': 'V', 'radial': 'RAD',
         'polar': 'POL', 'diamante': 'DIAM', 'diagonal': 'DIAG'}
TITULO = %r


def _cx(c):
    return 20 + 90 + c * 180


def _pon(s, txt, x, y, fs):
    s.appendRow([txt, int(x - len(txt) * fs * 0.31), int(y)])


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
        estado = 'MANDA EL SINTE' if manda else ('EN ESPERA: el SINTE no esta al aire' if m == 'aire' else 'APAGADO (MIDI Mix = nunca)')
        s.appendRow(['MIDI MIX  >  SINTE   ' + estado, 30, 842])
        pr = b.par.Preset.menuLabels[b.par.Preset.menuIndex] if b.par.Preset.menuIndex > 0 else 'sin preset'
        s.appendRow(['BANK < >  preset    SOLO  aleatorio    |  ' + pr.upper(), 860, 842])
        for c, (h, kn, fd, mu, rc) in enumerate(COLS):
            _pon(s, '%%d %%s' %% (c + 1, h), _cx(c), 765, 20)
        _pon(s, 'MASTER', _cx(8), 765, 20)
        return
    for c, (h, kn, fd, mu, rc) in enumerate(COLS):
        for f, t in enumerate(kn):
            if t == 'Modo':
                t = 'Modo ' + b.par.Modo.menuLabels[b.par.Modo.menuIndex].split(' ')[0].upper()
            _pon(s, t, _cx(c), 680 - 120 * f - 62, 17)
        _pon(s, fd.upper(), _cx(c), 32, 17)
        if mu:
            p = getattr(b.par, mu)
            t = ('MOD ' + CORTO.get(p.eval(), p.eval())) if p.isMenu else ('INVERTIR' if mu == 'Invertir' else 'INV KEY' if mu == 'Keyinv' else 'INV PALETA')
            _pon(s, t, _cx(c), 339, 15)
        else:
            _pon(s, '-', _cx(c), 339, 15)
        if rc:
            p = getattr(b.par, rc)
            t = ('RAMPA ' + CORTO.get(p.eval(), p.eval())) if p.isMenu else 'RESET FB'
            _pon(s, t, _cx(c), 294, 15)
        else:
            _pon(s, '-', _cx(c), 294, 15)
    _pon(s, 'NIVEL', _cx(8), 32, 17)
    return
'''


def _norm_expr(comp, n):
    p = getattr(comp.par, n)
    if p.isMenu:
        return "parent().par.%s.menuIndex / %d" % (n, max(len(p.menuNames) - 1, 1))
    if p.isToggle:
        return "float(parent().par.%s)" % n
    return "(parent().par.%s - %r) / %r" % (n, float(p.normMin), float(max(p.normMax - p.normMin, 1e-6)))


def construir_mapa(comp):
    T = tdvj_core
    # fondo
    pix, _ = T._shader_dat(comp, 'mapa_frag', 'modulos/lzx_sinte/midimix.frag', 600, -900)
    g = T._new(comp, glslTOP, 'mapa_fondo', 800, -900)
    g.par.pixeldat = pix.name
    g.par.outputresolution = 'custom'
    g.par.resolutionw, g.par.resolutionh = MAPA_W, MAPA_H
    specs = [('u_res', [MAPA_W, MAPA_H])]
    for c, pars in enumerate(MAPA_PARS):
        specs.append(('u_k%d' % c, [_norm_expr(comp, n) for n in pars]))
    mute_on = []
    for h, kn, fd, mu, rc in MAPA_COL:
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
    for nombre, titulo, x, fs, rgb in (('mapa_txt', None, 1000, 17, (0.62, 0.62, 0.66)),
                                       ('mapa_tit', True, 1150, 20, (0.95, 0.95, 0.96))):
        sd = T._new(comp, scriptDAT, nombre + '_dat', x, -1050)
        cb = T._new(comp, textDAT, nombre + '_cb', x, -1200)
        cb.text = MAPA_SCRIPT % (MAPA_COL, bool(titulo))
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
    pnl.par.w, pnl.par.h = MAPA_W // 2, MAPA_H // 2
    pnl.par.top = '../mapa_midimix'
    w = T._new(comp, windowCOMP, 'mapa_ventana', 1800, -900)
    w.par.winop = pnl.path
    w.par.winw, w.par.winh = MAPA_W // 2, MAPA_H // 2
    w.par.title = 'MIDI MIX  >  SINTE'
    return n
