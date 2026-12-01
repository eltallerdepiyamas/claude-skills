# setup_audio_pista.py — LA PISTA: transporte + marcas por cancion (solo con Fuente = Archivo: ensayar sobre el set grabado).
# Idempotente; lo corren armar.py y actualizar_boilerplate.py. De ACHAL (2026-11-25), con marcas y linea de tiempo (2026-12-01).
#   hub /project2/show -> Audio -> LA PISTA: Reproducir · Tiempo · Ir a (mm:ss) · -10 s · +10 s · Al inicio ·
#                                           Setlist sigue a la pista
#   MARCAS: el minuto donde empieza cada cancion del setlist (MARCAR en EN VIVO = "esta cancion empieza aqui").
#     control/pista_marcas.json -> {archivo de audio: {nombre de cancion: segundos}} (por NOMBRE: reordenar no la pierde;
#     otro archivo de audio = otras marcas).
#   SETLIST SIGUE A LA PISTA (prendido): al cruzar una marca el setlist pasa solo a esa cancion (y con AUTO de cues se pone
#     su cue); elegir una cancion en el setlist lleva la pista a su marca. Navegar a mano no se pelea: solo salta cuando
#     la pista cruza OTRA marca.
#   Linea de tiempo en EN VIVO: builders/herramientas/ui_pista.py (setup_ui.py).
# Brinca con cuepoint + cuepulse de /project2/audio/audio_archivo (modo sequential); la posicion sale de audio_info.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
S = op('/project2/show')
A = op('/project2/audio')
F = A.op('audio_archivo') if A is not None else None
if S is None or F is None:
    raise SystemExit('[alto] falta /project2/show o /project2/audio/audio_archivo')

info = A.op('audio_info') or A.create(infoCHOP, 'audio_info')
info.par.op = F
info.nodeX, info.nodeY = F.nodeX, F.nodeY - 150

