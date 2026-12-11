# =============================================================
# td_mcp_callbacks.py — callbacks del Web Server DAT de /project2/td_mcp
# Lo copia setup_td_mcp.py al Text DAT 'callbacks'. Editar aqui y volver a correr el setup.
# Protocolo: POST /api  {"cmd": "...", "args": {...}}  header X-TD-MCP-Token
# Solo acepta 127.0.0.1 / ::1. Sin eval: solo correr_script (dentro de project.folder).
# =============================================================
import json, os, io, sys, traceback, contextlib, tempfile, time

MAX_ITEMS = 400


def _token():
    return parent().fetch('td_mcp_token', '')


def _readonly():
    try:
        return bool(parent().par.Readonly.eval())
    except Exception:
        return False


def _jsonable(v):
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    try:
        return v.path  # OPs
    except Exception:
        return str(v)


def _op(ruta):
    o = op(ruta) if ruta else None
    if o is None:
        raise ValueError('No existe el operador: %s' % ruta)
    return o


# ---------------- comandos ----------------

def cmd_estado(a):
    return {'proyecto': project.name, 'carpeta': project.folder, 'readonly': _readonly(),
            'td': app.version + '.' + str(app.build), 'fps': round(project.cookRate, 2),
            'frame': absTime.frame}


def cmd_correr_script(a):
    if _readonly():
        raise PermissionError('Modo solo-lectura activo (td_mcp Readonly).')
    raiz = os.path.realpath(project.folder)
    ruta = a.get('ruta', '')
    full = os.path.realpath(ruta if os.path.isabs(ruta) else os.path.join(raiz, ruta))
    if os.path.commonpath([raiz, full]) != raiz:
        raise PermissionError('Solo se corren scripts dentro de project.folder (%s)' % raiz)
    if not full.lower().endswith('.py') or not os.path.isfile(full):
        raise ValueError('No es un .py existente: %s' % full)
    code = open(full, encoding='utf-8').read()
    import td
    g = {k: getattr(td, k) for k in dir(td) if not k.startswith('_')}
    g.update({'__name__': '__main__', '__file__': full, 'me': me})
    buf = io.StringIO()
    ok, err = True, ''
    t0 = time.time()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile(code, full, 'exec'), g)
        except SystemExit:
            pass
        except Exception:
            ok, err = False, traceback.format_exc()
    return {'ok': ok, 'salida': buf.getvalue(), 'error': err,
            'segundos': round(time.time() - t0, 3), 'ruta': full}


def cmd_errores(a):
    raiz = _op(a.get('ruta_op') or '/project2')
    ops = [raiz] + (raiz.findChildren() if raiz.isCOMP else [])
    res, total = [], 0
    for o in ops:
        try:
            e, w = o.errors(), o.warnings()
            s = o.scriptErrors() if hasattr(o, 'scriptErrors') else ''
        except Exception:
            continue
        if e or w or s:
            total += 1
            if len(res) < MAX_ITEMS:
                d = {'op': o.path, 'tipo': o.OPType}
                if e: d['errores'] = e
                if w: d['warnings'] = w
                if s: d['script'] = s
                res.append(d)
    return {'revisados': len(ops), 'con_problemas': total, 'items': res,
            'recortado': total > len(res)}


CAP_PANEL = '_cap_mcp'          # TOP temporal en /project2 para ver un panel (la UI) como imagen
CAP_CUADROS = 4                  # cuadros que espera antes de tomar la foto


def _ventana_de(t):
    """Window COMP abierto que muestra este panel (ej. /perform -> /project2/ui_perform), o None."""
    for w in root.findChildren(type=windowCOMP):
        try:
            if w.isOpen and w.par.winop.eval() is not None and w.par.winop.eval().path == t.path:
                return w
        except Exception:
            continue
    return None


