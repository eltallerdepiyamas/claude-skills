# sinte.py — SINTE (modulo lzx_sinte): instrumento de sintesis de video en una base de visuales.
# Lo usan builders/visuales/setup_baseN_sinte.py (que escribe instalar.py) y build_all.py:
#   exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read()); construir('base5')
# Paginas de la base: Visual (los 5 de siempre) · Sinte (presets y MIDI Mix) · GenAB · GenCD · Proceso · Audio.
# El MIDI Mix entero (24 perillas, 8 faders, botones) toca el SINTE mientras esta AL AIRE (o siempre / nunca).
import sys, importlib, os, json
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core
importlib.reload(tdvj_core)
T = tdvj_core
CARPETA_SINTE = project.folder + '/modulos/lzx_sinte'
# Nombre que se ve (2026-12-02, regla de nombres sin ambiguedad: hay mas de un instrumento). Por dentro sigue
# siendo el modulo lzx_sinte. Otros instrumentos (lzx_rutt_etra) hacen exec de este archivo y cambian:
NOMBRE = 'Mainbow'
CTL_EXTRA = None          # archivo .py que se pega al final de sinte_ctl (sobrescribe columnas, curvas, aleatorio...)
MAPA_INST = None          # dict(cols, pars, botones) para el mapa del MIDI Mix; None = el del MAINBOW
CLASE = 'generador'       # 'generador' = hace su imagen · 'procesador' = trabaja sobre video (camaras): la UI los separa
PULSOS_EXTRA = ''         # pulsos propios que tambien atiende sinte_ctl.boton()

RAMPAS = (['horizontal', 'vertical', 'radial', 'polar', 'diamante', 'diagonal'],
          ['Horizontal', 'Vertical', 'Radial (circulos)', 'Polar (rayos)', 'Diamante', 'Diagonal'])
ONDAS = (['seno', 'triangulo', 'sierra', 'cuadrada'], ['Seno', 'Triangulo', 'Sierra', 'Cuadrada'])
CVS = (['nada', 'lfo', 'graves'], ['Nada', 'LFO lento', 'Graves (low)'])
MODOS = (['suma', 'multiplica', 'max', 'xor', 'diferencia', 'cuadrantes'],
         ['Suma', 'Multiplica', 'Max (NAM)', 'XOR (bits)', 'Diferencia', '4 cuadrantes'])
LETRAS = 'ABCD'

FIVE = [
    ('Intensity', 'u_intensity', 0.0, 1.5, 1.0, 'Nivel'),
    ('Speed', 'u_speed', 0.0, 3.0, 1.0, 'Velocidad general'),
    ('Foldfinal', 'u_pliegue', 0.0, 1.0, 0.0, 'Pliegue final'),
    ('Tono', 'u_tono', 0.0, 1.0, 0.0, 'Tono (paleta)'),
    ('Escala', 'u_escala', 0.25, 4.0, 1.0, 'Escala (frecuencias)'),
]
COLORES = [('Color1', 'u_color1', (1.0, 0.12, 0.22)),
           ('Color2', 'u_color2', (0.43, 0.77, 0.60)),
           ('Color3', 'u_color3', (0.05, 0.05, 0.08))]

# continuos del instrumento: (nombre, etiqueta, min, max, default)
def _gen(i):
    return [('Freq%d' % i, 'Frecuencia (ciclos)', 0.5, 32.0, [3.0, 5.0, 2.0, 8.0][i - 1]),
            ('Vel%d' % i, 'Velocidad', -2.0, 2.0, [0.1, -0.07, 0.05, 0.0][i - 1]),
            ('Fold%d' % i, 'Fold', 0.0, 1.0, 0.0),
            ('Nivel%d' % i, 'Nivel', 0.0, 1.0, [1.0, 0.6, 0.0, 0.0][i - 1]),
            ('Fm%d' % i, 'FM (cuanto lo mueve el anterior)', 0.0, 3.0, [0.0, 0.4, 0.4, 0.4][i - 1])]


