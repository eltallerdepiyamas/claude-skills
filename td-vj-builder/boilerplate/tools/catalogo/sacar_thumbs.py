# sacar_thumbs.py — THUMBS que faltan en el catalogo (2026-12-01): renderiza el shader de cada entrada SIN thumb
# en un GLSL TOP de prueba, con el video de stock de la camara en todas sus entradas, y guarda la foto en
# tools/catalogo/thumbs_extra/<id>.jpg (de la PLANTILLA, aunque se corra en un lab). indexar.py la toma de ahi.
# Correr DENTRO de TD, en un LAB (no en la plantilla): Textport o MCP
#   exec(open(project.folder + '/tools/catalogo/sacar_thumbs.py', encoding='utf-8').read())
# Un shader por paso (run con delayFrames: trabajo largo = un paso por cuadro). Avance en el Textport.
# Uniforms: los sliders del catalogo con su default; los demas segun el nombre (tiempo, resolucion, color) o 0.5.
# Sale aproximado (sin audio, sin la red completa del builder): sirve para reconocerlo, no es el render del show.
# Se salta lo que sale negro / plano o no compila. Para rehacer uno, borrar su jpg de thumbs_extra.
import json, os, re

CAT = None
for _c in (project.folder + '/tools/catalogo/catalogo.json',):
    if os.path.isfile(_c):
        CAT = json.load(open(_c, encoding='utf-8'))
PLANTILLA = CAT['raiz'] + '/BOILERPLATE_TD' if CAT else ''
DESTINO = PLANTILLA + '/tools/catalogo/thumbs_extra'
VIDEO = '/project2/base17/escena_modular/cam1_stock'
CUADROS = 45                     # cuadros que corre cada shader antes de la foto (feedbacks y tiempo)
RE_UNI = re.compile(r'^\s*uniform\s+(float|int|vec2|vec3|vec4)\s+(\w+)\s*(?:\[[^\]]*\])?\s*;', re.M)
RE_ENT = re.compile(r'sTD2DInputs\[(\d+)\]')


def _valor(tipo, nombre, sliders):
    n = nombre.lower()
    if nombre in sliders:
        return [sliders[nombre]]
    if 'time' in n or 'tiempo' in n:
        return ['absTime.seconds']
    if 'res' in n and tipo == 'vec2':
        return [1920, 1080]
    if 'frame' in n:
        return ['absTime.frame']
    if tipo == 'vec3' or tipo == 'vec4':
        if 'col' in n or 'pal' in n or 'tint' in n or 'tono' in n:
            return [0.95, 0.35, 0.6, 1.0][:3 if tipo == 'vec3' else 4]
        return [0.5, 0.5, 0.5, 1.0][:3 if tipo == 'vec3' else 4]
    if tipo == 'vec2':
        return [0.5, 0.5]
    if any(k in n for k in ('energy', 'kick', 'low', 'mid', 'high', 'audio', 'bass')):
        return [0.4]
    if any(k in n for k in ('mix', 'amount', 'intens', 'mezcla', 'opac', 'strength', 'fuerza')):
        return [1.0]
    return [0.5]


def pendientes():
    out = []
    for i in CAT['items']:
        if (i.get('thumb') and not i.get('thumb_extra')) or os.path.isfile('%s/%s.jpg' % (DESTINO, i['id'])):
            continue
        v = i['versiones'][0]
        if not v['shaders']:
            continue
        a = v['apariciones'][0]
        show = CAT['raiz'] + '/' + a['carpeta']
        ruta = show + '/' + v['shaders'][-1]           # el ultimo suele ser el pase final
        if os.path.isfile(ruta):
            sl = {s['uniform']: s['default'] for s in v['sliders'] + v['extras']
                  if s.get('uniform') and isinstance(s.get('default'), (int, float))}
            out.append((i['id'], ruta, sl))
    return out


def _caja():
    c = op('/project2/_thumbs_cat') or op('/project2').create(baseCOMP, '_thumbs_cat')
    c.nodeX, c.nodeY = -800, 2800
    return c


def _log(t):
    print(t)
    try:
        with open(project.folder + '/tools/catalogo/sacar_thumbs_log.txt', 'a', encoding='utf-8') as f:
            f.write(t + chr(10))
    except Exception:
        pass


def paso(k=0):
    try:
        _paso(k)
    except Exception:
        import traceback
        _log('[--] paso %d: %s' % (k, traceback.format_exc()))
        run("args[0](args[1])", paso, k + 1, delayFrames=1)


