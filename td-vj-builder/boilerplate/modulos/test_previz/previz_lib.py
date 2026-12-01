# previz_lib — PREVIZ del show (modulo test_previz). Lo escribe modulos/test_previz/instalar.py: no editar aqui.
# Camara, geometria (Script SOPs), ventana, GRABAR video, FOTOS de las vistas, FOTO / REEL de cada visual.
import os
import sys
import time
import math
import importlib
import importlib.util
import json

VISTAS = ['orbita', 'frente', 'publico', 'foh', 'iso', 'dron', 'lado']
FOTOS_VISTAS = ['frente', 'publico', 'iso', 'dron', 'foh']


def P():
    return me.parent()


# ---------- geometria ----------

def _abs(ruta):
    ruta = (ruta or '').strip()
    if ruta and not os.path.isabs(ruta):
        ruta = os.path.join(project.folder, ruta)
    return ruta.replace('\\', '/')


def _modulos():
    carpeta = project.folder + '/modulos/test_previz'
    if carpeta not in sys.path:
        sys.path.insert(0, carpeta)
    import previz_geo
    import previz_escena
    import previz_planos
    return previz_geo, previz_escena, previz_planos


def escena_ruta():
    r = _abs(P().par.Escena.eval())
    return r if r and os.path.exists(r) else ''


def geo():
    """(fabrica, encima): encima = escena.json de los planos (previz_escena) o el .py del show (previz.geo), si hay."""
    base, esc, _ = _modulos()
    if escena_ruta():
        return base, esc
    ruta = _abs(P().par.Geo.eval())
    if not ruta:
        return base, None
    if not os.path.exists(ruta):
        estado('no existe la geometria ' + ruta + ': uso la de fabrica')
        return base, None
    spec = importlib.util.spec_from_file_location('previz_geo_show', ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return base, m


def funcion(nombre):
    base, show = geo()
    if show is not None and hasattr(show, nombre):
        return getattr(show, nombre)
    return getattr(base, nombre)


def escena():
    r = escena_ruta()
    return _modulos()[1].cargar(r) if r else {}


def medidas():
    p = P().par
    return dict(ancho=p.Ancho.eval(), pantalla_w=p.Pantallaw.eval(), pantalla_h=p.Pantallah.eval(),
                elevacion=p.Elevacion.eval(), esc_alto=p.Escalto.eval(), esc_prof=p.Escprof.eval(),
                publico=p.Publico.eval(), manos=p.Manos.eval(), semilla=p.Semilla.eval(),
                hueco=(p.Povx.eval(), p.Povz.eval()), escena=escena_ruta(),
                usar=[int(x) for x in p.Pantallasusar.eval().replace(',', ' ').split() if x.isdigit()],
                canvas_w=_canvas()[0], canvas_h=_canvas()[1])


def _canvas():
    s = op('/project2/show')
    if s is not None and hasattr(s.par, 'W'):
        return int(s.par.W.eval()), int(s.par.H.eval())
    return 1920, 1080


def cocinar_sop(scriptOp, grupo):
    """onCook de los Script SOPs geo_*: arma los quads del grupo con uv."""
    scriptOp.clear()
    try:
        scriptOp.pointAttribs.create('uv', (0.0, 0.0, 0.0))
    except Exception:
        pass
    if grupo == 'publico' and not P().par.Publico.eval():
        return
    d = medidas()
    if grupo == 'reflejo':
        # la pantalla como espejo bajo el deck (el deck es semitransparente): reflejo plano de verdad
        y = funcion('altura_deck')(d) if hasattr(geo()[1] or geo()[0], 'altura_deck') else d['esc_alto']
        if escena_ruta() and not any(c.get('tipo') == 'deck' for c in escena().get('cajas', [])):
            return                                   # sin deck en los planos: nada que refleje
        quads = [(tuple((x, 2 * y - yy, z) for x, yy, z in v), uv) for v, uv in funcion('pantallas')(d)]
    else:
        quads = funcion(grupo)(d)
    for verts, uvs in quads:
        pts = []
        for k, (x, y, z) in enumerate(verts):
            pt = scriptOp.appendPoint()
            pt.x, pt.y, pt.z = x, y, z
            if uvs is not None:
                try:
                    pt.uv = (uvs[k][0], uvs[k][1], 0.0)
                except Exception:
                    pass
            pts.append(pt)
        poly = scriptOp.appendPoly(4, closed=True, addPoints=False)
        for k in range(4):
            poly[k].point = pts[k]


# ---------- camara ----------

def _vista():
    forzada = P().fetch('vista_forzada', None, search=False)
    return forzada or P().par.Vista.eval()


def _ojo_mira():
    p = P().par
    d = medidas()
    m = tuple(funcion('mira')(d))
    v = _vista()
    if v == 'orbita':
        a = math.radians(p.Angulo.eval() * math.sin(absTime.seconds * 2 * math.pi / max(1.0, p.Vuelta.eval())))
        dist = p.Distancia.eval()
        return (dist * math.sin(a), p.Altura.eval(), m[2] + dist * math.cos(a)), m
    if v == 'publico':
        return (p.Povx.eval(), p.Povh.eval(), p.Povz.eval()), m
    fijas = funcion('vistas')(d)
    return fijas.get(v, fijas['frente'])


def ojo(i):
    return _ojo_mira()[0][i]


def mira(i):
    return _ojo_mira()[1][i]


# ---------- estado ----------

def estado(txt):
    P().par.Estado = txt
    print('[previz]', txt)


def carpeta():
    c = P().par.Carpeta.eval().strip() or 'previz'
    if not os.path.isabs(c):
        c = os.path.join(project.folder, c)
    os.makedirs(c, exist_ok=True)
    return c


def _nombre():
    n = P().fetch('show', '', search=False) or project.name.split('.')[0]
    return ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in n) or 'show'


