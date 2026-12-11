# setup_midimix_botones.py — BOTONES DEL MIDI MIX (2026-12-02, mapa acordado con el usuario sobre su MIDI Mix con masking).
# Notas confirmadas con el aparato: MUTE 2, 5 ... 23 · REC ARM 4, 7 ... 25 · BANK < 26 · BANK > 27 · SOLO 28.
#
#   columna   MUTE (fila de arriba)            REC ARM (fila de abajo)
#   1 · 2     visual anterior / siguiente      FX anterior / siguiente
#   3         VISUAL on/off (MEZCLA)           FX on/off (switch23 a SIN FX y de regreso)
#   4         GLITCH en el visual  (mano)      GLITCH en la camara / CCTV  (mano)
#   5         FEEDBACK  (FX global)            AL GOLPE · VISUAL
#   6         CIRCUIT B. (FX global)           AL GOLPE · CCTV
#   7         VVEB (FX global)                 AL GOLPE · FX GLOBALES
#   8         INVERTIR el visual (mano)        (libre: PRISM cuando exista; mientras, Aprender MIDI)
#   SOLO = ESTROBO (mano) · BANK < > = resets de siempre (setup_midi_reset.py, no se tocan aqui)
#
# "mano" = apretado se ve, al soltar se quita; DOBLE TOQUE = se queda; otro toque lo quita.
# Los golpes de mano son una etapa ligera en cada capa ANTES de la MEZCLA: /project1/mano_visual y mano_cctv
# (shaders/global/golpe_mano.frag). En 0 dejan pasar la imagen. Cantidad del glitch y velocidad del estrobo:
# show > pagina Botones. Cuando el SINTE manda el MIDI Mix (modulo lzx_sinte), estos botones no hacen nada.
# Correr DESPUES de setup_blend_visesc.py (inserta las etapas entre select47 / select2 y el blend). Idempotente.
P1, P2 = op('/project1'), op('/project2')
S = op('/project2/show')
B = P1.op('blend_vis_esc')
if B is None or S is None:
    raise SystemExit('[alto] setup_midimix_botones: falta /project1/blend_vis_esc (setup_blend_visesc.py) o /project2/show')

# 1 · parametros en el show (pagina Botones)
pg = next((p for p in S.customPages if p.name == 'Botones'), None) or S.appendCustomPage('Botones')
for n, lab in (('Manoglitchv', 'Glitch en el visual'), ('Manoglitchc', 'Glitch en el CCTV'),
               ('Manoinvv', 'Invertir el visual'), ('Manoestrobo', 'Estrobo')):
    if not hasattr(S.par, n):
        pg.appendToggle(n, label=lab)
if not hasattr(S.par, 'Manoglitchcant'):
    q = pg.appendFloat('Manoglitchcant', label='Cantidad de glitch')[0]
    q.default = q.val = 0.7
    q.normMin, q.normMax = 0, 1
if not hasattr(S.par, 'Manoestrobovel'):
    q = pg.appendFloat('Manoestrobovel', label='Estrobo (destellos por segundo)')[0]
    q.default = q.val = 8
    q.min, q.max, q.clampMin, q.clampMax = 1, 20, True, True
    q.normMin, q.normMax = 2, 16
for n in ('Manoglitchv', 'Manoglitchc', 'Manoinvv', 'Manoestrobo'):
    getattr(S.par, n).val = False        # nunca abrir con un golpe prendido

# 2 · etapas de mano en cada capa (antes del blend)
frag = P1.op('mano_frag') or P1.create(textDAT, 'mano_frag')
frag.par.file = 'shaders/global/golpe_mano.frag'
frag.par.syncfile = True
for d in P1.findChildren(depth=1):
    if d.name.startswith(('mano_visual_', 'mano_cctv_')) and d.isDAT:
        d.destroy()                      # DATs que el GLSL TOP se acopla solo