PROCESO = [('Escalones', 'Escalones (0 = liso)', 0.0, 16.0, 0.0),
           ('Contraste', 'Contraste', 0.3, 3.0, 1.0),
           ('Umbral', 'Umbral', 0.0, 1.0, 0.5),
           ('Suavidad', 'Suavidad', 0.001, 0.3, 0.05),
           ('Bandas', 'Bandas (0-1 = key simple)', 0.0, 12.0, 0.0),
           ('Key', 'Cuanto key', 0.0, 1.0, 0.0),
           ('Ciclo', 'Ciclo de paleta', 0.25, 4.0, 1.0),
           ('Brillo', 'Brillo', 0.0, 1.5, 1.0),
           ('Colormix', 'Color (0 = luma)', 0.0, 1.0, 1.0),
           ('Fbcant', 'Cantidad', 0.0, 0.98, 0.0),
           ('Fbzoom', 'Zoom', 0.9, 1.1, 1.01),
           ('Fbrot', 'Giro', -0.1, 0.1, 0.0),
           ('Fbcorr', 'Corrimiento de color', 0.0, 1.0, 0.0)]


def _p(comp, n):
    return getattr(comp.par, n)


def pagina_instrumento(comp, extra=()):
    """Pagina Sinte (la de cualquier instrumento): presets, guardar, MIDI Mix, lectura. extra = [(nombre, etiqueta)]
    pulsos propios del instrumento (van despues de Aleatorio)."""
    hdr = T._header
    pg = T.page(comp, 'Sinte')
    hdr(pg, 'Hspreset', 'PRESET')
    T.menu_par(pg, 'Preset', 'Preset', ['ninguno'], ['(ninguno)'], 'ninguno')
    T.pulse_par(pg, 'Presetant', 'Anterior (BANK <)')
    T.pulse_par(pg, 'Presetsig', 'Siguiente (BANK >)')
    T.pulse_par(pg, 'Aleatorio', 'Aleatorio (SOLO)')
    for n, lab in extra:
        T.pulse_par(pg, n, lab)
    hdr(pg, 'Hsguardar', 'GUARDAR')
    p, nuevo = T._upsert(pg, 'Str', 'Nombre', 'Nombre del preset')
    T.pulse_par(pg, 'Guardar', 'Guardar preset')
    hdr(pg, 'Hsmidi', 'MIDI MIX')
    T.menu_par(pg, 'Midimix', 'El MIDI Mix toca esto', ['aire', 'siempre', 'nunca'],
               ['Cuando esta AL AIRE', 'Siempre', 'Nunca'], 'aire')
    T.menu_par(pg, 'Faders', 'Faders 1-8', ['sinte', 'mezcla'],
               ['De este instrumento', 'Siguen en la MEZCLA'], 'sinte')
    T.pulse_par(pg, 'Vermapa', 'Ver mapa del MIDI Mix')
    hdr(pg, 'Hslectura', 'LECTURA')
    p, nuevo = T._upsert(pg, 'Str', 'Ultimo', 'Ultimo control')
    p.readOnly = True
    T.prune_and_sort(pg, ['Hspreset', 'Preset', 'Presetant', 'Presetsig', 'Aleatorio'] + [n for n, _ in extra] +
                     ['Hsguardar', 'Nombre', 'Guardar', 'Hsmidi', 'Midimix', 'Faders', 'Vermapa', 'Hslectura', 'Ultimo'])