def _sello():
    return time.strftime('%Y%m%d_%H%M%S')


# ---------- ventana ----------

def ver():
    """Abre la ventana del previz; si ya esta abierta, la cierra (boton PREVIZ de la UI)."""
    w = P().op('ventana')
    if w.isOpen:
        w.par.winclose.pulse()
        P().par.Abierta = False
        estado('ventana cerrada')
        return
    w.par.winopen.pulse()
    P().par.Abierta = True
    estado('ventana abierta (otro toque en PREVIZ la cierra)')


# ---------- fuente ----------

def fuente_show():
    e = P().op('entrada')
    e.par.top.expr = "parent().par.Fuente.eval() if op(parent().par.Fuente.eval()) is not None else 'negro'"


def fuente_base(n):
    e = P().op('entrada')
    e.par.top.expr = ''
    e.par.top = '/project2/base%d/out1' % n


def bases():
    """Visuales para FOTO / REEL: la lista de la pagina Grabar, o las bases de visuales que tienen contenido."""
    txt = P().par.Bases.eval().replace(',', ' ').split()
    if txt:
        lista = [int(x) for x in txt if x.isdigit()]
    else:
        lib = project.folder + '/_lib'
        if lib not in sys.path:
            sys.path.insert(0, lib)
        try:
            import rig
            lista = list(rig.VISUAL_BASES)
        except Exception:
            lista = list(range(1, 17))
    ok = []
    for n in lista:
        b = op('/project2/base%d' % n)
        if b is not None and b.op('out1') is not None and b.allowCooking and len(b.children) > 2:
            ok.append(n)
    return ok


# ---------- GRABAR ----------

def _mfo(archivo, audio):
    m = P().op('grabar')
    m.par.file = archivo
    a = P().par.Audio.eval() if P().par.Conaudio.eval() else ''
    m.par.audiochop = a if (a and op(a) is not None and audio) else ''
    return m


def grabar(segundos=None, sufijo='video'):
    if P().fetch('grabando', False, search=False):
        estado('ya esta grabando')
        return
    seg = float(segundos or P().par.Duracion.eval())
    archivo = os.path.join(carpeta(), '%s_previz_%s_%s.mp4' % (_nombre(), sufijo, _sello())).replace('\\', '/')
    m = _mfo(archivo, True)
    P().store('grabando', True)
    P().par.Grabando = True
    m.par.record = True
    P().par.Ultimo = archivo
    estado('GRABANDO %d s -> %s' % (seg, os.path.basename(archivo)))
    run("op('%s').module.detener()" % me.path, delayMilliSeconds=int(seg * 1000))
    return archivo


def detener():
    m = P().op('grabar')
    m.par.record = False
    P().store('grabando', False)
    P().par.Grabando = False
    if P().fetch('reel', None, search=False):
        P().store('reel', None)
        fuente_show()
    estado('listo: ' + os.path.basename(P().par.Ultimo.eval()))


# ---------- FOTOS ----------

def foto(sufijo=None):
    o = P().op('out1')
    o.cook(force=True)
    archivo = os.path.join(carpeta(), '%s_previz_%s_%s.jpg' % (_nombre(), sufijo or _vista(), _sello())).replace('\\', '/')
    o.save(archivo)
    P().par.Ultimo = archivo
    return archivo


