# show_videos — VIDEOS del artista como visual (una base de VISUAL), con pestana VIDEOS en la UI. Modulo apagado por default.
# Modulo del boilerplate (de ACHAL, Flow Fest 2026: builders/visuales/setup_base1_videos.py del show).
#   Base: proyecto.json -> "videos": {"base": N}; sin eso, la que ya tenga videos_lib o la primera base de VISUAL vacia (1-16).
#   Carpeta: VIDEOS_ARTISTA (originales, cualquier formato) -> CONVERTIR -> HAP 1920x1080 + .jpg thumb.
#   HAP pesa ~1.2 GB por minuto: proyecto.json -> "videos_hap" = carpeta en disco local (fuera de Drive).
#   videos_lib (Text DAT en la base): lista, conversion con ffmpeg en segundo plano (uno a la vez) y elegir clip.
#   La pestana VIDEOS la arma modulos/show_videos/ui.py (setup_ui.py la corre). Idempotente; conserva el clip elegido.
import json
_cfg = json.load(open(project.folder + '/proyecto.json', encoding='utf-8'))
BASE = (_cfg.get('videos') or {}).get('base')
if BASE is None:
    BASE = next((n for n in range(1, 17) if op('/project2/base%d/videos_lib' % n) is not None), None)
if BASE is None:
    BASE = next((n for n in range(1, 17) if op('/project2/base%d' % n) is not None
                 and not any(p.name == 'Visual' for p in op('/project2/base%d' % n).customPages)), 16)
BASE = 'base%d' % int(BASE)
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core, paleta
for _m in (tdvj_core, paleta):
    importlib.reload(_m)
A = paleta.ALBUM