def _captura_panel(t):
    """Panel COMP (ej. /project2/ui_perform) -> TOP con su imagen. Dos pasos: la primera llamada crea el TOP y
    regresa None (el servidor vuelve a preguntar); a los CAP_CUADROS cuadros regresa el TOP y ver_salida lo borra
    (por si acaso tambien se borra solo a los 300 cuadros).
    - Con la ventana de ese panel abierta (Window COMP, ej. /perform): Screen Grab TOP del monitor de esa ventana,
      recortado a ella = la UI tal cual se ve (textos, miniaturas, video). Si otra ventana la tapa, sale eso.
    - Sin ventana: OP Viewer TOP. OJO (TD 2023.11600): fuera de pantalla solo pinta las cajas, sin textos ni
      imagenes; y rendir la UI asi baja los FPS (de 30 a ~4)."""
    R = op('/project2')
    c = R.op(CAP_PANEL)
    if c is not None and c.fetch('para', '', search=False) != t.path:
        c.destroy()
        c = None
    if c is None:
        w = _ventana_de(t)
        if w is not None:
            c = R.create(screengrabTOP, CAP_PANEL)
            k = int(w.par.monitor.eval()) if hasattr(w.par, 'monitor') else 0
            m = monitors[k] if 0 <= k < len(monitors) else None
            c.par.source = str(k + 1)            # 'Display N' (1 = el primero); 0 = escritorio completo
            if m is not None and (w.par.winw.eval() < m.width or w.par.winh.eval() < m.height):
                x0 = float(w.par.winoffsetx.eval()) / m.width
                y0 = float(w.par.winoffsety.eval()) / m.height
                c.par.left, c.par.right = x0, x0 + float(w.par.winw.eval()) / m.width
                c.par.bottom, c.par.top = y0, y0 + float(w.par.winh.eval()) / m.height
            c.store('como', 'pantalla (%s, monitor %d)' % (w.path, k))
        else:
            c = R.create(opviewerTOP, CAP_PANEL)
            c.par.opviewer = t.path
            c.par.outputresolution = 'custom'
            c.par.resolutionw = max(int(t.par.w.eval()), 16)
            c.par.resolutionh = max(int(t.par.h.eval()), 16)
            c.store('como', 'OP Viewer: sin ventana abierta solo salen las cajas, sin textos ni imagenes')
        c.nodeX, c.nodeY = -800, 2600
        c.store('para', t.path)
        c.store('desde', absTime.frame)
        run("op('/project2/%s').destroy() if op('/project2/%s') is not None else None" % (CAP_PANEL, CAP_PANEL),
            delayFrames=300)
        return None
    if absTime.frame - c.fetch('desde', absTime.frame, search=False) < CAP_CUADROS:
        return None
    return c


def cmd_ver_salida(a):
    t = _op(a.get('ruta_top'))
    cap = None
    if t.isCOMP:
        # COMP con salida TOP (ej. blend_switch): usar su primer Out TOP
        outs = [o for o in t.findChildren(type=outTOP, depth=1)]
        outs.sort(key=lambda o: (o.par.index.eval() if hasattr(o.par, 'index') else 0, o.name))
        if outs:
            t = outs[0]
        elif t.isPanel:
            # panel sin Out TOP (la UI de perform, un boton...): se ve con un OP Viewer TOP temporal
            cap = _captura_panel(t)
            if cap is None:
                return {'esperar': True}
            t = cap
        else:
            raise ValueError('%s es un COMP sin Out TOP (y no es un panel)' % t.path)
    if not t.isTOP:
        raise ValueError('%s no es un TOP (ni COMP con Out TOP)' % t.path)
    fmt = (a.get('formato') or 'png').lower().strip('.')
    if fmt not in ('png', 'jpg'):
        fmt = 'png'
    carpeta = os.path.join(tempfile.gettempdir(), 'td_mcp')
    os.makedirs(carpeta, exist_ok=True)
    nombre = t.path.strip('/').replace('/', '__') + '_' + str(int(time.time())) + '.' + fmt
    ruta = os.path.join(carpeta, nombre)
    t.cook(force=True)
    t.save(ruta)
    res = {'ruta': ruta, 'ancho': t.width, 'alto': t.height}
    # preview JPG (un PNG 1080p pesa ~4-5 MB y no cabe en la respuesta del MCP)
    if fmt == 'png':
        prev = ruta[:-4] + '_preview.jpg'
        try:
            t.save(prev)
            res['preview'] = prev
        except Exception:
            pass
    if cap is not None:
        res['panel'] = cap.fetch('para', '', search=False)
        res['captura'] = cap.fetch('como', '', search=False)
        cap.destroy()
    return res