def fotos_vistas():
    """Una foto por vista (frente, publico, iso, dron, foh) con lo que esta al aire."""
    estado('fotos de las vistas...')
    _paso_vista(0, 6)


def _paso_vista(i, espera):
    vs = FOTOS_VISTAS
    if i >= len(vs):
        P().store('vista_forzada', None)
        estado('listo: %d fotos en %s' % (len(vs), carpeta()))
        return
    P().store('vista_forzada', vs[i])
    P().op('out1').cook(force=True)
    if espera > 0:
        run("op('%s').module._paso_vista(%d, %d)" % (me.path, i, espera - 1), delayFrames=1)
        return
    foto(vs[i])
    run("op('%s').module._paso_vista(%d, 6)" % (me.path, i + 1), delayFrames=1)


def fotos_visuales():
    """Una foto de cada visual en la pantalla del escenario (en la vista elegida), sin tocar lo que esta al aire."""
    bs = bases()
    if not bs:
        estado('no hay visuales con contenido')
        return
    estado('foto de %d visuales...' % len(bs))
    _paso_visual(bs, 0, int(P().par.Cuadros.eval()))


def _paso_visual(bs, i, espera):
    if i >= len(bs):
        fuente_show()
        estado('listo: %d fotos de visuales en %s' % (len(bs), carpeta()))
        return
    if espera == int(P().par.Cuadros.eval()):
        fuente_base(bs[i])
    b = op('/project2/base%d/out1' % bs[i])
    if b is not None:
        b.cook(force=True)
    P().op('out1').cook(force=True)
    if espera > 0:
        run("op('%s').module._paso_visual(%r, %d, %d)" % (me.path, bs, i, espera - 1), delayFrames=1)
        return
    foto('base%d' % bs[i])
    run("op('%s').module._paso_visual(%r, %d, %d)" % (me.path, bs, i + 1, int(P().par.Cuadros.eval())),
        delayFrames=1)


def reel():
    """Video con cada visual N segundos en la pantalla del escenario (para mandar al cliente)."""
    bs = bases()
    if not bs:
        estado('no hay visuales con contenido')
        return
    por = max(1.0, P().par.Porvisual.eval())
    P().store('reel', bs)
    fuente_base(bs[0])
    grabar(por * len(bs), 'reel')
    for k, n in enumerate(bs[1:], 1):
        run("op('%s').module._reel_cambio(%d)" % (me.path, n), delayMilliSeconds=int(por * 1000 * k))


def _reel_cambio(n):
    if P().fetch('reel', None, search=False):
        fuente_base(n)
        estado('REEL: base%d' % n)


# ---------- PLANOS del proyecto ----------

def cargar_planos():
    """CARGAR PLANOS: revisa la carpeta de planos, arma escena.json con lo que haya y monta el modelo 3D si viene."""
    _, esc, planos = _modulos()
    importlib.reload(planos)
    importlib.reload(esc)
    carpeta = _abs(P().par.Planos.eval() or 'PLANOS')
    os.makedirs(carpeta, exist_ok=True)
    ruta, msg = planos.armar(carpeta, _canvas(), P().par.Pitch.eval())
    if ruta:
        rel = os.path.relpath(ruta, project.folder).replace('\\', '/')
        P().par.Escena = rel if not rel.startswith('..') else ruta.replace('\\', '/')
    else:
        P().par.Escena = ''
    montar_modelo()
    recocinar()
    if ruta and P().par.Vista.eval() == 'orbita':
        P().par.Vista = 'frente'
    estado(msg)
    return msg


def quitar_planos():
    """Regresa al escenario de fabrica (no borra nada de la carpeta de planos)."""
    P().par.Escena = ''
    montar_modelo()
    recocinar()
    estado('escenario de fabrica')


def recocinar():
    for g in P().findChildren(name='geo_*', depth=1):
        s = g.op('sop')
        if s is not None:
            s.cook(force=True)


def _es_pantalla(nombre, claves):
    n = nombre.upper()
    return any(k.upper() in n for k in claves)


def montar_modelo():
    """Modelo 3D (FBX / OBJ / DAE / 3DS) de escena.json -> /project1/previz/modelo. Pantallas por nombre."""
    e = escena()
    m = e.get('modelo') or {}
    c = P()
    mod = c.op('modelo')
    if not m.get('archivo'):
        if mod is not None:
            mod.destroy()
        c.op('render').par.geometry = 'geo_*'
        return
    archivo = os.path.join(e['_carpeta'], m['archivo']).replace('\\', '/')
    if mod is None:
        mod = c.create(fbxCOMP, 'modelo')
        mod.nodeX, mod.nodeY = -250, -850
    if mod.par.file.eval() != archivo:
        mod.par.file = archivo
        for pn in ('imp', 'import', 'reimport'):
            p = getattr(mod.par, pn, None)
            if p is not None and p.isPulse:
                p.pulse()
                break
    run("op('%s').module._modelo_materiales()" % me.path, delayFrames=10)


