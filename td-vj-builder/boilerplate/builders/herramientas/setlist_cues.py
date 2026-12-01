# setlist_cues.py — CUES POR CANCION sobre el setlist (show_setlist). Idempotente. De ACHAL (2026-11-25).
#   GUARDAR CUE  = foto de lo que esta al aire: escena (+ sus parametros), visual y FX (+ sus sliders, Audio incluido;
#                  en VIDEOS tambien el clip). Va a control/cues.json, por NOMBRE de cancion (reordenar no la pierde).
#   PONER CUE    = la vuelve a poner. Con AUTO prendido se pone sola al cambiar de cancion (Siguiente, clic en la lista).
#   BORRAR CUE   = la quita de esa cancion.
#   Los colores no van en la cue: siguen a la Paleta de color.
# Pagina Setlist del hub (seccion CUES POR CANCION) y pie del panel Setlist de la UI (modulos/show_setlist/ui.py).
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
S = op('/project2/show')
if S is None or S.op('setlist_lib') is None:
    raise SystemExit('[alto] falta el modulo show_setlist')

LIB = r'''# cues_lib — cues por cancion (lo escribe builders/herramientas/setlist_cues.py; no editar aqui)
import json, os, time

ARCHIVO = 'control/cues.json'
ESC = '/project2/base17/escena_modular'
NO = ('Header', 'OP', 'CHOP', 'TOP', 'DAT', 'COMP', 'SOP', 'MAT', 'Object', 'Python', 'File', 'Folder')


def ruta():
    return project.folder + '/' + ARCHIVO


def leer():
    try:
        with open(ruta(), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def escribir(d):
    tmp = ruta() + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, ruta())
    me.store('cache', d)


def todas():
    d = me.fetch('cache', None, search=False)
    if d is None:
        d = leer()
        me.store('cache', d)
    return d


def cancion(n=None):
    L = op('setlist_lib').module
    return L.nombre(L.actual() if n is None else int(n))


def tiene(n=None):
    c = cancion(n)
    return bool(c) and c in todas()


def marca(n):
    return '   ●' if tiene(n) else ''


def pars(comp, paginas):
    out = {}
    if comp is None:
        return out
    for g in comp.customPages:
        if g.name not in paginas:
            continue
        for p in g.pars:
            if p.mode != ParMode.CONSTANT or p.readOnly or p.isPulse or p.style in NO:
                continue
            if p.style in ('RGB', 'RGBA'):
                continue                       # los colores siguen a la paleta
            out[p.name] = p.eval()
    return out


def base_de(sw_nombre, k):
    sw = op('/project2/' + sw_nombre)
    lib = 'vis_knobs_lib' if sw_nombre == 'switch2' else 'fx_knobs_lib'
    if k >= len(sw.inputs):
        return None
    return op('/project2/' + lib).module.resolve(sw.inputs[k])


def foto():
    e = op(ESC)
    modo = e.par.Modoescena.eval()
    kv = int(op('/project2/switch2').par.index.eval())
    kf = int(op('/project2/switch23').par.index.eval())
    bv, bf = base_de('switch2', kv), (base_de('switch23', kf) if kf else None)
    return {'escena': {'modo': modo, 'pars': pars(e.op(modo), ('Layout', 'Audio'))},
            'visual': {'index': kv, 'base': bv.name if bv else '', 'pars': pars(bv, ('Visual', 'Audio', 'Videos'))},
            'fx': {'index': kf, 'base': bf.name if bf else '', 'pars': pars(bf, ('Filter', 'Audio'))},
            'guardada': time.strftime('%Y-%m-%d %H:%M')}


def aviso(msg):
    me.store('aviso', (time.time(), msg))


def guardar(n=None):
    c = cancion(n)
    if not c:
        aviso('Setlist vacio')
        return
    d = dict(leer())
    d[c] = foto()
    escribir(d)
    aviso('Cue guardada')
    debug('cue guardada: ' + c)


def borrar(n=None):
    c = cancion(n)
    d = dict(leer())
    if c in d:
        del d[c]
        escribir(d)
        aviso('Cue borrada')


def poner_pars(comp, valores):
    if comp is None:
        return
    for k, v in valores.items():
        p = getattr(comp.par, k, None)
        if p is None or p.mode != ParMode.CONSTANT or p.readOnly:
            continue
        if k == 'Clipnombre':
            L = comp.op('videos_lib')
            if L is not None and v and p.eval() != v:
                L.module.elegir(v)
            continue
        try:
            p.val = v
        except Exception:
            pass


def poner(n=None):
    c = cancion(n)
    q = todas().get(c)
    if not q:
        return False
    e = op(ESC)
    es = q.get('escena', {})
    if es.get('modo') in e.par.Modoescena.menuNames:
        e.par.Modoescena = es['modo']
        poner_pars(e.op(es['modo']), es.get('pars', {}))
    pad = op('/project2/pad_lib').module
    for clave, sw in (('visual', 'switch2'), ('fx', 'switch23')):
        x = q.get(clave, {})
        k = int(x.get('index', 0))
        b = base_de(sw, k) if (k or sw == 'switch2') else None
        if x.get('base') and (b is None or b.name != x['base']):
            continue                           # esa entrada ya no es el mismo visual / FX: no la toco
        pad.elegir(sw, k)
        poner_pars(b, x.get('pars', {}))
    aviso('Cue puesta')
    return True


def al_cambiar():
    if parent().par.Cueauto.eval():
        poner()


def reciente():
    t, m = me.fetch('aviso', (0, ''), search=False)
    return m if time.time() - t < 3.0 else ''


def texto_guardar():
    m = reciente()
    if m:
        return m
    return 'GUARDAR CUE  ·  %02d' % op('setlist_lib').module.actual()


def estado():
    q = todas().get(cancion())
    if not q:
        return 'Sin cue'
    return '%s · %s · %s  (%s)' % (q['escena'].get('modo', '').replace('layout_rs_', '').replace('_', ' '),
                                  q['visual'].get('base', ''), q['fx'].get('base') or 'sin FX', q.get('guardada', ''))
'''

