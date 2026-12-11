# midi_aprender_lib.py — MODO APRENDER MIDI (Issue #1, 2026-12-01). Lo copia setup_midi_aprender.py al DAT
# /project2/midi_aprender_lib (no editar el DAT: editar este archivo y volver a correr setup_midi_aprender.py).
#
# AJUSTES > CONTROLES > Aprender MIDI: prender APRENDER -> tocar en la UI el parametro -> mover una perilla
# (o boton) del MIDI Mix. Queda ligado SOLO en este show: se guarda en proyecto.json -> "midi_aprendido".
# El mapa base no se edita. Si la perilla ya hacia algo (VISUAL, FX, MEZCLA...), la UI dice que y pide TOMAR:
# entonces en este show esa perilla deja de llegarle al mapa base (su valor se congela en la entrada
# midi_midiin1) y solo mueve lo aprendido.
#
# Piezas en /project2 (las arma setup_midi_aprender.py):
#   midi_aprender_lib   este modulo
#   midi_aprender_cc    CHOP Execute sobre la entrada CRUDA del MIDI Mix: aprende y aplica lo ligado
#   midi_aprender_par   Parameter Execute (solo activo mientras aprende): cual parametro se toco en la UI
#   midi_aprender_hub   Parameter Execute de los botones de la pagina 'Aprender MIDI' del hub
#   midi_aprender_ini   Execute: al abrir el .toe carga proyecto.json
# Solo si hay perillas TOMADAS: midi_midiin1 pasa a llamarse midi_midiin1_crudo y en su lugar queda un Replace
# CHOP 'midi_midiin1' (crudo + Constant 'midi_tomadas' con los valores congelados). Todo lo que lee
# '/project2/midi_midiin1' sigue igual. Sin tomadas se deshace solo.
import json
import re

P2 = '/project2'
SHOW = '/project2/show'
ENTRADA = 'midi_midiin1'
CRUDO = 'midi_midiin1_crudo'
TOMADAS = 'midi_tomadas'
CLAVE = 'midi_aprendido'          # en proyecto.json
RUIDO_SEG = 0.8                   # al prender APRENDER: lo que se mueve solo en este rato no cuenta
LARGO = 52                        # caracteres que caben en un campo de la pagina sin cortarse
SLOTS = 6                         # renglones Ligada1..6 en la pagina Aprender MIDI
FUERA = ('ui_perform', 'td_mcp', '_respaldo', '/zona_')
ESTILOS = ('Float', 'Int', 'Toggle', 'Pulse', 'Momentary', 'Menu')
CTRL_RE = re.compile(r'ch1(?:ctrl|n)\d+(?!\d)')

# MIDI Mix (canal 1), inferido; confirmar con el aparato (Issue #3)
FILAS = {1: [17, 21, 25, 29, 47, 51, 55, 59], 2: [18, 22, 26, 30, 48, 52, 56, 60], 3: [19, 23, 27, 31, 49, 53, 57, 61]}
FADERS = [20, 24, 28, 32, 50, 54, 58, 62]
NOTAS = {26: 'BANK ◀', 27: 'BANK ▶', 28: 'SOLO'}     # MIDI Mix confirmado con el aparato 2026-12-01
# quien lee una perilla del mapa base -> como se dice en la UI
QUIEN = (('vis_knobs', 'VISUAL'), ('fx_knobs', 'FX'), ('control_p1', 'FX GLOBALES'), ('mezcla', 'MEZCLA'),
         ('scene_faders', 'ESCENA'), ('color_midi', 'COLOR'), ('reset_midi', 'RESET'), ('lzx_', 'SINTE / VVEB'))
NO_CUENTA = ('midi_ultimo', 'midi_aprender', 'midi_tomadas', 'midi_monitor')


# ---------- nombres para la UI ----------