def _modelo_materiales():
    e = escena()
    m = e.get('modelo') or {}
    c = P()
    mod = c.op('modelo')
    if mod is None:
        return
    claves = m.get('pantallas') or ['LED', 'SCREEN', 'PANTALLA']
    geos = mod.findChildren(type=geometryCOMP)
    # escala: auto = por el tamano del modelo (un FBX en cm o mm se ve gigante)
    esc = m.get('escala', 'auto')
    if esc == 'auto':
        for pn in ('sx', 'sy', 'sz'):
            getattr(mod.par, pn).val = 1.0
        lado = 0.0
        for g in geos:
            try:
                b = g.computeBounds()
                lado = max(lado, b.size.x, b.size.y, b.size.z)
            except Exception:
                pass
        # un escenario / venue mide de 3 a 120 m: m -> 1 · cm -> 0.01 · mm -> 0.001 (si ninguno cae, el mas cercano)
        cand = (1.0, 0.01, 0.001)
        esc = next((k for k in cand if 3.0 <= lado * k <= 120.0), None) or min(cand, key=lambda k: abs(math.log10(max(lado * k, 1e-6) / 20.0)))
    for pn in ('sx', 'sy', 'sz'):
        p = getattr(mod.par, pn, None)
        if p is not None:
            p.val = float(esc)
    for pn, v in zip(('tx', 'ty', 'tz', 'rx', 'ry', 'rz'), list(m.get('mover', [0, 0, 0])) + list(m.get('girar', [0, 0, 0]))):
        p = getattr(mod.par, pn, None)
        if p is not None:
            p.val = float(v)
    # pantallas del modelo: con su slice si el XML tiene uno del mismo nombre (si no, toda la salida)
    tabla = {}
    if e.get('slices_xml'):
        try:
            tabla, comp = _modulos()[1].slices(os.path.join(e['_carpeta'], e['slices_xml']))
        except Exception:
            tabla = {}
    pant, otras = [], 0
    for g in geos:
        if _es_pantalla(g.name, claves):
            g.par.material = _mat_slice(g.name, tabla)
            pant.append(g.name)
        else:
            g.par.material = c.op('mat_estructura').path
            otras += 1
    c.op('render').par.geometry = 'geo_* ' + ' '.join(g.path for g in geos)   # solo geometria (no sus luces ni camaras)
    c.store('modelo_info', (pant, otras, esc))
    extra = ''
    if not pant and not e.get('pantallas'):
        n = detectar_pantallas()
        extra = ' · %d pantallas detectadas por forma (en escena.json)' % n if n else \
            ' · no encontre pantallas: ponlas en escena.json -> pantallas (o pidele a Claude)'
    estado('modelo %s: %d piezas · %s · escala %g%s' % (
        os.path.basename(m['archivo']), len(geos), ('pantallas por nombre: ' + ', '.join(pant[:6])) if pant else
        'ninguna pieza se llama LED / SCREEN / PANTALLA', float(esc), extra))