def cmd_leer_parametros(a):
    o = _op(a.get('ruta'))
    solo_custom = bool(a.get('solo_custom', False))
    filtro = (a.get('filtro') or '').lower()
    pars = o.customPars if solo_custom else o.pars()
    res = []
    for p in pars:
        if filtro and filtro not in p.name.lower() and filtro not in p.label.lower():
            continue
        d = {'name': p.name, 'label': p.label, 'page': p.page.name if p.page else '',
             'val': _jsonable(p.eval()), 'mode': str(p.mode).split('.')[-1], 'style': p.style}
        if p.mode == ParMode.EXPRESSION: d['expr'] = p.expr
        if p.mode == ParMode.BIND: d['bind'] = p.bindExpr
        if p.isMenu: d['menu'] = list(p.menuNames or [])
        res.append(d)
        if len(res) >= MAX_ITEMS:
            break
    return {'op': o.path, 'tipo': o.OPType, 'pars': res}


def cmd_cambiar_parametro(a):
    if _readonly():
        raise PermissionError('Modo solo-lectura activo (td_mcp Readonly).')
    o = _op(a.get('ruta'))
    nombre = a.get('par')
    p = getattr(o.par, nombre, None)
    if p is None:
        raise ValueError('%s no tiene el parametro %s' % (o.path, nombre))
    if p.mode == ParMode.EXPRESSION and not a.get('forzar'):
        raise ValueError('%s.%s tiene expresion (%s). Usa forzar=true para pisarla.' % (o.path, nombre, p.expr))
    v = a.get('valor')
    antes = _jsonable(p.eval())
    if p.isMenu and isinstance(v, str) and v not in p.menuNames and v in p.menuLabels:
        v = p.menuNames[list(p.menuLabels).index(v)]
    elif p.isToggle and isinstance(v, str):
        v = v.lower() in ('1', 'true', 'on', 'si', 'sí')
    elif (p.isFloat or p.isNumber) and isinstance(v, str):
        v = float(v)
    if p.isNumber and not p.isFloat and isinstance(v, float):
        v = int(round(v))
    if p.mode == ParMode.EXPRESSION:
        p.mode = ParMode.CONSTANT
    p.val = v
    return {'op': o.path, 'par': nombre, 'antes': antes, 'ahora': _jsonable(p.eval())}


def cmd_listar_nodos(a):
    o = _op(a.get('ruta') or '/project2')
    prof = max(1, int(a.get('profundidad') or 1))
    hijos = o.findChildren(maxDepth=prof) if o.isCOMP else []
    res = []
    for c in hijos[:MAX_ITEMS]:
        d = {'path': c.path, 'tipo': c.OPType}
        try:
            if c.isTOP or c.isCHOP or c.isSOP or c.isDAT:
                if c.inputs: d['in'] = [i.path for i in c.inputs if i]
        except Exception:
            pass
        res.append(d)
    return {'op': o.path, 'total': len(hijos), 'nodos': res, 'recortado': len(hijos) > MAX_ITEMS}


# ---------------- v2 (2026-12-01): entender la red sin escribir scripts ----------------

def _td_globals():
    import td
    g = {k: getattr(td, k) for k in dir(td) if not k.startswith('_')}
    g.update({'__name__': '__main__', 'me': me})
    return g


def cmd_ejecutar_python(a):
    """Python directo (sin crear un .py). Si la ultima linea es una expresion, regresa su valor."""
    if _readonly():
        raise PermissionError('Modo solo-lectura activo (td_mcp Readonly).')
    import ast
    code = a.get('codigo') or ''
    g = _td_globals()
    buf = io.StringIO()
    ok, err, valor = True, '', None
    t0 = time.time()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            arbol = ast.parse(code, '<mcp>', 'exec')
            ultima = arbol.body.pop() if arbol.body and isinstance(arbol.body[-1], ast.Expr) else None
            exec(compile(arbol, '<mcp>', 'exec'), g)
            if ultima is not None:
                valor = eval(compile(ast.Expression(ultima.value), '<mcp>', 'eval'), g)
        except SystemExit:
            pass
        except Exception:
            ok, err = False, traceback.format_exc()
    return {'ok': ok, 'salida': buf.getvalue(), 'error': err, 'valor': None if valor is None else repr(valor)[:20000],
            'segundos': round(time.time() - t0, 3), 'ruta': '<python directo>'}


def _banderas(o):
    b = []
    for n, txt in (('bypass', 'bypass'), ('display', 'display'), ('render', 'render'), ('lock', 'lock')):
        try:
            if getattr(o, n):
                b.append(txt)
        except Exception:
            pass
    try:
        if o.isCOMP and not o.allowCooking:
            b.append('sin cook')
    except Exception:
        pass
    return b