def etapa(nombre, sel, glitch, inv):
    g = P1.op(nombre) or P1.create(glslTOP, nombre)
    g.par.pixeldat = frag
    g.par.outputresolution = 'useinput'
    g.par.format = 'rgba8fixed'
    g.inputConnectors[0].connect(sel)
    g.nodeX, g.nodeY = sel.nodeX + 125, sel.nodeY - 90
    unis = [('uTime', 'absTime.seconds'),
            ('uGlitch', "float(op('/project2/show').par.%s) * op('/project2/show').par.Manoglitchcant" % glitch),
            ('uInvert', "float(op('/project2/show').par.%s)" % inv if inv else '0'),
            ('uEstrobo', "float(op('/project2/show').par.Manoestrobo)"),
            ('uVel', "op('/project2/show').par.Manoestrobovel")]
    try:
        g.seq.vec.numBlocks = len(unis)
    except Exception:
        pass
    for k, (u, e) in enumerate(unis):
        getattr(g.par, 'vec%dname' % k).val = u
        getattr(g.par, 'vec%dvaluex' % k).expr = e
    for d in g.docked:
        d.destroy()
    return g


sel_v, sel_e = P1.op('select47'), P1.op('select2')
mv = etapa('mano_visual', sel_v, 'Manoglitchv', 'Manoinvv')
mc = etapa('mano_cctv', sel_e, 'Manoglitchc', None)
for ic in B.inputConnectors:
    if ic.inOP is not None:
        ic.connect((mv if ic.inOP.name == 'in_visual' else mc).outputConnectors[0])

