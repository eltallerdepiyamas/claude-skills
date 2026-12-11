# sinte_ctl — control del SINTE (lo copia modulos/lzx_sinte/sinte.py dentro de la base; no editar aqui).
# MIDI Mix (canal 1), por columna: perilla 1 · perilla 2 · perilla 3 · fader. Botones: MUTE · REC ARM.
#   1-4 GENERADOR A-D   Frecuencia · Velocidad · Fold · NIVEL        MUTE = modula (nada/LFO/graves) · REC = rampa
#   5   MEZCLA          Modo · Pliegue final · Escalones · CONTRASTE MUTE = invertir
#   6   KEY             Umbral · Suavidad · Bandas · CUANTO KEY      MUTE = invertir key
#   7   COLOR           Tono · Ciclo · Color vs luma · BRILLO        MUTE = invertir paleta
#   8   FEEDBACK        Zoom · Giro · Corrimiento · CANTIDAD          REC = reset feedback
#   MASTER = Nivel · BANK < > = preset anterior / siguiente · SOLO = aleatorio
# Sin toma suave (2026-12-02, pedido del usuario: "se sentia muerta"): la perilla manda su valor de inmediato.
# TOMA_SUAVE = True la regresa (la perilla agarra el valor cuando pasa por donde esta, como el modo VVEB).
TOMA_SUAVE = False
# Los numeros de CC / nota salen de MAPA_CC y MAPA_NOTAS; si el aparato manda otros, se cambian en
# proyecto.json -> "sinte": {"cc_columnas": [...], "notas": {...}} (ver LEEME). "Ultimo control" dice que llega.
import json, math, os, random

CC_COLUMNAS = [17, 21, 25, 29, 47, 51, 55, 59]     # perilla 1 de cada columna; perilla 2 = +1, 3 = +2, fader = +3
CC_MASTER = 63
NOTAS = {'mute': [2, 5, 8, 11, 14, 17, 20, 23], 'rec': [4, 7, 10, 13, 16, 19, 22, 25],    # confirmadas con el aparato 2026-12-01
         'bank_izq': 26, 'bank_der': 27, 'solo': 28}
COLUMNAS = [
    ['Freq1', 'Vel1', 'Fold1', 'Nivel1'], ['Freq2', 'Vel2', 'Fold2', 'Nivel2'],
    ['Freq3', 'Vel3', 'Fold3', 'Nivel3'], ['Freq4', 'Vel4', 'Fold4', 'Nivel4'],
    ['Modo', 'Foldfinal', 'Escalones', 'Contraste'], ['Umbral', 'Suavidad', 'Bandas', 'Key'],
    ['Tono', 'Ciclo', 'Colormix', 'Brillo'], ['Fbzoom', 'Fbrot', 'Fbcorr', 'Fbcant'],
]
MUTE = ['Cv1', 'Cv2', 'Cv3', 'Cv4', 'Invertir', 'Keyinv', 'Invpaleta', None]
REC = ['Rampa1', 'Rampa2', 'Rampa3', 'Rampa4', 'Resetfases', None, None, 'Resetfb']
VENTANA = 0.05
# CURVAS del MIDI Mix (2026-12-02, pedido del usuario: "la velocidad se va muy alv"). Lineal sobre todo el rango
# del parametro era demasiado: Velocidad -2..2 cuando lo que se ve bien es ±0.3 (ver aleatorio()). Ahora:
#   ('bi', centro, alcance, potencia): perilla al centro = centro (con zona muerta), fina cerca del centro y lo
#        extremo hasta el final del giro. ('exp', min, max): exponencial (frecuencias, tiempos: cada tramo multiplica).
# Solo cambia lo que hace la PERILLA FISICA; los sliders de la UI siguen con el rango completo.
ZONA_MUERTA = 0.04
CURVAS = {'Vel1': ('bi', 0.0, 1.0, 2.0), 'Vel2': ('bi', 0.0, 1.0, 2.0), 'Vel3': ('bi', 0.0, 1.0, 2.0),
          'Vel4': ('bi', 0.0, 1.0, 2.0),
          'Freq1': ('exp', 0.5, 32.0), 'Freq2': ('exp', 0.5, 32.0), 'Freq3': ('exp', 0.5, 32.0), 'Freq4': ('exp', 0.5, 32.0),
          'Fbzoom': ('bi', 1.0, 0.06, 2.5), 'Fbrot': ('bi', 0.0, 0.05, 2.5),
          'Ciclo': ('exp', 0.25, 4.0), 'Suavidad': ('exp', 0.003, 0.3), 'Contraste': ('exp', 0.3, 3.0)}