VLIB = r'''# videos_lib — videos del artista (lo escribe modulos/show_videos/instalar.py; no editar aqui)
import os, re, shutil, subprocess, threading, time

CARPETA = project.folder + '/VIDEOS_ARTISTA'


def _hap():
    """Carpeta de los HAP: proyecto.json -> "videos_hap" (disco local, fuera de Drive: 1 min de HAP ~1.3 GB) o VIDEOS_ARTISTA/HAP."""
    try:
        import json
        d = json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('videos_hap')
    except Exception:
        d = None
    return (d or CARPETA + '/HAP').replace(chr(92), '/')


HAP = _hap()

EXT = ('.mov', '.mp4', '.m4v', '.avi', '.mkv', '.webm', '.mxf', '.wmv', '.mpg', '.mpeg', '.gif')
FFMPEG = [shutil.which('ffmpeg') or '', 'C:/Program Files (x86)/Common Files/AutoPod/ffmpeg/bin/ffmpeg.exe',
          'C:/ffmpeg/bin/ffmpeg.exe', 'C:/Program Files/ffmpeg/bin/ffmpeg.exe']
EST = {'cola': [], 'actual': '', 'hechos': 0, 'errores': [], 'corriendo': False}


def ffmpeg():
    return next((f for f in FFMPEG if f and os.path.exists(f)), None)


def stem(n):
    return os.path.splitext(os.path.basename(n))[0]


def originales():
    os.makedirs(HAP, exist_ok=True)
    return sorted(f for f in os.listdir(CARPETA) if os.path.isfile(CARPETA + '/' + f) and f.lower().endswith(EXT))


def clips():
    """Los ya convertidos: [stem] en orden."""
    if not os.path.isdir(HAP):
        return []
    return sorted(stem(f) for f in os.listdir(HAP) if f.lower().endswith('.mov') and not f.startswith('_conv_'))


def pendientes():
    out = []
    for f in originales():
        d = HAP + '/' + stem(f) + '.mov'
        if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(CARPETA + '/' + f):
            out.append(f)
    return out


def _uno(ff, f):
    s, tmp, fin = stem(f), HAP + '/_conv_' + stem(f) + '.mov', HAP + '/' + stem(f) + '.mov'
    vf = ('scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1,format=rgba')
    sin = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    r = subprocess.run([ff, '-y', '-loglevel', 'error', '-i', CARPETA + '/' + f, '-vf', vf, '-an',
                        '-c:v', 'hap', '-format', 'hap', tmp], capture_output=True, creationflags=sin)
    if r.returncode != 0 or not os.path.exists(tmp):
        if os.path.exists(tmp):
            os.remove(tmp)
        return (r.stderr or b'')[-300:].decode('utf-8', 'replace') or 'ffmpeg fallo'
    os.replace(tmp, fin)
    for t in ('1', '0'):
        subprocess.run([ff, '-y', '-loglevel', 'error', '-ss', t, '-i', fin, '-frames:v', '1', '-vf', 'scale=480:-2',
                        HAP + '/' + s + '.jpg'], capture_output=True, creationflags=sin)
        if os.path.exists(HAP + '/' + s + '.jpg'):
            break
    return None


def _trabajo(ff):
    while EST['cola']:
        f = EST['cola'].pop(0)
        EST['actual'] = f
        try:
            e = _uno(ff, f)
        except Exception as x:
            e = str(x)
        if e:
            EST['errores'].append((f, e))
        else:
            EST['hechos'] += 1
    EST['actual'] = ''
    EST['corriendo'] = False


def convertir():
    """Convierte en segundo plano lo que falte (uno a la vez). TD sigue andando; la UI se actualiza al terminar cada uno."""
    ff = ffmpeg()
    if ff is None:
        EST['errores'].append(('', 'no encontre ffmpeg'))
        return
    if not EST['corriendo']:
        EST['errores'] = []            # errores viejos: se vuelve a intentar
    cargado = parent().par.Clipnombre.eval()
    for f in [f for f in pendientes() if stem(f) == cargado]:
        EST['errores'].append((f, 'esta cargado: elige otro clip y vuelve a picar CONVERTIR'))
    nuevos = [f for f in pendientes() if f not in EST['cola'] and f != EST['actual'] and stem(f) != cargado]
    EST['cola'] += nuevos
    if EST['cola'] and not EST['corriendo']:
        EST['corriendo'] = True
        threading.Thread(target=_trabajo, args=(ff,), daemon=True).start()


def estado():
    """Texto para el boton CONVERTIR."""
    if EST['corriendo']:
        falta = len(EST['cola']) + 1
        return 'CONVIRTIENDO  ·  %s  ·  faltan %d' % (stem(EST['actual'])[:18], falta)
    if EST['errores']:
        return 'ERROR  ·  %s' % stem(EST['errores'][-1][0])[:22]
    n = len(pendientes())
    return 'CONVERTIR  ·  %d nuevo%s' % (n, '' if n == 1 else 's') if n else 'CONVERTIR  ·  todo listo'


def entrada():
    """Indice de switch2 que lleva a esta base."""
    sw = op('/project2/switch2')
    for i, o in enumerate(sw.inputs):
        for _ in range(4):
            if o is None:
                break
            if o.parent() == parent() or o == parent():
                return i
            o = o.inputs[0] if o.inputs else None
    return int(parent().name[4:]) - 1


def elegir(s, al_aire=True):
    b = parent()
    c = b.op('clip')
    if s not in clips() or c is None:
        return False
    c.par.file = HAP + '/' + s + '.mov'
    b.par.Clipnombre = s
    try:
        c.par.cuepulse.pulse()
    except Exception:
        pass
    if al_aire:
        op('/project2/switch2').par.index = entrada()
    return True


def al_aire():
    return int(op('/project2/switch2').par.index.eval()) == entrada()


_visto = [None]


def tick():
    """Cada medio segundo: si termino una conversion, rehace la pestana VIDEOS."""
    firma = (EST['hechos'], len(EST['errores']), EST['corriendo'], tuple(clips()))
    if firma != _visto[0]:
        nuevo = _visto[0] is not None
        _visto[0] = firma
        if nuevo and op('/project2/ui_perform') is not None:
            p = project.folder + '/modulos/show_videos/ui.py'
            exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), {'__file__': p})
'''

TICK = '''def onFrameStart(frame):
    if frame % 15 == 0:
        op('videos_lib').module.tick()
    return
'''