def paginas(comp):
    """Crea / pone al dia las paginas propias (conserva valores)."""
    hdr = T._header
    pagina_instrumento(comp, [('Resetfases', 'Reiniciar generadores (REC 5)')])
    # ---- Generadores ----
    for nombre_pg, gens in (('GenAB', (1, 2)), ('GenCD', (3, 4))):
        pg = T.page(comp, nombre_pg)
        keep = []
        for i in gens:
            h = 'Hgen%d' % i
            hdr(pg, h, 'GENERADOR %s  (columna %d del MIDI Mix)' % (LETRAS[i - 1], i))
            T.menu_par(pg, 'Rampa%d' % i, 'Rampa (REC ARM)', RAMPAS[0], RAMPAS[1], RAMPAS[0][[0, 2, 1, 4][i - 1]])
            T.menu_par(pg, 'Onda%d' % i, 'Onda', ONDAS[0], ONDAS[1], ONDAS[0][[0, 1, 0, 3][i - 1]])
            keep += [h, 'Rampa%d' % i, 'Onda%d' % i]
            for n, lab, mn, mx, d in _gen(i):
                T.float_par(pg, n, lab, mn, mx, d)
                keep.append(n)
            T.menu_par(pg, 'Cv%d' % i, 'Modula (MUTE)', CVS[0], CVS[1], 'nada')
            keep.append('Cv%d' % i)
        T.prune_and_sort(pg, keep)
    # ---- Proceso ----
    pg = T.page(comp, 'Proceso')
    hdr(pg, 'Hpmezcla', 'MEZCLA  (columna 5)')
    T.menu_par(pg, 'Modo', 'Modo', MODOS[0], MODOS[1], 'suma')
    T.toggle_par(pg, 'Invertir', 'Invertir (MUTE 5)', False)
    keep = ['Hpmezcla', 'Modo', 'Invertir']
    secciones = {'Escalones': None, 'Umbral': ('Hpkey', 'KEY  (columna 6)'),
                 'Ciclo': ('Hpcolor', 'COLOR  (columna 7)'), 'Fbcant': ('Hpfb', 'FEEDBACK  (columna 8)')}
    for n, lab, mn, mx, d in PROCESO:
        s = secciones.get(n)
        if s:
            hdr(pg, s[0], s[1])
            keep.append(s[0])
        T.float_par(pg, n, lab, mn, mx, d)
        keep.append(n)
        if n == 'Key':
            T.toggle_par(pg, 'Keyinv', 'Invertir key (MUTE 6)', False)
            keep.append('Keyinv')
        if n == 'Colormix':
            T.toggle_par(pg, 'Invpaleta', 'Invertir paleta (MUTE 7)', False)
            keep.append('Invpaleta')
    T.prune_and_sort(pg, keep)
    for n in ('Bandas', 'Escalones'):
        _p(comp, n).normMin = 0
    comp.store('ui_paginas', ('Sinte', 'GenAB', 'GenCD', 'Proceso'))


def uniforms(comp):
    """extra() de build_visual: crea las paginas y devuelve los uniforms vec4 del instrumento."""
    paginas(comp)
    P = 'parent().par.'
    specs = []
    for i in range(1, 5):
        specs.append(('u_g%d' % i, [P + 'Freq%d' % i, P + 'Vel%d' % i, P + 'Fold%d' % i, P + 'Nivel%d' % i]))
        specs.append(('u_t%d' % i, [P + 'Rampa%d.menuIndex' % i, P + 'Onda%d.menuIndex' % i, P + 'Fm%d' % i,
                                    P + 'Cv%d.menuIndex' % i]))
    specs.append(('u_mezcla', [P + 'Modo.menuIndex', P + 'Escalones', P + 'Contraste', 'float(%sInvertir)' % P]))
    specs.append(('u_key', [P + 'Umbral', P + 'Suavidad', P + 'Bandas',
                            '%sKey * (-1 if %sKeyinv else 1)' % (P, P)]))     # negativo = key invertido
    specs.append(('u_col', [P + 'Ciclo', P + 'Brillo', P + 'Colormix', 'float(%sInvpaleta)' % P]))
    specs.append(('u_fb', [P + 'Fbcant', P + 'Fbzoom', P + 'Fbrot', P + 'Fbcorr']))
    specs.append(('u_fase', ["op('fases')['f%d']" % i for i in range(1, 5)]))
    _fases(comp)
    _control(comp)
    return specs