FABRICA = project.folder + '/modulos/lzx_sinte/presets.json'
PROPIOS = project.folder + '/control/sinte_presets.json'
NO_PRESET = {'Preset', 'Nombre', 'Midimix', 'Faders', 'Ultimo', 'Bypass'}
PAGINAS_PRESET = ('Visual', 'GenAB', 'GenCD', 'Proceso')


def B():
    return parent()


def _config():
    try:
        return json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('sinte', {}) or {}
    except Exception:
        return {}


def mapa():
    """{canal TD: (tipo, columna, fila)} a partir de los CC (con lo que diga proyecto.json -> sinte)."""
    m = B().fetch('mapa', None, search=False)
    if m is not None:
        return m
    cfg = _config()
    cols = cfg.get('cc_columnas', CC_COLUMNAS)
    notas = dict(NOTAS, **cfg.get('notas', {}))
    m = {}
    for c, cc in enumerate(cols):
        for fila in range(4):
            m['ch1ctrl%d' % (cc + fila)] = ('cc', c, fila)
    m['ch1ctrl%d' % cfg.get('cc_master', CC_MASTER)] = ('master', 0, 0)
    for c, n in enumerate(notas['mute']):
        m['ch1n%d' % n] = ('mute', c, 0)
    for c, n in enumerate(notas['rec']):
        m['ch1n%d' % n] = ('rec', c, 0)
    for k in ('bank_izq', 'bank_der', 'solo'):
        m['ch1n%d' % notas[k]] = (k, 0, 0)
    B().store('mapa', m)
    return m


def manda(que):
    """El MIDI Mix es del SINTE ahora? (que = 'knobs' / 'faders')."""
    b = B()
    m = b.par.Midimix.eval()
    if m == 'nunca':
        return False
    if m == 'aire':
        sw = op('/project2/switch2')
        k = b.fetch('entrada_switch2', -1, search=False)
        if sw is None or k < 0 or int(sw.par.index) != k:
            return False
    return que != 'faders' or b.par.Faders.eval() == 'sinte'


def soltar():
    B().store('agarradas', {})


def _norm(val, prev):
    return val / 127.0 if (val > 1.0001 or prev > 1.0001) else val


def _poner(nombre, v01, canal):
    """Perilla 0..1 -> parametro (rango normal; menus por indice); toma suave solo si TOMA_SUAVE."""
    p = getattr(B().par, nombre, None) if nombre else None      # None = control sin uso (instrumentos ligeros)
    if p is None:
        return
    if p.isMenu:
        n = len(p.menuNames)
        p.menuIndex = min(int(v01 * n), n - 1)
        return
    v = curva(nombre, v01, p)
    ag = B().fetch('agarradas', {}, search=False)
    if TOMA_SUAVE and not ag.get(canal):
        actual = perilla(nombre, p)
        if abs(actual - v01) > VENTANA:
            return
        ag[canal] = True
        B().store('agarradas', ag)
    p.val = round(v) if p.isInt else v


def curva(nombre, v01, p=None):
    """Perilla 0..1 -> valor del parametro."""
    c = CURVAS.get(nombre)
    if c is None:
        p = p or getattr(B().par, nombre)
        return p.normMin + v01 * (p.normMax - p.normMin)
    if c[0] == 'exp':
        return c[1] * (c[2] / c[1]) ** v01
    x = v01 * 2 - 1
    if abs(x) < ZONA_MUERTA:
        return c[1]
    t = (abs(x) - ZONA_MUERTA) / (1 - ZONA_MUERTA)
    return c[1] + (1 if x > 0 else -1) * c[2] * t ** c[3]