EXEC = '''# cues_exec — Cancion cambia -> poner su cue (si AUTO); pulsos Guardar / Poner / Borrar
def onValueChange(par, prev):
    if par.name == 'Cancion':
        run("op('/project2/show/cues_lib').module.al_cambiar()", delayFrames=1)
    return


def onPulse(par):
    m = op('cues_lib').module
    {'Cueguardar': m.guardar, 'Cueponer': m.poner, 'Cueborrar': m.borrar}[par.name]()
    return
'''

pg = next(g for g in S.customPages if g.name == 'Setlist')
if not hasattr(S.par, 'Cueauto'):
    pg.appendToggle('Cueauto', label='Al cambiar de cancion, poner su cue')
    S.par.Cueauto = True
for name, label in (('Cueguardar', 'Guardar cue en esta cancion'), ('Cueponer', 'Volver a poner la cue'),
                    ('Cueborrar', 'Borrar la cue de esta cancion')):
    if not hasattr(S.par, name):
        pg.appendPulse(name, label=label)
if not hasattr(S.par, 'Cueestado'):
    pg.appendStr('Cueestado', label='Cue de esta cancion')
q = S.par.Cueestado
q.readOnly = False
q.expr = "me.op('cues_lib').module.estado() if me.op('cues_lib') and absTime.frame >= 0 else ''"
q.mode = ParMode.EXPRESSION
q.readOnly = True

lib = S.op('cues_lib') or S.create(textDAT, 'cues_lib')
lib.text = LIB
lib.unstore('cache')
lib.nodeX, lib.nodeY = -400, -1300
ex = S.op('cues_exec') or S.create(parameterexecuteDAT, 'cues_exec')
ex.text = EXEC
ex.par.op = S.path
ex.par.pars = 'Cancion Cueguardar Cueponer Cueborrar'
ex.par.valuechange = True
ex.par.onpulse = True
ex.nodeX, ex.nodeY = -200, -1300

exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
secciones(S, 'Setlist', [('Hsetlistahora', 'Ahora', ['Cancion', 'Cancionnombre', 'Cancionsigue', 'Setlistant', 'Setlistsig']),
                         ('Hsetlistcues', 'Cues por cancion', ['Cueguardar', 'Cueponer', 'Cueauto', 'Cueestado', 'Cueborrar']),
                         ('Hsetlistlista', 'Lista', ['Setlistver', 'Setlisteditar', 'Setlistrecargar'])])
print('[ok] cues por cancion: %d guardadas en %s · AUTO %s' % (len(lib.module.todas()), 'control/cues.json', bool(S.par.Cueauto.eval())))