def _fases(comp):
    """Fase de cada generador ACUMULADA (fase += velocidad x velocidad general x dt), no u_time x velocidad: con
    absTime en miles de segundos, mover la perilla de velocidad (o el audio en la velocidad general) brincaba cientos
    de ciclos y los generadores "avanzaban como locos" (2026-12-02). construir() le pone la velocidad general."""
    k = T._new(comp, constantCHOP, 'fases_vel', -600, -950)
    for i in range(1, 5):
        getattr(k.par, 'name%d' % (i - 1)).val = 'f%d' % i
        getattr(k.par, 'value%d' % (i - 1)).expr = 'parent().par.Vel%d' % i
    s = T._new(comp, speedCHOP, 'fases', -400, -950)
    s.inputConnectors[0].connect(k)
    s.par.limittype = 'loop'                  # vuelta entera de ciclos: no se nota y no pierde precision
    s.par.min, s.par.max = -1000, 1000
    s.par.resetonstart = False
    return s


def _fases_velocidad(comp):
    """fases_vel = Vel_i x la velocidad general que ya recibe el shader (u_speed: slider + audio)."""
    g = comp.op('glsl1')
    k = comp.op('fases_vel')
    if g is None or k is None:
        return
    blk = next((i for i in range(g.seq.vec.numBlocks) if getattr(g.par, 'vec%dname' % i).eval() == 'u_speed'), None)
    mult = (" * op('glsl1').par.vec%dvaluex" % blk) if blk is not None else ' * parent().par.Speed'
    for i in range(1, 5):
        getattr(k.par, 'value%d' % (i - 1)).expr = 'parent().par.Vel%d' % i + mult


def _entrada_switch2(comp):
    """Indice de switch2 que muestra esta base (para saber si esta AL AIRE)."""
    sw = op('/project2/switch2')
    if sw is None:
        return -1
    for k, o in enumerate(sw.inputs):
        for _ in range(5):
            if o is None:
                break
            if o == comp or o.parent() == comp:
                return k
            if o.OPType == 'switchTOP':       # switchN del pad: [video, nullN] -> sigue por el null (como acomodar_pads)
                o = next((i for i in o.inputs if i.OPType == 'nullTOP'), None)
            else:
                o = o.inputs[0] if o.inputs else None
    return -1


def activo_expr(comp, que):
    """Expresion de 'el MIDI Mix es del SINTE' (que = 'knobs' o 'faders'); se usa en los exec del rig."""
    k = _entrada_switch2(comp)
    comp.store('entrada_switch2', k)          # sinte_ctl.manda() lo usa
    b = "op('%s')" % comp.path
    aire = "(%s.par.Midimix.eval() == 'siempre' or (%s.par.Midimix.eval() == 'aire' and int(op('/project2/switch2').par.index) == %d))" % (b, b, k)
    if que == 'faders':
        aire = "(%s and %s.par.Faders.eval() == 'sinte')" % (aire, b)
    return "(%s is not None and %s)" % (b, aire)


def _apagar_rig(comp):
    """Mientras el MIDI Mix es del SINTE, los exec del rig que leen perillas / faders se apagan solos.
    Se conserva lo que ya tenian (p. ej. el modo VVEB) y se le agrega la condicion del SINTE."""
    # show/color_midi_exec (setup_show.py): Brillo CC51 · Saturacion CC52 · Contraste CC55 · Negros CC59 · Master CC63
    # son perillas de las columnas 6-8 del instrumento. Sin apagarlo, tocar el TONO del instrumento bajaba el
    # Brillo de las camaras a 0 (todo negro; 2026-12-02 en el MIDI_LAB).
    for ruta, que in (('/project2/vis_knobs_exec', 'knobs'), ('/project2/fx_knobs_exec', 'knobs'),
                      ('/project2/control_p1/mezcla_faders', 'faders'), ('/project2/show/color_midi_exec', 'knobs')):
        o = op(ruta)
        if o is None:
            continue
        p = o.par.active
        cur = p.expr if p.mode == ParMode.EXPRESSION else ''
        if 'Midimix' in cur:
            base = o.fetch('active_sin_sinte', '', search=False)
        else:
            base = cur
            o.store('active_sin_sinte', cur)
        inst = [b for b in op('/project2').findChildren(name='base*', depth=1)       # TODOS los instrumentos
                if b == comp or b.op('sinte_ctl') is not None]
        cl = 'not (%s)' % ' or '.join(activo_expr(b, que) for b in inst)
        p.expr = '(%s) and %s' % (base, cl) if base else cl