def nombre_control(c):
    """ch1ctrl57 -> 'FILA 3 · PERILLA 7' ; ch1n4 -> 'REC ARM 1'."""
    m = re.match(r'ch1ctrl(\d+)$', c)
    if m:
        cc = int(m.group(1))
        for f, ccs in FILAS.items():
            if cc in ccs:
                return 'FILA %d · PERILLA %d' % (f, ccs.index(cc) + 1)
        if cc in FADERS:
            return 'FADER %d' % (FADERS.index(cc) + 1)
        if cc == 63:
            return 'FADER MASTER'
        return 'CC %d' % cc
    m = re.match(r'ch1n(\d+)$', c)
    if m:
        n = int(m.group(1))
        if n in NOTAS:
            return NOTAS[n]
        if 1 <= n <= 24:
            return '%s %d' % (('MUTE', 'SOLO', 'REC ARM')[(n - 2) % 3], (n - 2) // 3 + 1)   # MUTE 2,5.. · REC 4,7..
        return 'NOTA %d' % n
    return c


def nombre_op(o):
    if o is None:
        return '(ya no existe)'
    if o.path == SHOW:
        return 'AJUSTES'
    return str(o.fetch('nombre', o.name, search=False))


def nombre_par(ruta, par):
    o = op(ruta)
    p = getattr(o.par, par, None) if o is not None else None
    return '%s · %s' % (nombre_op(o), p.label if p is not None else par)


# ---------- estado ----------

def _s():
    return op(SHOW)


def _estado(txt):
    s = _s()
    if s is not None and hasattr(s.par, 'Aprenderestado'):
        s.par.Aprenderestado = txt


def _objetivo_txt(txt):
    s = _s()
    if s is not None and hasattr(s.par, 'Aprenderpar'):
        s.par.Aprenderpar = txt


def _paso():
    return me.fetch('paso', '', search=False)


def _poner_paso(p):
    me.store('paso', p)


def mapa():
    return me.fetch('mapa', [], search=False)


def _crudo():
    return op(P2).op(CRUDO) or op(P2).op(ENTRADA)


# ---------- proyecto.json ----------

def _json_ruta():
    return project.folder + '/proyecto.json'


def cargar():
    """Al abrir: lee proyecto.json, rearma el filtro y la lista. Nunca deja APRENDER prendido."""
    try:
        with open(_json_ruta(), encoding='utf-8') as f:
            m = json.load(f).get(CLAVE, []) or []
    except Exception as e:
        print('[midi_aprender] no pude leer proyecto.json:', e)
        m = []
    me.store('mapa', [b for b in m if isinstance(b, dict) and b.get('control') and b.get('op') and b.get('par')])
    _poner_paso('')
    s = _s()
    if s is not None and hasattr(s.par, 'Aprender') and s.par.Aprender.eval():
        s.par.Aprender = False
    _activar_par(False)
    filtro()
    lista()
    _estado('')


def guardar():
    ruta = _json_ruta()
    with open(ruta, encoding='utf-8') as f:
        d = json.load(f)
    m = mapa()
    if m:
        d[CLAVE] = m
    else:
        d.pop(CLAVE, None)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(json.dumps(d, indent=2, ensure_ascii=False))


# ---------- quien usa cada perilla en el mapa base ----------

def ocupado(control):
    """Que hace hoy esta perilla en el mapa base ('' = libre). Rapido: solo Select CHOPs y DATs de codigo."""
    P = op(P2)
    quien = []
    for o in P.findChildren(type=CHOP, depth=None):
        if o.OPType == 'selectCHOP' and control in CTRL_RE.findall(o.par.channames.eval() or ''):
            quien.append(o.path)
    for o in P.findChildren(type=DAT, maxDepth=3):
        if o.OPType in ('textDAT', 'chopexecuteDAT', 'executeDAT', 'scriptDAT') and o.numRows <= 400:
            if control in CTRL_RE.findall(o.text):
                quien.append(o.path)
    nombres = []
    for ruta in quien:
        if any(x in ruta for x in NO_CUENTA):
            continue
        txt = next((t for k, t in QUIEN if k in ruta), ruta.rsplit('/', 1)[-1])
        if txt not in nombres:
            nombres.append(txt)
    return nombres[0] if nombres else ''      # uno solo: el campo Paso no debe cortar texto


# ---------- aprender ----------

def _activar_par(on):
    d = op(P2).op('midi_aprender_par')
    if d is None:
        return
    if on:
        cands = [c.path for c in op(P2).findChildren(type=COMP, maxDepth=2)
                 if c.customPars and not any(x in c.path for x in FUERA)]
        d.par.op = ' '.join(cands)
    d.par.active = bool(on)


def aprender(on):
    if on:
        me.store('ruido', [])
        me.store('t0', absTime.seconds)
        me.store('objetivo', None)
        me.store('control', None)
        _poner_paso('parametro')
        _activar_par(True)
        _objetivo_txt('')
        _estado('1 de 2 · TOCA EN LA UI EL PARAMETRO')
    else:
        _activar_par(False)
        if _paso():                       # cancelado a medias (si termino bien, el paso ya esta vacio)
            _estado('')
            _objetivo_txt('')
        _poner_paso('')


def _terminar(txt):
    _poner_paso('')
    _activar_par(False)
    s = _s()
    if s is not None and s.par.Aprender.eval():
        s.par.Aprender = False
    _estado(txt)


def tocado(par):
    """Parameter Execute: se movio un parametro mientras aprende."""
    if _paso() not in ('parametro', 'perilla', 'ocupada'):
        return
    clave = '%s:%s' % (par.owner.path, par.name)
    ruido = me.fetch('ruido', [], search=False)
    if absTime.seconds - me.fetch('t0', 0, search=False) < RUIDO_SEG:
        if clave not in ruido:
            ruido.append(clave)
            me.store('ruido', ruido)
        return
    if clave in ruido or par.readOnly or par.mode != ParMode.CONSTANT or par.style not in ESTILOS:
        return
    if par.owner.path == SHOW and par.page is not None and par.page.name in ('MIDI', 'Aprender MIDI'):
        return
    me.store('objetivo', (par.owner.path, par.name))
    me.store('control', None)
    _poner_paso('perilla')
    _objetivo_txt(nombre_par(par.owner.path, par.name).upper())
    _estado('2 de 2 · MUEVE UNA PERILLA DEL MIDI MIX')


def tomar():
    """Boton TOMAR ESTA PERILLA: confirma una perilla que ya hacia algo en el mapa base."""
    c = me.fetch('control', None, search=False)
    if _paso() != 'ocupada' or not c:
        _estado('NO HAY PERILLA POR TOMAR')
        return
    ch = _crudo()[c] if _crudo() is not None else None
    _ligar(c, True, float(ch.eval()) if ch is not None else 0.0)


def _ligar(control, tomada, congelar=0.0):
    ruta, par = me.fetch('objetivo', (None, None), search=False)
    m = [b for b in mapa() if b['control'] != control and not (b['op'] == ruta and b['par'] == par)]
    b = {'control': control, 'op': ruta, 'par': par}
    if tomada:
        b['tomada'] = True
        b['congelar'] = round(congelar, 4)
    m.append(b)
    me.store('mapa', m)
    guardar()
    filtro()
    lista()
    _terminar('LISTO · %s LIGADA' % nombre_control(control))


def borrar(todas=False):
    m = mapa()
    if not m:
        _estado('NO HAY NADA LIGADO EN ESTE SHOW')
        return
    quitado = m[:] if todas else [m[-1]]
    me.store('mapa', [] if todas else m[:-1])
    guardar()
    filtro()
    lista()
    _estado('BORRADAS TODAS (%d)' % len(quitado) if todas else 'BORRADA · %s' % nombre_control(quitado[0]['control']))


# ---------- la perilla llega (CHOP Execute sobre la entrada cruda) ----------

def perilla(channel, val, prev):
    c = channel.name
    if not CTRL_RE.fullmatch(c):
        return
    if val > 1.0 or prev > 1.0:                       # MIDI In sin normalizar (0-127)
        val, prev = val / 127.0, prev / 127.0
    paso = _paso()
    if paso in ('perilla', 'ocupada'):
        if c.startswith('ch1n') and val < 0.5:
            return                                    # soltar un boton no cuenta
        if paso == 'ocupada' and c == me.fetch('control', None, search=False):
            return                                    # la misma que ya pregunte: espera TOMAR
        ya = next((b for b in mapa() if b['control'] == c), None)
        hace = ocupado(c)
        if hace and not (ya and ya.get('tomada')):
            me.store('control', c)
            _poner_paso('ocupada')
            _estado('%s YA MUEVE %s · PICA TOMAR' % (nombre_control(c), hace))
            return
        _ligar(c, bool(ya and ya.get('tomada')), float(ya.get('congelar', 0.0)) if ya else 0.0)
        return
    if paso:
        return
    for b in mapa():
        if b['control'] == c:
            aplicar(b, c, val, prev)


def aplicar(b, c, val, prev):
    o = op(b['op'])
    p = getattr(o.par, b['par'], None) if o is not None else None
    if p is None or p.readOnly or p.mode != ParMode.CONSTANT:
        return
    boton = c.startswith('ch1n')
    sube = val >= 0.5 > prev
    if p.style == 'Pulse':
        if sube:
            p.pulse()
    elif p.style == 'Toggle':
        if boton:
            if sube:
                p.val = not p.eval()
        else:
            p.val = val >= 0.5
    elif p.style == 'Momentary':
        p.val = val >= 0.5
    elif p.style == 'Menu':
        n = len(p.menuNames)
        if n and (not boton or sube):
            p.menuIndex = (p.menuIndex + 1) % n if boton else min(int(val * n), n - 1)
    else:
        if boton:
            if sube:
                p.val = p.normMax if p.eval() < (p.normMin + p.normMax) / 2 else p.normMin
            return
        v = p.normMin + (p.normMax - p.normMin) * val
        p.val = int(round(v)) if p.style == 'Int' else v


# ---------- filtro de la entrada (solo con perillas tomadas) ----------

def filtro():
    P = op(P2)
    tomadas = [b for b in mapa() if b.get('tomada')]
    crudo = P.op(CRUDO)
    if not tomadas:
        if crudo is not None:                         # deshacer: la entrada vuelve a ser el MIDI In
            for n in (ENTRADA, TOMADAS):
                o = P.op(n)
                if o is not None and o is not crudo:
                    o.destroy()
            crudo.name = ENTRADA
        return
    if crudo is None:
        crudo = P.op(ENTRADA)
        if crudo is None or crudo.OPType != 'midiinCHOP':
            print('[midi_aprender] no hay MIDI In %s; no puedo tomar perillas' % ENTRADA)
            return
        crudo.name = CRUDO
    k = P.op(TOMADAS) or P.create(constantCHOP, TOMADAS)
    k.nodeX, k.nodeY = crudo.nodeX + crudo.nodeWidth + 80, crudo.nodeY - 160
    k.seq.const.numBlocks = len(tomadas)
    for i, b in enumerate(tomadas):
        getattr(k.par, 'const%dname' % i).val = b['control']
        getattr(k.par, 'const%dvalue' % i).val = b.get('congelar', 0.0)
    r = P.op(ENTRADA)
    if r is None or r.OPType != 'replaceCHOP':
        if r is not None:
            r.destroy()
        r = P.create(replaceCHOP, ENTRADA)
    r.nodeX, r.nodeY = crudo.nodeX + crudo.nodeWidth + 80, crudo.nodeY
    r.inputConnectors[0].connect(crudo)
    r.inputConnectors[1].connect(k)
    r.comment = 'MIDI Mix con las perillas TOMADAS por el modo aprender congeladas (midi_aprender_lib)'


# ---------- lista en la pagina MIDI ----------

def lista():
    s = _s()
    if s is None:
        return
    m = mapa()
    for i in range(SLOTS):
        renglon = getattr(s.par, 'Ligada%d' % (i + 1), None)
        if renglon is None:
            continue
        if i < len(m):
            b = m[i]
            o = op(b['op'])
            destino = getattr(o.par, b['par'], None) if o is not None else None
            cola = '  (TOMADA)' if b.get('tomada') else ''
            if i == SLOTS - 1 and len(m) > SLOTS:
                cola += '  +%d' % (len(m) - SLOTS)
            txt = '%s → %s%s' % (nombre_control(b['control']), nombre_par(b['op'], b['par']), cola)
            if len(txt) > LARGO:                      # no cabe: sin el nombre del visual, solo el parametro
                txt = '%s → %s%s' % (nombre_control(b['control']),
                                     destino.label if destino is not None else b['par'], cola)
        else:
            txt = '—'
        renglon.val = txt