def cmd_leer_red(a):
    """La red como diagrama: cada nodo con tipo, de donde le llega y a donde sale, banderas y comentario."""
    o = _op(a.get('ruta') or '/project2')
    prof = max(1, int(a.get('profundidad') or 1))
    filtro = (a.get('filtro') or '').lower()
    hijos = o.findChildren(maxDepth=prof) if o.isCOMP else [o]
    hijos = [c for c in hijos if c.OPType != 'annotateCOMP']
    if filtro:
        hijos = [c for c in hijos if filtro in c.name.lower() or filtro in c.OPType.lower()]
    hijos.sort(key=lambda c: (c.parent().path, -c.nodeY, c.nodeX))
    base = o.path.rstrip('/') + '/'
    corto = lambda p: p[len(base):] if p.startswith(base) else p
    lineas = []
    for c in hijos[:MAX_ITEMS]:
        try:
            ins = [corto(i.path) for i in c.inputs if i]
            outs = [corto(x.path) for x in c.outputs if x]
        except Exception:
            ins, outs = [], []
        try:
            ins += ['(comp) ' + corto(i.owner.path) for i in c.inputCOMPs if i] if c.isCOMP else []
        except Exception:
            pass
        l = '%s [%s]' % (corto(c.path), c.OPType)
        if ins:
            l += '  <- ' + ', '.join(ins)
        if outs:
            l += '  -> ' + ', '.join(outs)
        bb = _banderas(c)
        if bb:
            l += '  {' + ', '.join(bb) + '}'
        try:
            e = (c.errors(recurse=False) or c.warnings(recurse=False) or '').strip()
            if e:
                l += '  !! ' + e.splitlines()[0][:100]
        except Exception:
            pass
        if c.comment:
            l += '  # ' + c.comment[:80]
        lineas.append(l)
    return {'op': o.path, 'total': len(hijos), 'recortado': len(hijos) > MAX_ITEMS, 'red': '\n'.join(lineas)}


def cmd_valores_chop(a):
    """Valores de un CHOP ahora mismo (audio, MIDI, perform...). Canales largos: min / max / promedio."""
    o = _op(a.get('ruta'))
    if not o.isCHOP:
        raise ValueError('%s no es un CHOP' % o.path)
    filtro = (a.get('filtro') or '').lower()
    res = {}
    for c in o.chans():
        if filtro and filtro not in c.name.lower():
            continue
        if o.numSamples <= 4:
            res[c.name] = [round(v, 4) for v in c.vals]
        else:
            v = c.vals
            res[c.name] = {'ahora': round(c.eval(), 4), 'min': round(min(v), 4), 'max': round(max(v), 4),
                           'prom': round(sum(v) / len(v), 4)}
        if len(res) >= MAX_ITEMS:
            break
    return {'op': o.path, 'canales': o.numChans, 'muestras': o.numSamples, 'rate': o.rate, 'valores': res}


def cmd_leer_dat(a):
    """Texto de un DAT (o su tabla, renglon por renglon)."""
    o = _op(a.get('ruta'))
    if not o.isDAT:
        raise ValueError('%s no es un DAT' % o.path)
    maxf = int(a.get('max_filas') or 200)
    if o.isTable:
        filas = [[c.val for c in o.row(r)] for r in range(min(o.numRows, maxf))]
        return {'op': o.path, 'tabla': True, 'filas': o.numRows, 'cols': o.numCols, 'datos': filas}
    t = o.text
    return {'op': o.path, 'tabla': False, 'caracteres': len(t), 'texto': t[:60000], 'recortado': len(t) > 60000}