def perilla(nombre, p=None):
    """Lo contrario: valor del parametro -> donde estaria la perilla (0..1). Lo usa el mapa para dibujarla."""
    p = p or getattr(B().par, nombre, None)
    if p is None:
        return 0.0
    v = float(p.eval())
    c = CURVAS.get(nombre)
    if c is None:
        r = p.normMax - p.normMin
        return min(max((v - p.normMin) / r, 0.0), 1.0) if r else 0.0
    if c[0] == 'exp':
        v = min(max(v, c[1]), c[2])
        return math.log(v / c[1]) / math.log(c[2] / c[1])
    d = v - c[1]
    if abs(d) < 1e-9:
        return 0.5
    t = min(abs(d) / c[2], 1.0) ** (1.0 / c[3])
    x = ZONA_MUERTA + t * (1 - ZONA_MUERTA)
    return 0.5 + (0.5 if d > 0 else -0.5) * x


def _ciclar(nombre):
    p = getattr(B().par, nombre, None)
    if p is None:
        return
    if p.isPulse:
        p.pulse()
    elif p.isToggle:
        p.val = not p.eval()
    elif p.isMenu:
        p.menuIndex = (p.menuIndex + 1) % len(p.menuNames)


def on_midi(canal, val, prev):
    m = mapa().get(canal)
    v = _norm(val, prev)
    try:
        B().par.Ultimo.val = '%s = %d' % (canal, round(v * 127))
    except Exception:
        pass
    if m is None:
        return
    tipo, col, fila = m
    B().store('ult', (8 if tipo == 'master' else col, 3 if tipo == 'master' else (4 if tipo == 'mute' else 5 if tipo == 'rec' else fila)))
    B().store('ult_t', absTime.seconds)                  # el mapa del MIDI Mix lo ilumina un momento
    if tipo in ('cc', 'master'):
        if not manda('faders' if (tipo == 'master' or fila == 3) else 'knobs'):
            return
        _poner('Intensity' if tipo == 'master' else COLUMNAS[col][fila], v, canal)
        return
    if v < 0.5 or _norm(prev, prev) >= 0.5 or not manda('knobs'):      # botones: solo al apretar
        return
    if tipo == 'mute' and MUTE[col]:
        _ciclar(MUTE[col])
    elif tipo == 'rec' and REC[col]:
        _ciclar(REC[col])
    elif tipo == 'bank_izq':
        paso(-1)
    elif tipo == 'bank_der':
        paso(1)
    elif tipo == 'solo':
        aleatorio()


# ---------------------------------------------------------------- presets
def _leer(ruta):
    try:
        return json.load(open(ruta, encoding='utf-8'))
    except Exception:
        return {}


def presets():
    """{nombre: valores}: los de fabrica (modulo) y los del show (control/sinte_presets.json)."""
    d = dict(_leer(FABRICA))
    d.update(_leer(PROPIOS))
    return d


def _clave(nombre):
    return ''.join(ch if ch.isalnum() else '_' for ch in nombre.lower()).strip('_') or 'preset'


def refrescar_menu():
    p = B().par.Preset
    ps = presets()
    nombres = list(ps.keys())
    actual = p.eval()
    p.menuNames = ['ninguno'] + [_clave(n) for n in nombres]
    p.menuLabels = ['(ninguno)'] + nombres
    if actual in p.menuNames:
        p.val = actual


def valores():
    out = {}
    for pg in B().customPages:
        if pg.name not in PAGINAS_PRESET:
            continue
        for p in pg.pars:
            if p.name in NO_PRESET or p.isPulse or p.style in ('Header', 'Str', 'RGB'):
                continue
            out[p.name] = p.eval() if not p.isMenu else p.eval()
    return out


def cargar(clave):
    if clave == 'ninguno':
        return
    ps = presets()
    nombre = next((n for n in ps if _clave(n) == clave), None)
    if nombre is None:
        return
    for k, v in ps[nombre].items():
        p = getattr(B().par, k, None)
        if p is None or p.mode != ParMode.CONSTANT:
            continue
        try:
            p.val = v
        except Exception:
            pass
    soltar()
    if hasattr(B().par, 'Resetfb'):      # preset nuevo = estela limpia (si no, arrastra la imagen del anterior)
        B().par.Resetfb.pulse()