def detectar_pantallas(max_puntos=60000):
    """Pantallas dentro del modelo por FORMA: pedazos (conectados) delgados, de mas de 1 m, verticales y colgados.
    Las escribe en escena.json -> pantallas (centro, ancho, alto, giro) y la salida va encima, sin necesitar UV."""
    import numpy as np
    e = escena()
    mod = P().op('modelo')
    hallados = []
    for g in mod.findChildren(type=geometryCOMP):
        s = next((h for h in g.children if h.family == 'SOP' and h.render), None)
        if s is None or s.numPoints < 4 or s.numPoints > max_puntos:
            continue
        M = g.worldTransform
        o = M * tdu.Position(0, 0, 0)
        base = np.array([[(M * tdu.Position(*u))[i] - o[i] for i in range(3)] for u in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
        pts = np.array([(p.x, p.y, p.z) for p in s.points]) @ base + np.array([o[0], o[1], o[2]])
        # pedazos conectados (union-find por puntos de cada primitiva)
        padre = list(range(len(pts)))

        def raiz(a):
            while padre[a] != a:
                padre[a] = padre[padre[a]]
                a = padre[a]
            return a
        for pr in s.prims:
            idx = [v.point.index for v in pr]
            r0 = raiz(idx[0])
            for i in idx[1:]:
                r = raiz(i)
                if r != r0:
                    padre[r] = r0
        grupos = {}
        for i in range(len(pts)):
            grupos.setdefault(raiz(i), []).append(i)
        for idx in grupos.values():
            if len(idx) < 4:
                continue
            P_ = pts[idx]
            cen = P_.mean(axis=0)
            _, _, vt = np.linalg.svd(P_ - cen, full_matrices=False)
            proy = (P_ - cen) @ vt.T
            ext = proy.max(axis=0) - proy.min(axis=0)
            mid = (proy.max(axis=0) + proy.min(axis=0)) / 2
            cen = cen + mid @ vt
            nrm = vt[2]
            colgada = P_[:, 1].min() > 1.0                     # una pared o una puerta llega al piso; una pantalla colgada no
            if ext[2] > 0.3 or ext[1] < 0.8 or ext[0] < 1.0 or abs(nrm[1]) > 0.6 or not colgada:
                continue
            if nrm[2] < 0:
                nrm = -nrm                                   # que vea al publico (+Z)
            # ancho = el eje mas horizontal de los dos grandes
            a0, a1 = vt[0], vt[1]
            if abs(a0[1]) > abs(a1[1]):
                a0, a1, ext = a1, a0, (ext[1], ext[0], ext[2])
            ry = math.degrees(math.atan2(nrm[0], nrm[2]))
            rx = -math.degrees(math.asin(max(-1.0, min(1.0, nrm[1]))))
            hallados.append({'centro': [round(float(x), 3) for x in cen + nrm * (ext[2] / 2 + 0.02)],
                             'ancho': round(float(ext[0]), 3), 'alto': round(float(ext[1]), 3),
                             'giro': [round(rx, 1), round(ry, 1), 0], 'pieza': g.name})
    unicos = []
    for p in sorted(hallados, key=lambda p: -p['ancho'] * p['alto']):        # la misma pantalla en dos piezas: una sola
        if all(sum((a - b) ** 2 for a, b in zip(p['centro'], q['centro'])) > 0.5 ** 2 for q in unicos):
            unicos.append(p)
    hallados = sorted(unicos, key=lambda p: p['centro'][0])
    tabla = {}
    if e.get('slices_xml'):
        try:
            tabla, _ = _modulos()[1].slices(os.path.join(e['_carpeta'], e['slices_xml']))
        except Exception:
            tabla = {}
    nombres = list(tabla)
    for i, p in enumerate(hallados):
        p['nombre'] = 'Pantalla %d' % (i + 1)
        if len(nombres) == len(hallados):
            p['slice'] = nombres[i]                          # mismo numero de slices: en orden de izquierda a derecha
    if hallados:
        ruta = escena_ruta()
        datos = json.load(open(ruta, encoding='utf-8'))
        datos['pantallas'] = hallados
        datos['_nota_pantallas'] = ('Detectadas por forma en el modelo (piezas delgadas, verticales y colgadas). '
                                    'Revisa / corrige centro, ancho, alto, giro, y canvas o slice de cada una.')
        if not (datos.get('publico') or {}).get('zona'):
            xs = [p['centro'][0] for p in hallados]
            zs = max(p['centro'][2] for p in hallados)
            datos.setdefault('publico', {})['zona'] = [round(min(xs) - 6, 1), round(zs + 5, 1), round(max(xs) + 6, 1), round(zs + 17, 1)]
        json.dump(datos, open(ruta, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
        recocinar()
    return len(hallados)


def _mat_slice(nombre, tabla):
    """Material de una pantalla del modelo: la salida completa, o el pedazo de su slice (crop)."""
    c = P()
    sl = next((k for k in tabla if k.upper() == nombre.upper() or k.upper() in nombre.upper()), None)
    if not sl:
        return c.op('mat_pantalla').path
    x, y, w, h = tabla[sl]
    W, H = _canvas()
    n = 'slice_' + ''.join(ch if ch.isalnum() else '_' for ch in sl)
    cr = c.op('crop_' + n) or c.create(cropTOP, 'crop_' + n)
    cr.inputConnectors[0].connect(c.op('entrada'))
    cr.par.cropleft, cr.par.cropright = x / W, (x + w) / W
    cr.par.cropbottom, cr.par.croptop = 1 - (y + h) / H, 1 - y / H
    mt = c.op('mat_' + n) or c.create(constantMAT, 'mat_' + n)
    mt.par.colormap = cr.name
    for ch in 'rgb':
        getattr(mt.par, 'color' + ch).expr = 'parent().par.Brillo'
    return mt.path