def cmd_rendimiento(a):
    """Que esta cocinando y cuanto cuesta (ms CPU + GPU del ultimo cuadro), de lo mas caro a lo mas barato."""
    o = _op(a.get('ruta') or '/')
    n = int(a.get('top') or 25)
    f = absTime.frame
    filas, total = [], 0.0
    for c in o.findChildren():
        if c.isCOMP:
            continue
        try:
            if f - c.cookAbsFrame > 1:
                continue
            cpu, gpu = c.cpuCookTime, (c.gpuCookTime if c.isTOP else 0.0)
        except Exception:
            continue
        total += cpu + gpu
        filas.append((cpu + gpu, c.path, round(cpu, 3), round(gpu, 3)))
    filas.sort(reverse=True)
    grupos = {}
    for t, p, _c, _g in filas:
        k = '/'.join(p.split('/')[:3])
        grupos[k] = grupos.get(k, 0.0) + t
    return {'fps': round(1.0 / max(absTime.stepSeconds, 0.001), 1), 'meta': project.cookRate,
            'ms_nodos': round(total, 2), 'cocinando': len(filas),
            'por_contenedor': sorted(((k, round(v, 2)) for k, v in grupos.items()), key=lambda x: -x[1])[:12],
            'mas_caros': [{'op': p, 'ms': round(t, 3), 'cpu': c, 'gpu': g} for t, p, c, g in filas[:n]]}


def cmd_buscar(a):
    """Busca nodos por nombre, tipo, comentario, texto de un DAT o expresion de un parametro."""
    o = _op(a.get('ruta') or '/project2')
    q = (a.get('texto') or '').lower()
    if not q:
        raise ValueError('falta texto')
    donde = a.get('en') or 'todo'
    res = []
    for c in o.findChildren():
        hits = []
        if donde in ('todo', 'nombre') and (q in c.name.lower() or q in c.OPType.lower()):
            hits.append('nombre/tipo')
        if donde in ('todo', 'nombre') and c.comment and q in c.comment.lower():
            hits.append('comentario')
        if donde in ('todo', 'dat') and c.isDAT:
            try:
                if q in c.text.lower():
                    hits.append('texto del DAT')
            except Exception:
                pass
        if donde in ('todo', 'parametro'):
            try:
                for p in c.pars():
                    if p.mode == ParMode.EXPRESSION and q in p.expr.lower():
                        hits.append('expr %s' % p.name)
                    elif p.mode == ParMode.BIND and q in p.bindExpr.lower():
                        hits.append('bind %s' % p.name)
            except Exception:
                pass
        if hits:
            res.append({'op': c.path, 'tipo': c.OPType, 'donde': hits[:6]})
            if len(res) >= MAX_ITEMS:
                break
    return {'buscado': q, 'encontrados': len(res), 'items': res}


# ---------------- v3 (2026-12-01): Textport y la red como imagen ----------------

def cmd_textport(a):
    """Lo ultimo que salio en el Textport (prints y errores de Python) + el log de errores / avisos de los nodos."""
    n = int(a.get('lineas') or 80)
    filtro = (a.get('filtro') or '').lower()
    solo_err = bool(a.get('solo_errores'))
    buf = list(getattr(sys, '_td_mcp_textport', []))
    if solo_err:
        buf = [x for x in buf if x[1] == 'error' or 'error' in x[2].lower() or 'traceback' in x[2].lower()]
    if filtro:
        buf = [x for x in buf if filtro in x[2].lower()]
    lineas = ['%s %s %s' % (t, '!!' if tipo == 'error' else '  ', l) for t, tipo, l in buf[-n:]]
    # Error DAT: el mismo aviso sale cada cuadro -> uno por (nodo, mensaje), con cuantas veces y el ultimo cuadro
    grupos = {}
    el = parent().op('errores_log')
    if el is not None and el.numRows > 1:
        cab = [c.val for c in el.row(0)]
        for r in range(1, el.numRows):
            d = dict(zip(cab, [c.val for c in el.row(r)]))
            if solo_err and d.get('severity', '').lower() == 'warning':
                continue
            k = (d.get('source', ''), d.get('message', '').strip())
            if filtro and filtro not in (' '.join(k)).lower():
                continue
            g = grupos.setdefault(k, {'veces': 0, 'tipo': d.get('severity', ''), 'cuadro': ''})
            g['veces'] += 1
            g['cuadro'] = d.get('absframe', '')
    nodos = ['%s · %s · %s  (x%d, ultimo cuadro %s)' % (g['tipo'], s, m[:200], g['veces'], g['cuadro'])
             for (s, m), g in sorted(grupos.items(), key=lambda kv: kv[1]['cuadro'])]
    espejo = getattr(sys.stdout, '_td_mcp', False)
    return {'espejo_activo': espejo, 'textport': '\n'.join(lineas) or '(nada)',
            'cuadro_actual': absTime.frame, 'errores_de_nodos': nodos[-n:]}