def _paso(k):
    lista = op('/project2').fetch('_thumbs_lista', None, search=False)
    if lista is None or k >= len(lista):
        c = op('/project2/_thumbs_cat')
        if c is not None:
            c.destroy()
        hechos = op('/project2').fetch('_thumbs_hechos', [], search=False)
        _log('[ok] sacar_thumbs: %d hechos -> %s  (ahora: python tools/catalogo/indexar.py --rapido y pagina.py)' % (len(hechos), DESTINO))
        for n in ('_thumbs_lista', '_thumbs_hechos', '_thumbs_fallas'):
            op('/project2').unstore(n)
        return
    iid, ruta, sl = lista[k]
    c = _caja()
    d = c.op('frag') or c.create(textDAT, 'frag')
    txt0 = open(ruta, encoding='utf-8', errors='replace').read()
    n0 = max([int(x) for x in RE_ENT.findall(txt0)] + [-1]) + 1
    tipo = glslmultiTOP if n0 > 3 else glslTOP          # el GLSL TOP solo tiene 3 entradas (escenas: hasta 5 camaras)
    g = c.op('g')
    if g is not None and g.OPType != tipo.OPType:
        g.destroy()
        g = None
    g = g or c.create(tipo, 'g')
    sel = c.op('video') or c.create(selectTOP, 'video')
    sel.par.top = VIDEO
    txt = open(ruta, encoding='utf-8', errors='replace').read()
    d.text = txt
    g.par.pixeldat = d
    g.par.outputresolution = 'custom'
    g.par.resolutionw, g.par.resolutionh = 960, 540
    g.par.format = 'rgba8fixed'
    for ic in reversed(list(g.inputConnectors)):     # de atras para adelante (la lista se encoge)
        ic.disconnect()
    n_in = max([int(x) for x in RE_ENT.findall(txt)] + [-1]) + 1
    for j in range(min(n_in, 8 if g.OPType == 'glslmultiTOP' else 3)):                # escenas: hasta 5 camaras, todas con el video
        g.inputConnectors[j].connect(sel)
    unis = [(t, n) for t, n in RE_UNI.findall(txt)]
    for b in range(40):
        pn = getattr(g.par, 'vec%dname' % b, None)
        if pn is None:
            break
        pn.val = ''
    try:
        g.seq.vec.numBlocks = max(len(unis), 1)
    except Exception:
        pass
    for b, (t, n) in enumerate(unis):
        if getattr(g.par, 'vec%dname' % b, None) is None:
            break
        getattr(g.par, 'vec%dname' % b).val = n
        vals = [n_in] if 'count' in n.lower() or 'cuantas' in n.lower() else _valor(t, n, sl)
        for eje, val in zip('xyzw', vals):
            p = getattr(g.par, 'vec%dvalue%s' % (b, eje))
            if isinstance(val, str):
                p.expr = val
            else:
                p.mode = ParMode.CONSTANT
                p.val = val
    run("args[0](args[1])", _foto, k, delayFrames=CUADROS)


def _foto(k):
    try:
        _foto2(k)
    except Exception:
        import traceback
        _log('[--] foto %d: %s' % (k, traceback.format_exc()))
    run("args[0](args[1])", paso, k + 1, delayFrames=1)


def _foto2(k):
    lista = op('/project2').fetch('_thumbs_lista', [], search=False)
    iid = lista[k][0] if k < len(lista) else '?'
    g = op('/project2/_thumbs_cat/g')
    ok = False
    if g is not None:
        err = g.errors() or ''
        a = g.numpyArray()
        if not err and a is not None:
            rgb = a[..., :3]
            if float(rgb.std()) > 0.02 and float(rgb.mean()) > 0.02:
                os.makedirs(DESTINO, exist_ok=True)
                g.save('%s/%s.jpg' % (DESTINO, iid))
                ok = True
        _log('[%s] %d/%d %s%s' % ('ok' if ok else '--', k + 1, len(lista), iid, '' if ok else (' · ' + (err[:80] if err else 'negro o plano'))))
    clave = '_thumbs_hechos' if ok else '_thumbs_fallas'
    op('/project2').store(clave, op('/project2').fetch(clave, [], search=False) + [iid])


if CAT is None:
    print('[--] sacar_thumbs: falta tools/catalogo/catalogo.json (python tools/catalogo/indexar.py)')
elif op(VIDEO) is None:
    print('[--] sacar_thumbs: falta el video de stock (%s)' % VIDEO)
else:
    op(VIDEO).par.play = True
    L = pendientes()
    open(project.folder + '/tools/catalogo/sacar_thumbs_log.txt', 'w').close()
    op('/project2').store('_thumbs_lista', L)
    op('/project2').store('_thumbs_hechos', [])
    op('/project2').store('_thumbs_fallas', [])
    print('[..] sacar_thumbs: %d shaders sin thumb, ~%.0f s' % (len(L), len(L) * (CUADROS + 2) / 30.0))
    run("args[0](0)", paso, delayFrames=2)