LIB = r'''# audio_pista — LA PISTA: reproducir / brincar / marcas por cancion (lo escribe builders/herramientas/setup_audio_pista.py)
import json, os
F = '/project2/audio/audio_archivo'
I = '/project2/audio/audio_info'
S = '/project2/show'
MARCAS = 'control/pista_marcas.json'
UI_TL = '/project2/ui_perform/pista_tl_fondo'     # fondo de la linea de tiempo (ui_pista.py): ahi van las marcas


def _c(n):
    c = op(I)[n] if op(I) is not None else None
    return c.eval() if c is not None else 0.0


def largo():
    sr = _c('sample_rate') or 44100.0
    return _c('file_length') / sr


def pos():
    sr = _c('sample_rate') or 44100.0
    return _c('sample') / sr


def norm():
    return max(0.0, min(1.0, pos() / largo())) if largo() > 0 else 0.0


def mmss(s):
    s = max(0, int(s))
    return '%d:%02d' % (s // 60, s % 60)


def es_archivo():
    p = op(S).par.Audiofuente
    return 'archivo' not in p.menuNames or p.eval() == 'archivo'


def tiempo():
    if not es_archivo():
        return 'solo con Fuente = Archivo'
    return '%s / %s' % (mmss(pos()), mmss(largo()))


def ir(seg):
    f = op(F)
    seg = max(0.0, min(float(seg), max(largo() - 1.0, 0.0)))
    f.par.cuepointunit = 'seconds'
    f.par.cuepoint = seg
    f.par.cuepulse.pulse()


def leer_mmss(txt):
    """'30:06', '30.06' o '30 06' = minuto 30 segundo 6 (como se dicen en el ensayo); '1806' o '1806s' = segundos."""
    t = str(txt).strip().lower().replace(',', '.')
    if not t:
        return None
    if t.endswith('s'):
        return float(t[:-1])
    for sep in (':', '.', ' '):
        if sep in t:
            m, x = t.split(sep, 1)
            return int(float(m)) * 60 + float(x.strip() or 0)
    v = float(t)
    return v * 60.0 if v < 200 else v


def ir_texto():
    s = op(S)
    v = leer_mmss(s.par.Audioirtxt.eval()) if hasattr(s.par, 'Audioirtxt') else None
    ir(v if v is not None else s.par.Audioir.eval() * 60.0)


def mover(delta):
    ir(pos() + delta)


def ajustar_slider():
    p = op(S).par.Audioir
    m = max(1.0, round(largo() / 60.0, 2))
    p.normMax = p.max = m


# ── MARCAS por cancion ──
def _setlist():
    l = op(S).op('setlist_lib')
    return l.module if l is not None else None


def _clave():
    return os.path.basename(str(op(F).par.file.eval())) or '(sin archivo)'


def _todas():
    try:
        with open(project.folder + '/' + MARCAS, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _guardar(d):
    with open(project.folder + '/' + MARCAS, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def marcas():
    """[(segundos, n, nombre)] de las canciones del setlist que tienen marca en este archivo, en orden de tiempo."""
    sl = _setlist()
    if sl is None:
        return []
    d = _todas().get(_clave(), {})
    out = []
    for n in range(1, (sl.total() or 0) + 1):
        nom = sl.nombre(n)
        if nom in d:
            out.append((float(d[nom]), n, nom))
    return sorted(out)


def marca_de(n):
    for sec, k, _nom in marcas():
        if k == n:
            return sec
    return None


def marcar():
    """MARCAR: la cancion actual del setlist empieza donde va la pista. Otra vez en la misma = la mueve."""
    sl = _setlist()
    if sl is None or not es_archivo():
        return
    d = _todas()
    d.setdefault(_clave(), {})[sl.nombre(sl.actual())] = round(pos(), 1)
    _guardar(d)
    parent().store('pista_n', sl.actual())
    dibujar()


def borrar():
    sl = _setlist()
    if sl is None:
        return
    d = _todas()
    d.get(_clave(), {}).pop(sl.nombre(sl.actual()), None)
    _guardar(d)
    dibujar()


def marcar_txt():
    sl = _setlist()
    if sl is None:
        return ''
    n = sl.actual()
    sec = marca_de(n)
    return ('MARCAR  %02d' % n) if sec is None else ('MOVER MARCA  %02d  (%s)' % (n, mmss(sec)))


def cancion_en(t):
    n = None
    for sec, k, _nom in marcas():
        if sec <= t + 0.05:
            n = k
    return n


def seguir():
    """Cada 10 cuadros: si la pista cruzo OTRA marca, el setlist pasa a esa cancion."""
    s = op(S)
    if not getattr(s.par, 'Pistasetlist', None) or not s.par.Pistasetlist.eval() or not es_archivo():
        return
    sl = _setlist()
    n = cancion_en(pos())
    if sl is None or n is None or n == parent().fetch('pista_n', None, search=False):
        return
    parent().store('pista_n', n)
    if sl.actual() != n:
        parent().store('pista_pone', n)
        s.par.Cancion = n


def al_cambiar_cancion(n):
    """Elegir una cancion en el setlist (Siguiente, clic en la lista, MIDI) lleva la pista a su marca."""
    s = op(S)
    if parent().fetch('pista_pone', None, search=False) == n:      # el cambio lo hizo seguir(): no brincar
        parent().unstore('pista_pone')
        return
    if not getattr(s.par, 'Pistasetlist', None) or not s.par.Pistasetlist.eval() or not es_archivo():
        return
    sec = marca_de(n)
    if sec is not None:
        parent().store('pista_n', n)
        ir(sec)


def dibujar():
    """Rayitas de las marcas (con el numero de cancion) sobre la linea de tiempo de EN VIVO."""
    f = op(UI_TL)
    if f is None:
        return
    for c in f.findChildren(name='marca*', depth=1):
        if c.valid:                     # al borrar un Text COMP se va tambien su DAT de callbacks
            c.destroy()
    L = largo()
    if L <= 0:
        return
    w, h = int(f.par.w.eval()), int(f.par.h.eval())
    for sec, n, nom in marcas():
        x = int(sec / L * w)
        r = f.create(containerCOMP, 'marca_%02d' % n)
        r.par.x, r.par.y, r.par.w, r.par.h = x, 0, 2, h
        r.par.bgcolorr, r.par.bgcolorg, r.par.bgcolorb, r.par.bgalpha = 0.93, 0.93, 0.95, 0.9
        r.par.enable = False
        r.par.layer = 2
        t = f.create(textCOMP, 'marcatxt_%02d' % n)
        t.par.x, t.par.y, t.par.w, t.par.h = x + 4, h - 16, 26, 14
        t.par.text = '%02d' % n
        t.par.bgalpha = 0
        for p in ('fontsizex', 'fontsize'):
            if hasattr(t.par, p):
                setattr(t.par, p, 10)
                break
        for ch, v in zip('rgb', (0.93, 0.93, 0.95)):
            setattr(t.par, 'fontcolor' + ch, v)
        if hasattr(t.par, 'alignx'):
            t.par.alignx = 'left'
        t.par.enable = False
        t.par.layer = 2
'''