def extra(comp):
    core = tdvj_core
    pg = next((p for p in comp.customPages if p.name == 'Videos'), None) or comp.appendCustomPage('Videos')
    if not hasattr(comp.par, 'Clipnombre'):
        pg.appendStr('Clipnombre', label='Clip al aire')
    lib = core._new(comp, textDAT, 'videos_lib', -800, 300)
    lib.text = VLIB
    t = core._new(comp, executeDAT, 'videos_tick', -800, 150)
    t.text = TICK
    t.par.framestart = True
    m = core._new(comp, moviefileinTOP, 'clip', -600, 0)
    core._set(m, 'playmode', 'sequential')
    core._set_expr(m, 'speed', 'parent().par.Velocidad')
    core._set(m, 'audioloop', 'off')
    # EMPIEZA EN (min): el clip arranca y regresa (loop) desde ese minuto. 0 = desde el principio.
    if not hasattr(comp.par, 'Inicio'):
        p = pg.appendFloat('Inicio', label='Empieza en (min)')[0]
        p.normMin, p.normMax, p.min, p.clampMin = 0, 30, 0, True
        p.default, p.val = 0.0, 0.0
    core._set(m, 'trim', True)
    core._set(m, 'tstartunit', 'seconds')
    core._set_expr(m, 'tstart', 'parent().par.Inicio * 60')
    negro = core._new(comp, constantTOP, 'sin_clip', -600, -150)
    for pn, v in (('colorr', 0), ('colorg', 0), ('colorb', 0)):
        core._set(negro, pn, v)
    core._set(negro, 'outputresolution', 'custom')
    core._set_expr(negro, 'resolutionw', 'parent().par.Resw')
    core._set_expr(negro, 'resolutionh', 'parent().par.Resh')
    sw = core._new(comp, switchTOP, 'fuente', -400, 0)
    sw.inputConnectors[0].connect(negro)
    sw.inputConnectors[1].connect(m)
    sw.par.index.expr = "1 if parent().par.Clipnombre.eval() else 0"
    comp.op('glsl1').inputConnectors[0].connect(sw)
    # AUDIO: kick suavizado (sube seco, baja en ~0.25 s) para Golpe / Empuje / Pulso; Ritmo mueve la velocidad del clip
    ks = core._new(comp, selectCHOP, 'kick_sel', -800, -500)
    ks.inputConnectors[0].connect(comp.op('audio_in'))
    core._set(ks, 'channames', 'kick')
    kl = core._new(comp, lagCHOP, 'golpe_lag', -600, -500)
    kl.inputConnectors[0].connect(ks)
    core._set(kl, 'lag1', 0.0)
    core._set(kl, 'lag2', 0.25)
    core._set_expr(m, 'speed', 'parent().par.Velocidad * (1.0 + 1.5 * parent().par.Ritmo * parent().par.Energy)')
    return [('u_golpe', ["(op('golpe_lag')['kick'].eval() if op('golpe_lag') is not None and op('golpe_lag').numChans else 0.0)"
                         " * parent().par.Audioreact"])]


CONFIG = dict(
    base=BASE,
    shader='shaders/visuales/video.glsl',
    extra=extra,
    five_slots=[
        ('Intensity',  'u_intensity',  0.0, 2.0, 1.0),
        ('Velocidad',  'u_velocidad',  0.0, 2.0, 1.0),    # velocidad de reproduccion del clip
        ('Zoom',       'u_zoom',       1.0, 1.8, 1.0),
        ('Tinte',      'u_tinte',      0.0, 1.0, 0.0),    # 0 color original, 1 paleta del show
        ('Contraste',  'u_contraste',  0.0, 1.0, 0.3),
    ],
    signature_extras=[('Grano', 'u_grano', 0.0, 1.0, 0.0),
                      # AUDIO: cuanto reacciona cada cosa a la musica (0 = nada)
                      ('Golpe', 'u_a_golpe', 0.0, 1.0, 0.4),       # el kick abre la luz
                      ('Empuje', 'u_a_empuje', 0.0, 1.0, 0.3),     # el kick acerca la imagen
                      ('Pulsocolor', 'u_a_pulso', 0.0, 1.0, 0.2),  # en el golpe brinca hacia la paleta
                      ('Calor', 'u_a_calor', 0.0, 1.0, 0.0),       # los medios ondulan la imagen
                      ('Ritmo', 'u_a_ritmo', 0.0, 1.0, 0.0)],      # la velocidad del clip sigue la energia
    color_uniforms=[('Color%d' % i, 'u_color%d' % i, A[i - 1]) for i in (1, 2, 3, 4)],
)

b = op('/project2/' + BASE)
nueva = not hasattr(b.par, 'Audiomult')
antes = b.par.Clipnombre.eval() if hasattr(b.par, 'Clipnombre') else ''
AUD = ('Audioreact', 'Audiotarget', 'Audiomult')
guardado = {n: getattr(b.par, n).eval() for n in AUD if hasattr(b.par, n)}
tdvj_core.build_visual(**CONFIG)
if not b.fetch('nombre_fijo', '', search=False):
    b.store('nombre_fijo', 'VIDEOS')     # en la UI: "VIDEOS 10-4", no "BASE4" (la base no tiene builder propio)
if nueva or not guardado:
    # el video SI reacciona (Golpe / Empuje / Pulsocolor / Calor / Ritmo); el audio general mueve el Contraste (con
    # Intensity se quemaba el cielo)
    b.par.Audioreact, b.par.Audiotarget, b.par.Audiomult = True, 'Contraste', 0.3
else:
    for n, v in guardado.items():       # reconstruir no le cambia el audio al operador
        getattr(b.par, n).val = v
for n, _u, rgb in CONFIG['color_uniforms']:
    for k, v in zip('rgb', rgb):
        getattr(b.par, n + k).val = v
lib = b.op('videos_lib').module
import os
os.makedirs(lib.HAP, exist_ok=True)
if antes and antes in lib.clips():
    lib.elegir(antes, al_aire=False)
else:
    b.par.Clipnombre = ''
print('[ok] %s VIDEOS · carpeta' % BASE, lib.CARPETA, '· clips', lib.clips(), '· pendientes', lib.pendientes(), '· ffmpeg', lib.ffmpeg())