def paso(d):
    p = B().par.Preset
    n = len(p.menuNames)
    if n <= 1:
        return
    i = p.menuIndex + d
    if i < 1:
        i = n - 1
    if i >= n:
        i = 1
    p.menuIndex = i            # sinte_botones -> cargar()


def guardar():
    d = _leer(PROPIOS)
    nombre = B().par.Nombre.eval().strip()
    n = len(d) + 1
    while not nombre:                     # sin nombre (boton GUARDAR de la UI): el primer "Mi preset N" libre
        nombre = 'Mi preset %d' % n if ('Mi preset %d' % n) not in presets() else ''
        n += 1
    d[nombre] = valores()
    os.makedirs(os.path.dirname(PROPIOS), exist_ok=True)
    json.dump(d, open(PROPIOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    refrescar_menu()
    B().par.Preset = _clave(nombre)
    print('[sinte] preset guardado: %s -> control/sinte_presets.json' % nombre)


def aleatorio():
    """Un patch nuevo dentro de rangos que se ven bien (no toca Nivel general, colores ni audio)."""
    r = random.random
    b = B().par
    for i in range(1, 5):
        getattr(b, 'Rampa%d' % i).menuIndex = random.randrange(6)
        getattr(b, 'Onda%d' % i).menuIndex = random.randrange(4)
        getattr(b, 'Freq%d' % i).val = round(0.5 + 15 * r() ** 2, 2)
        getattr(b, 'Vel%d' % i).val = round((r() - 0.5) * 0.6, 3)
        getattr(b, 'Fold%d' % i).val = round(r() * 0.5 if r() < 0.5 else 0.0, 2)
        getattr(b, 'Nivel%d' % i).val = 1.0 if i == 1 else round(r() if r() < 0.7 else 0.0, 2)
        getattr(b, 'Fm%d' % i).val = round(r() * 1.5, 2)
    b.Modo.menuIndex = random.randrange(6)
    b.Foldfinal.val = round(r() * 0.5 if r() < 0.5 else 0.0, 2)
    b.Escalones.val = random.choice([0, 0, 0, 4, 6, 8])
    b.Bandas.val = random.choice([0, 0, 3, 5, 8])
    b.Key.val = round(r(), 2) if b.Bandas.eval() >= 2 else 0.0
    b.Ciclo.val = round(0.5 + r() * 2, 2)
    b.Tono.val = round(r(), 2)
    b.Fbcant.val = random.choice([0.0, 0.0, 0.6, 0.85])
    b.Fbzoom.val = round(1 + (r() - 0.5) * 0.04, 3)
    b.Fbrot.val = round((r() - 0.5) * 0.02, 3)
    b.Preset = 'ninguno'
    soltar()
    if hasattr(b, 'Resetfb'):
        b.Resetfb.pulse()


def aleatorio_rangos(lo=0.15, hi=0.85):
    """Aleatorio generico (instrumentos ligeros: howler, sandin_ip): cada control de COLUMNAS cae en la parte media
    del recorrido de su perilla (con su curva). No toca Nivel, colores ni audio."""
    b = B()
    for col in COLUMNAS:
        for n in col:
            p = getattr(b.par, n, None) if n else None
            if p is None or n == 'Intensity' or p.mode != ParMode.CONSTANT:
                continue
            if p.isMenu:
                p.menuIndex = random.randrange(len(p.menuNames))
            elif p.isToggle:
                p.val = random.random() < 0.3
            else:
                v = curva(n, lo + (hi - lo) * random.random(), p)
                p.val = round(v) if p.isInt else round(v, 3)
    b.par.Preset = 'ninguno'
    soltar()
    if hasattr(b.par, 'Resetfb'):
        b.par.Resetfb.pulse()


def boton(nombre):
    if nombre == 'Presetant':
        paso(-1)
    elif nombre == 'Presetsig':
        paso(1)
    elif nombre == 'Aleatorio':
        aleatorio()
    elif nombre == 'Resetfases':                 # los 4 generadores a su inicio (fase 0)
        f = B().op('fases')
        if f is not None:
            f.par.resetpulse.pulse()
    elif nombre == 'Guardar':
        guardar()
    elif nombre == 'Vermapa':
        w = B().op('mapa_ventana')
        if w is not None:
            w.par.winopen.pulse()