# 3 · la logica de los botones
LIB = r'''# midimix_botones_lib — botones del MIDI Mix (lo escribe builders/herramientas/setup_midimix_botones.py)
import time
S = '/project2/show'
BL = '/project1/blend_vis_esc'
MUTE = {2: 'vis_prev', 5: 'vis_next', 8: 'vis_onoff', 11: 'Manoglitchv', 14: 'fb', 17: 'cb', 20: 'vveb', 23: 'Manoinvv'}
REC = {4: 'fx_prev', 7: 'fx_next', 10: 'fx_onoff', 13: 'Manoglitchc', 16: 'Golpevisual', 19: 'Golpecctv', 22: 'Golpefx'}
OTROS = {28: 'Manoestrobo'}
MANO = ('Manoglitchv', 'Manoglitchc', 'Manoinvv', 'Manoestrobo')
DOBLE = 0.35          # segundos entre dos toques para que se quede


def accion(nota):
    return MUTE.get(nota) or REC.get(nota) or OTROS.get(nota)


def sinte_manda():
    for b in op('/project2').findChildren(name='base*', depth=1):
        c = b.op('sinte_ctl')
        if c is not None:
            try:
                if c.module.manda('knobs'):
                    return True
            except Exception:
                pass
    return False


def _ui(tipo, dato):
    u = op('/project2/ui_perform/ui_lib')
    if u is not None:
        u.module.elegir(tipo, dato)


def validos(vis):
    sw = op('/project2/switch2' if vis else '/project2/switch23')
    lib = op('/project2/vis_knobs_lib' if vis else '/project2/fx_knobs_lib')
    pag = 'Visual' if vis else 'Filter'
    out = []
    for k in range(len(sw.inputs)):
        try:
            b = lib.module.resolve(sw.inputs[k])
        except Exception:
            b = None
        if b is not None and any(p.name == pag for p in b.customPages):
            out.append(k)
    return sw, out


def mover(vis, paso):
    sw, ks = validos(vis)
    u = op('/project2/ui_perform')
    sintes = u.fetch('sintes_vis', [], search=False) if (vis and u is not None) else []
    if sintes:                       # VISUALES / SINTES: las flechas recorren la pestana abierta de la columna VISUAL
        en_sintes = u.fetch('pag_visual', 1, search=False) == 2
        ks = [k for k in ks if (k in sintes) == en_sintes] or ks
    if not ks:
        return
    i = int(sw.par.index.eval())
    if i in ks:
        j = ks[(ks.index(i) + paso) % len(ks)]
    else:
        j = ks[0] if paso > 0 else ks[-1]
    _ui('VISUAL' if vis else 'FX', j)


def prender(nota):
    a = accion(nota)
    if a is None or sinte_manda():
        return
    p = parent()
    if a in MANO:
        par = getattr(op(S).par, a, None)
        if par is None:
            return
        fijos = p.fetch('mano_fijos', {}, search=False)
        ahora = time.time()
        ult = p.fetch('mano_ult', {}, search=False)
        if fijos.get(a):                               # estaba fijo: este toque lo quita
            fijos[a] = False
            par.val = False
            p.store('mano_soltar_no', a)
        elif ahora - ult.get(a, 0) < DOBLE:            # doble toque: se queda
            fijos[a] = True
            par.val = True
        else:
            par.val = True
        ult[a] = ahora
        p.store('mano_ult', ult)
        p.store('mano_fijos', fijos)
    elif a == 'vis_prev':
        mover(True, -1)
    elif a == 'vis_next':
        mover(True, 1)
    elif a == 'fx_prev':
        mover(False, -1)
    elif a == 'fx_next':
        mover(False, 1)
    elif a == 'vis_onoff':
        b = op(BL)
        b.par.Solocctv = not b.par.Solocctv.eval()      # Solocctv = visual oculto
        if not b.par.Solocctv.eval() and b.par.Nivelvisual.eval() < 0.05:
            b.par.Nivelvisual = 1                    # prender con el fader en 0 no se veria
    elif a == 'fx_onoff':
        sw = op('/project2/switch23')
        i = int(sw.par.index.eval())
        if i > 0:
            p.store('fx_antes', i)
            _ui('FX', 0)
        else:
            k = p.fetch('fx_antes', 0, search=False)
            if not k:
                ks = validos(False)[1]
                k = next((x for x in ks if x > 0), 0)
            _ui('FX', k)
    elif a in ('fb', 'cb', 'vveb'):
        _ui('FXGON', a)
    elif a.startswith('Golpe'):
        _ui('MEZCLAGOLPE', a)


def soltar(nota):
    a = accion(nota)
    if a not in MANO:
        return
    p = parent()
    if p.fetch('mano_soltar_no', '', search=False) == a:
        p.store('mano_soltar_no', '')
        return
    if not p.fetch('mano_fijos', {}, search=False).get(a):
        par = getattr(op(S).par, a, None)
        if par is not None:
            par.val = False
'''
lib = P2.op('midimix_botones_lib') or P2.create(textDAT, 'midimix_botones_lib')
lib.text = LIB
sel = P2.op('midimix_botones_sel') or P2.create(selectCHOP, 'midimix_botones_sel')
sel.par.chops = '/project2/midi_midiin1'
sel.par.channames = 'ch1n*'
ex = P2.op('midimix_botones_exec') or P2.create(chopexecuteDAT, 'midimix_botones_exec')
ex.par.chops = sel
ex.par.offtoon = ex.par.ontooff = True
ex.par.whileon = ex.par.whileoff = ex.par.valuechange = False
ex.text = '''# lo escribe setup_midimix_botones.py: la logica esta en midimix_botones_lib
def _nota(channel):
    try:
        return int(channel.name.split('n')[-1])
    except Exception:
        return -1

def onOffToOn(channel, sampleIndex, val, prev):
    op('midimix_botones_lib').module.prender(_nota(channel))

def onOnToOff(channel, sampleIndex, val, prev):
    op('midimix_botones_lib').module.soltar(_nota(channel))
'''
r = P2.op('reset_midi_exec')
x0, y0 = (r.nodeX, r.nodeY - 120) if r is not None else (-800, -720)
sel.nodeX, sel.nodeY = x0 - 200, y0
ex.nodeX, ex.nodeY = x0, y0
lib.nodeX, lib.nodeY = x0 + 200, y0
print('[ok] botones del MIDI Mix: MUTE / REC ARM / SOLO (golpes de mano en /project1/mano_visual y mano_cctv; show > Botones)')