_FAM = {'TOP': (150, 95, 170), 'CHOP': (95, 160, 95), 'SOP': (90, 130, 190), 'DAT': (190, 120, 150),
        'COMP': (130, 130, 130), 'MAT': (190, 170, 80), 'POP': (80, 170, 170)}


def cmd_ver_red(a):
    """Dibuja la red de un COMP como la ve el editor (cajitas, cables, recuadros) y dice que esta encimado o sin recuadro."""
    import cv2
    import numpy as np
    o = _op(a.get('ruta') or '/project2')
    if not o.isCOMP:
        raise ValueError('%s no es un COMP' % o.path)
    hijos = [c for c in o.children if c.name not in ('_cap_ui', CAP_PANEL)]
    recuadros = [c for c in hijos if c.OPType == 'annotateCOMP']
    nodos = [c for c in hijos if c.OPType != 'annotateCOMP']
    if not hijos:
        raise ValueError('%s no tiene nodos' % o.path)
    caja = {c: (c.nodeX, c.nodeY, max(c.nodeWidth, 40), max(c.nodeHeight, 30)) for c in hijos}
    x0 = min(v[0] for v in caja.values()) - 40
    x1 = max(v[0] + v[2] for v in caja.values()) + 40
    y0 = min(v[1] for v in caja.values()) - 40
    y1 = max(v[1] + v[3] for v in caja.values()) + 40
    lado = int(a.get('ancho') or 1800)
    esc = min(lado / float(x1 - x0), lado / float(y1 - y0))
    W, H = int((x1 - x0) * esc) + 1, int((y1 - y0) * esc) + 1

    def px(x, y):          # TD: y crece hacia arriba; la imagen hacia abajo
        return int((x - x0) * esc), int((y1 - y) * esc)

    img = np.full((H, W, 3), 32, np.uint8)
    letra = max(0.28, min(0.6, esc * 1.6))
    import unicodedata

    def ascii_(t):        # la letra de OpenCV no trae acentos ni simbolos ("·" salia "??")
        t = t.replace('·', '-').replace('→', '->').replace('—', '-').replace('ñ', 'n').replace('Ñ', 'N')
        return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    for r in recuadros:
        x, y, w, h = caja[r]
        p, q = px(x, y + h), px(x + w, y)
        col = tuple(int(v * 255 * 0.6) for v in reversed(r.color))
        cv2.rectangle(img, p, q, col, -1)
        cv2.rectangle(img, p, q, (150, 150, 150), 1)
        t = ''
        for n in ('Titletext', 'titletext', 'text'):
            pp = getattr(r.par, n, None)
            if pp is not None and str(pp.eval()):
                t = str(pp.eval())
                break
        cv2.putText(img, ascii_(t)[:60], (p[0] + 4, p[1] + int(16 * letra / 0.4)), cv2.FONT_HERSHEY_SIMPLEX, letra * 1.2, (235, 235, 235), 1, cv2.LINE_AA)
    for c in nodos:                       # cables primero: quedan debajo de las cajitas
        try:
            ins = [i for i in c.inputs if i is not None and i.parent() == o]
        except Exception:
            ins = []
        x, y, w, h = caja[c]
        for i in ins:
            ix, iy, iw, ih = caja.get(i, (0, 0, 0, 0))
            cv2.line(img, px(ix + iw, iy + ih / 2), px(x, y + h / 2), (170, 170, 170), 1, cv2.LINE_AA)
    for c in nodos:
        x, y, w, h = caja[c]
        p, q = px(x, y + h), px(x + w, y)
        col = _FAM.get(c.family, (120, 120, 120))
        cv2.rectangle(img, p, q, tuple(reversed(col)), -1)
        borde = (60, 60, 230) if (c.errors(recurse=False) if not c.isCOMP else '') else (20, 20, 20)
        cv2.rectangle(img, p, q, borde, 2 if borde[2] > 200 else 1)
        try:
            if c.bypass:
                cv2.line(img, p, q, (40, 200, 230), 1)
        except Exception:
            pass
        if q[0] - p[0] > 25:
            cv2.putText(img, ascii_(c.name)[:24], (p[0] + 2, q[1] - 3), cv2.FONT_HERSHEY_SIMPLEX, letra, (245, 245, 245), 1, cv2.LINE_AA)

    # lo que la regla de acomodo no quiere: nodos encimados y nodos fuera de todo recuadro
    def toca(A, B):
        return A[0] < B[0] + B[2] and B[0] < A[0] + A[2] and A[1] < B[1] + B[3] and B[1] < A[1] + A[3]
    encimados = []
    for i, A in enumerate(nodos):
        for B in nodos[i + 1:]:
            if toca(caja[A], caja[B]):
                encimados.append('%s / %s' % (A.name, B.name))
    dentro = lambda c, r: (caja[r][0] <= caja[c][0] and caja[c][0] + caja[c][2] <= caja[r][0] + caja[r][2]
                           and caja[r][1] <= caja[c][1] and caja[c][1] + caja[c][3] <= caja[r][1] + caja[r][3])
    sin_recuadro = [c.name for c in nodos if recuadros and not any(dentro(c, r) for r in recuadros)]
    for c in nodos:
        if c.name in sin_recuadro:
            x, y, w, h = caja[c]
            cv2.rectangle(img, px(x - 6, y + h + 6), px(x + w + 6, y - 6), (0, 170, 255), 1)
    carpeta = os.path.join(tempfile.gettempdir(), 'td_mcp')
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, 'red_%s_%d.jpg' % (o.path.strip('/').replace('/', '__') or 'raiz', int(time.time())))
    cv2.imwrite(ruta, img, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return {'op': o.path, 'ruta': ruta, 'ancho': W, 'alto': H, 'nodos': len(nodos), 'recuadros': len(recuadros),
            'encimados': encimados[:60], 'total_encimados': len(encimados), 'sin_recuadro': sin_recuadro[:80],
            'leyenda': 'morado TOP · verde CHOP · azul SOP · rosa DAT · gris COMP · borde rojo = error · '
                       'linea amarilla = bypass · marco naranja = fuera de todo recuadro'}


CMDS = {k[4:]: v for k, v in globals().items() if k.startswith('cmd_')}


# ---------------- Web Server DAT ----------------

def _reply(response, code, obj):
    response['statusCode'] = code
    response['statusReason'] = 'OK' if code == 200 else 'Error'
    response['Content-Type'] = 'application/json; charset=utf-8'
    response['data'] = json.dumps(obj, ensure_ascii=False)
    return response


def onHTTPRequest(webServerDAT, request, response):
    cliente = str(request.get('clientAddress', ''))
    if not (cliente.startswith('127.0.0.1') or cliente.startswith('::1') or cliente.startswith('[::1]') or cliente.startswith('localhost')):
        return _reply(response, 403, {'ok': False, 'error': 'solo localhost'})
    if request.get('Origin') or request.get('origin'):
        return _reply(response, 403, {'ok': False, 'error': 'no se aceptan navegadores'})
    tok = ''
    for k, v in request.items():
        if str(k).lower().replace('_', '-') == 'x-td-mcp-token':
            tok = str(v).strip()
    if not _token() or tok != _token():
        return _reply(response, 401, {'ok': False, 'error': 'token invalido (llego=%s, guardado=%s, claves=%s)' % (
            bool(tok), bool(_token()), sorted(str(k) for k in request.keys()))})
    if request.get('method') != 'POST':
        return _reply(response, 405, {'ok': False, 'error': 'usa POST'})
    try:
        data = request.get('data') or b'{}'
        if isinstance(data, (bytes, bytearray)):
            data = data.decode('utf-8')
        body = json.loads(data)
        fn = CMDS.get(body.get('cmd'))
        if fn is None:
            return _reply(response, 400, {'ok': False, 'error': 'comando desconocido: %s' % body.get('cmd')})
        return _reply(response, 200, {'ok': True, 'resultado': fn(body.get('args') or {})})
    except Exception as e:
        return _reply(response, 200, {'ok': False, 'error': '%s: %s' % (type(e).__name__, e),
                                      'traceback': traceback.format_exc()})


def onWebSocketOpen(webServerDAT, client, uri):
    return

def onWebSocketClose(webServerDAT, client):
    return

def onWebSocketReceiveText(webServerDAT, client, data):
    return

def onWebSocketReceiveBinary(webServerDAT, client, data):
    return

def onWebSocketReceivePing(webServerDAT, client, data):
    return

def onWebSocketReceivePong(webServerDAT, client, data):
    return

def onServerStart(webServerDAT):
    return

def onServerStop(webServerDAT):
    return