def _control(comp):
    """Nodos del control: lee el MIDI Mix (midi_midiin1), presets y botones de la pagina Sinte."""
    ctl = T._new(comp, textDAT, 'sinte_ctl', -600, -650)
    # INFO.md del instrumento (junto a su _ctl.py): lo lee el boton INFO de la vista MIDI MIX (modulos/lzx_sinte/ui.py)
    comp.store('info_md', os.path.relpath(os.path.join(os.path.dirname(CTL_EXTRA) if CTL_EXTRA else CARPETA_SINTE, 'INFO.md'),
                                          project.folder).replace(os.sep, '/'))
    comp.store('sinte_clase', CLASE)
    ctl.text = open(CARPETA_SINTE + '/sinte_ctl.py', encoding='utf-8').read()
    if CTL_EXTRA:
        nl = chr(10)
        ctl.text += (nl * 2 + '# ---- ' + os.path.basename(CTL_EXTRA) + ' (lo pega el builder del instrumento) ----' + nl +
                     open(CTL_EXTRA, encoding='utf-8').read())
    src = op('/project2/midi_midiin1')
    if src is not None:
        sel = T._new(comp, selectCHOP, 'midimix_in', -600, -800)
        sel.par.chops = src.path
        sel.par.channames = 'ch1ctrl* ch1n*'
        ex = T._new(comp, chopexecuteDAT, 'midimix_exec', -400, -800)
        ex.par.chop = sel.name
        for pn, v in (('valuechange', True), ('offtoon', False), ('ontooff', False), ('whileon', False),
                      ('whileoff', False)):
            if hasattr(ex.par, pn):
                setattr(ex.par, pn, v)
        ex.text = ("def onValueChange(channel, sampleIndex, val, prev):\n"
                   "    op('sinte_ctl').module.on_midi(channel.name, val, prev)\n"
                   "    return\n")
    else:
        T.warn('%s: no hay /project2/midi_midiin1: el SINTE se toca solo desde la UI' % comp.path)
    pe = T._new(comp, parameterexecuteDAT, 'sinte_botones', -400, -650)
    pe.par.op = comp.path
    pe.par.pars = 'Presetant Presetsig Aleatorio Resetfases Guardar Vermapa Preset Midimix Faders ' + PULSOS_EXTRA
    for pn, v in (('valuechange', True), ('onpulse', True)):
        if hasattr(pe.par, pn):
            setattr(pe.par, pn, v)
    pe.text = ("def onPulse(par):\n"
               "    op('sinte_ctl').module.boton(par.name)\n"
               "    return\n\n"
               "def onValueChange(par, prev):\n"
               "    m = op('sinte_ctl').module\n"
               "    if par.name == 'Preset':\n"
               "        m.cargar(par.eval())\n"
               "    else:\n"
               "        m.soltar()\n"
               "        if hasattr(m, 'al_cambiar'):\n"
               "            m.al_cambiar(par.name)\n"
               "    return\n")
    _apagar_rig(comp)
    ctl.module.refrescar_menu()
    exec(open(CARPETA_SINTE + '/mapa.py', encoding='utf-8').read(), globals())
    construir_mapa(comp, MAPA_INST)


def construir(base):
    T.build_visual(
        base=base,
        shader='shaders/visuales/sinte.glsl',
        source=None,
        feedback=True,
        extra=uniforms,
        five_slots=FIVE,
        signature_extras=[],
        color_uniforms=COLORES,
    )
    _fases_velocidad(op('/project2/' + base))
    op('/project2/' + base).store('nombre_fijo', NOMBRE)       # la UI dice MAINBOW (no SINTE)
    return op('/project2/' + base)