EXEC = '''# audio_pista_exec — Ir a / -10 s / +10 s / Al inicio · cancion del setlist -> pista a su marca
def onValueChange(par, prev):
    m = op('audio_pista').module
    if par.name == 'Audioir':
        m.ir(par.eval() * 60.0)
    elif par.name == 'Audioirtxt':
        if par.eval().strip():
            m.ir_texto()
    elif par.name == 'Audioarchivo':
        run("op('/project2/show/audio_pista').module.ajustar_slider(); op('/project2/show/audio_pista').module.dibujar()", delayFrames=30)
    elif par.name == 'Cancion':
        m.al_cambiar_cancion(int(par.eval()))
    return


def onPulse(par):
    m = op('audio_pista').module
    if par.name == 'Audioirya':
        m.ir_texto()
    elif par.name == 'Audioatras':
        m.mover(-10)
    elif par.name == 'Audioadelante':
        m.mover(10)
    elif par.name == 'Audioinicio':
        m.ir(0)
    return
'''

SEGUIR = '''# audio_pista_seguir — el setlist sigue a la pista (cada 10 cuadros; setup_audio_pista.py)
def onFrameStart(frame):
    if frame % 10 == 0:
        op('audio_pista').module.seguir()
    return


def onStart():
    run("op('/project2/show/audio_pista').module.ajustar_slider(); op('/project2/show/audio_pista').module.dibujar()", delayFrames=60)
    return
'''

pg = next(g for g in S.customPages if g.name == 'Audio')
nuevos = ['Hpista', 'Audioplay', 'Audiotiempo', 'Audioirtxt', 'Audioirya', 'Audioir', 'Audioatras', 'Audioadelante',
          'Audioinicio', 'Pistasetlist']
if not hasattr(S.par, 'Hpista'):
    pg.appendHeader('Hpista', label='LA PISTA (archivo)')
    pg.appendToggle('Audioplay', label='Reproducir')
    S.par.Audioplay = True
    pg.appendStr('Audiotiempo', label='Tiempo')
    pg.appendFloat('Audioir', label='Ir a (minuto)')
    pg.appendPulse('Audioatras', label='-10 s')
    pg.appendPulse('Audioadelante', label='+10 s')
    pg.appendPulse('Audioinicio', label='Al inicio')
if not hasattr(S.par, 'Audioirtxt'):
    pg.appendStr('Audioirtxt', label='Ir a (mm:ss)')
if not hasattr(S.par, 'Audioirya'):
    pg.appendPulse('Audioirya', label='IR')
if not hasattr(S.par, 'Pistasetlist'):
    pg.appendToggle('Pistasetlist', label='Setlist sigue a la pista')
    S.par.Pistasetlist = True
S.par.Pistasetlist.default = True
S.par.Hpista.label = 'LA PISTA (archivo)'
q = S.par.Audiotiempo
q.readOnly = False
q.expr = "me.op('audio_pista').module.tiempo() if me.op('audio_pista') and absTime.frame >= 0 else ''"
q.mode = ParMode.EXPRESSION
q.readOnly = True
S.par.Audioir.min = S.par.Audioir.normMin = 0
S.par.Audioir.clampMin = S.par.Audioir.clampMax = True
F.par.play.expr = "bool(op('/project2/show').par.Audioplay)"
F.par.play.mode = ParMode.EXPRESSION

lib = S.op('audio_pista') or S.create(textDAT, 'audio_pista')
lib.text = LIB
lib.nodeX, lib.nodeY = -400, -1450
ex = S.op('audio_pista_exec') or S.create(parameterexecuteDAT, 'audio_pista_exec')
ex.text = EXEC
ex.par.op = S.path
ex.par.pars = 'Audioir Audioirtxt Audioirya Audioarchivo Audioatras Audioadelante Audioinicio Cancion'
ex.par.valuechange = True
ex.par.onpulse = True
ex.nodeX, ex.nodeY = -200, -1450
sg = S.op('audio_pista_seguir') or S.create(executeDAT, 'audio_pista_seguir')
sg.text = SEGUIR
sg.par.framestart = True
sg.par.start = True
sg.par.active = True
sg.nodeX, sg.nodeY = 0, -1450

# justo despues de la seccion Fuente (lo que se toca en el ensayo arriba)
nombres = [p.name for p in pg.pars if p.name not in nuevos]
corte = nombres.index('Audiodevice') + 1 if 'Audiodevice' in nombres else len(nombres)
pg.sort(*(nombres[:corte] + nuevos + nombres[corte:]))
info.cook(force=True)
lib.module.ajustar_slider()
lib.module.dibujar()
print('[ok] LA PISTA en show -> Audio ·', lib.module.tiempo(), '·', len(lib.module.marcas()), 'marcas',
      '· setlist sigue a la pista' if S.par.Pistasetlist.eval() else '')
