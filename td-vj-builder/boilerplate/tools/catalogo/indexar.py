# indexar.py — CATALOGO DE VISUALES: recorre las carpetas de shows y arma catalogo.json.
# Corre FUERA de TD:   python tools/catalogo/indexar.py            (todas las carpetas de shows)
#                      python tools/catalogo/indexar.py --rapido   (no regenera thumbs que ya existen)
# Las carpetas de los shows SOLO se leen. Escribe aqui: catalogo.json y thumbs/<id>.jpg (480x270 -> 320x180).
#
# Que entra: cada builder de visual / FX / escena (builders/visuales, builders/efectos, builders/layouts) y
# los builders de shows viejos (setup_baseNN_*.py sueltos, cctv_filters de Depresion Sonora).
# Sin duplicados: mismo builder + mismos shaders (con el numero de base quitado) = una VERSION con la lista
# de shows donde salio. Mismo nombre y tipo con contenido distinto = una entrada con varias versiones
# (la mas nueva primero).
import ast, hashlib, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
PLANTILLA = os.path.normpath(os.path.join(AQUI, '..', '..'))
FREELANCE = os.path.dirname(PLANTILLA)
RAICES = ['2025', '2026', '2027', 'BOILERPLATE_TD']
SALTAR = {'backup', 'renders', 'exports', 'videos_artista', 'node_modules', '__pycache__', '.git', 'assets',
          'research', 'control', 'modulos', '_lib', '_templates', 'shaders', 'tools', 'es_boilerplate',
          'archivo visuales', '01. archivo visuales', 'cotizacion', 'td_mcp'}
PROF_MAX = 7
SALIDA = os.path.join(AQUI, 'catalogo.json')
THUMBS = os.path.join(AQUI, 'thumbs')
RE_SHADER = re.compile(r"""['"]([\w./ -]*?\.(?:glsl|frag|vert|comp))['"]""")
RE_ASSET = re.compile(r"""['"]((?:assets|VIDEOS_ARTISTA)/[^'"]+\.(?:tox|png|jpg|mov|mp4|exr|svg|ttf|otf))['"]""", re.I)
RE_BASE = re.compile(r'base0*(\d+)')

# ---------------------------------------------------------------- etiquetas sugeridas
ETIQUETAS = [   # (etiqueta, regex, donde): 'b' = builder + nombre · 's' = tambien el shader
    ('feedback', r'feedback\s*=\s*True|feedbackTOP|\bfeedback\b|estela|trail|eco_cinta|howler', 'b'),
    ('logo', r'\bsellos?\b|\blogos?\b|u_tamano|Logotamano', 'b'),
    ('camara', r'SLOT_|cctv|\bcamaras?\b|\bcams?\b|source\s*=\s*[\'"][^\'"]*(?:base17|switch1|cam)', 'b'),
    ('LZX', r'\blzx\b|lzx_sinte|sinte\.py|sandin|videomancer|rutt|\betra\b|wavefold|colorizer|mainbow|video synth', 'b'),
    ('particulas', r'particul|particle|physarum|instanc|enjambre|boids|glslPOP|\bpops?\b', 's'),
    ('video', r'moviefilein|\bhap\b|\.mov\b|\.mp4\b|\bvideos?_', 'b'),
    ('3D', r'renderTOP|geometryCOMP|cameraCOMP|raymarch|ray march|\bsdf\b', 's'),
    ('glitch', r'glitch|datamosh|pixel.?sort|corrupt|rewind', 'b'),
    ('trama', r'halftone|trama|dot.?matrix|serigraf|dither', 'b'),
    ('CRT', r'\bcrt\b|scanline|\bvhs\b|camcorder|crt_', 'b'),
    ('reaccion-difusion', r'reaccion|reaction.?diffusion|gray.?scott|turing', 'b'),
    ('audio-forma', r'osciloscop|waveform|vu.?meter|eq_radial|espectro|spectrum|lissajous|cimatica|subwoofer|bocina', 'b'),
    ('kick', r'kick_step', 'b'),
    ('red de nodos', r'red_nodos', 'b'),
    ('texto', r'textTOP|tipograf|letras|\btitulos?\b', 'b'),
    ('tox', r'loadTox|pal_norte\.montar', 'b'),
    # IA (2026-12-01): corre un modelo (pose, manos, cara, recorte, profundidad, pintura) = gasta GPU aparte
    ('IA', r'usa_ia_|fx_pose|ia_escena|/project2/ia_(?:pose|recorte|profundidad|pintura)', 'b'),
]

# ---------------------------------------------------------------- familia de los FX (2026-12-01)
# Por COMO SE VE (la IA va aparte, como etiqueta). Se adivina por el nombre y las etiquetas; para corregir una,
# en el builder: "# familia: SENAL" (SENAL · FEEDBACK · TEXTURA · COLOR · FORMA · CUERPO).
FAMILIAS = ['CUERPO', 'SENAL', 'FEEDBACK', 'TEXTURA', 'COLOR', 'FORMA']
FAMILIA_NOMBRE = [   # en orden: la primera que pegue
    ('CUERPO', r'silueta|contorno|aura|rostro|mascara|vigilancia|surveillance|manos|rayo|camara_sigue|\bcara\b|cuerpo'),
    ('SENAL', r'senal|jpeg|corte|aberracion|chroma|compresion|camcorder|datamosh|rewind|interferencia|anomaly|'
              r'semimuerto|glitch|circuit|vveb|crt|vhs'),
    ('FEEDBACK', r'\beco\b|retorno|trail|time|howler|sueno|entropia|slitscan|fantasma|ghost|echo|memoria|exposicion'),
    ('TEXTURA', r'super_?8|emulsion|fotocopia|tinta|acuarela|serigrafia|cartel|pintura|doodle|trama|caricatura|'
                r'halftone|flash|noche|cemento'),
    ('COLOR', r'termico|thermal|rojo|duotono|nucleo|halate|liquid|neon|chicha|color'),
    ('FORMA', r'caleidoscopio|onda|mareo|refract|doble|geometria|tormenta|barrido|espejo'),
]
FAMILIA_NOMBRE = [(f, re.compile(p, re.I)) for f, p in FAMILIA_NOMBRE]
FAMILIA_ETIQ = [('glitch', 'SENAL'), ('CRT', 'SENAL'), ('feedback', 'FEEDBACK'), ('trama', 'TEXTURA'), ('LZX', 'SENAL')]
RE_FAMILIA = re.compile(r'#\s*familia:\s*(\w+)', re.I)


def familia(texto, nombre, etiq):
    m = RE_FAMILIA.search(texto)
    if m and m.group(1).upper() in FAMILIAS:
        return m.group(1).upper()
    for f, rx in FAMILIA_NOMBRE:
        if rx.search(nombre):
            return f
    for e, f in FAMILIA_ETIQ:
        if e in etiq:
            return f
    return 'OTRO'
ETIQ_RE = [(t, re.compile(p, re.I), d) for t, p, d in ETIQUETAS]


def leer(p):
    try:
        with open(p, 'rb') as f:
            b = f.read()
    except OSError:
        return None
    for enc in ('utf-8-sig', 'utf-16', 'latin-1'):
        try:
            t = b.decode(enc)
            if enc == 'utf-16' and not b.startswith((b'\xff\xfe', b'\xfe\xff')):
                continue
            return t
        except UnicodeDecodeError:
            pass
    return None


def nombre_show(raiz_show):
    """'2026/09. CASA BACARDI/03. CORONA CAPITAL/01. EDITABLES' -> 'Casa Bacardi · Corona Capital'."""
    rel = os.path.relpath(raiz_show, FREELANCE).replace('\\', '/')
    if rel == 'BOILERPLATE_TD':
        return 'PLANTILLA', None
    partes = rel.split('/')
    anio = partes[0] if partes[0].isdigit() else None
    nombres = []
    for p in partes[1:] if anio else partes:
        q = re.sub(r'^\d+\.\s*', '', p).strip().strip('_').strip()
        if re.fullmatch(r'(?i)editables|boilerplate_td|cctv_filters', q) or not q:
            continue
        q = q.replace('_', ' ')
        if q.lower() == 'ui lab':
            q = 'UI LAB'
        if nombres and q.lower() in nombres[-1].lower():
            continue
        if nombres and q.lower().startswith(nombres[-1].lower() + ' '):
            q = q[len(nombres[-1]) + 1:]
        nombres.append(q)
    out = ' · '.join(n.title() if re.sub(r'\bx\b', 'X', n).isupper() or n.islower() else n for n in nombres)
    out = out.replace(' X ', ' x ')
    return out or rel, anio


def buscar_shows():
    """Carpetas con builders/ (o cctv_filters/builders) dentro de 2025, 2026, 2027 y la plantilla."""
    shows = []
    for r in RAICES:
        base = os.path.join(FREELANCE, r)
        if not os.path.isdir(base):
            continue
        for d, subs, _ in os.walk(base):
            prof = os.path.relpath(d, base).count(os.sep)
            if 'builders' in subs:
                shows.append(d)
            subs[:] = [s for s in subs if s.lower() not in SALTAR and not s.startswith(('_respaldo', '.'))
                       and s != 'builders' and prof < PROF_MAX]
    return sorted(set(shows))


def builders_de(show):
    """[(ruta, tipo, formato)] de un show."""
    b = os.path.join(show, 'builders')
    out = []
    for sub, tipo in (('visuales', 'visual'), ('efectos', 'fx'), ('efectos_disponibles', 'fx'), ('layouts', 'escena')):
        d = os.path.join(b, sub)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith('.py') and f.startswith('setup_') and not f.startswith('_'):
                    out.append((os.path.join(d, f), tipo, 'plantilla'))
    for f in sorted(os.listdir(b)):          # formato viejo: setup_baseNN_*.py sueltos / cctv_filters
        p = os.path.join(b, f)
        if not f.endswith('.py') or f.startswith('_') or not os.path.isfile(p):
            continue
        if re.match(r'setup_base\d+_', f) or re.match(r'(base)?\d+_', f):
            out.append((p, None, 'antiguo'))
    return out


# ---------------------------------------------------------------- lectura del builder
def _lit(n):
    try:
        return ast.literal_eval(n)
    except Exception:
        return None


def _slot(t):
    """Normaliza un slot a {par, uniform, min, max, default, etiqueta}."""
    if isinstance(t, dict):
        return dict(par=t.get('name'), uniform=t.get('uniform'), min=t.get('min'), max=t.get('max'),
                    default=t.get('default'), etiqueta=t.get('label'))
    if not isinstance(t, (tuple, list)) or len(t) < 2:
        return None
    if isinstance(t[0], int) and len(t) >= 7:        # viejo: (1, 'intensity', 'uX', 'Par', 'f', def, (mn, mx))
        rng = t[6] if isinstance(t[6], (tuple, list)) else (None, None)
        return dict(par=t[3], uniform=t[2], rol=t[1], min=rng[0], max=rng[1], default=t[5])
    s = dict(par=t[0], uniform=t[1])
    if len(t) >= 5:
        s.update(min=t[2], max=t[3], default=t[4])
    if len(t) >= 6 and isinstance(t[5], str):
        s['etiqueta'] = t[5]
    if t[2] == 'paleta':
        s = dict(par=t[0], uniform=t[1], tipo='paleta', etiqueta=t[5] if len(t) > 5 else None)
    return {k: v for k, v in s.items() if v is not None}


def _color(t):
    if isinstance(t, (tuple, list)) and len(t) >= 2:
        return dict(par=t[0], uniform=t[1], rgb=list(t[2]) if len(t) > 2 and isinstance(t[2], (tuple, list)) else None)
    return None


def leer_builder(texto):
    """Lo que se puede sacar sin correr TD: llamada build_*, sliders, extras, colores, fuente, feedback."""
    info = dict(llamada=None, sliders=[], extras=[], colores=[], fuente=None, feedback=None)
    try:
        arbol = ast.parse(texto)
    except SyntaxError:
        return info
    dicts, asign = {}, {}
    for n in ast.walk(arbol):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            nombre = n.targets[0].id
            asign[nombre] = n.value
            if isinstance(n.value, ast.Call) and getattr(n.value.func, 'id', None) == 'dict':
                dicts[nombre] = {k.arg: k.value for k in n.value.keywords if k.arg}
    kw = {}
    for n in ast.walk(arbol):
        if isinstance(n, ast.Call):
            f = n.func
            nom = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', None)
            if nom in ('build_visual', 'build_effect', 'build_layout', 'montar', 'construir') or (nom or '').startswith('build_'):
                info['llamada'] = nom
                for k in n.keywords:
                    if k.arg is None and isinstance(k.value, ast.Name) and k.value.id in dicts:
                        kw.update(dicts[k.value.id])
                    elif k.arg:
                        kw[k.arg] = k.value
                if nom == 'montar' and len(n.args) >= 2:
                    info['tox'] = _lit(n.args[1])
                break
    if not kw and 'CONFIG' in dicts:
        kw = dicts['CONFIG']
    def val(nombre, *alt):
        for k in (nombre,) + alt:
            if k in kw:
                v = kw[k]
                if isinstance(v, ast.Name) and v.id in asign:
                    v = asign[v.id]
                return _lit(v)
        return None
    slots = val('five_slots')
    if slots is None:                                   # formatos viejos
        for k in ('FIVE_SLOTS', 'PARAMS'):
            if k in asign:
                slots = _lit(asign[k])
                break
        if slots is None:                               # class Foo: PARAMS = (...)
            for n in ast.walk(arbol):
                if isinstance(n, ast.ClassDef):
                    for s in n.body:
                        if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') == 'PARAMS':
                            slots = _lit(s.value)
    if slots:
        todos = [x for x in (_slot(t) for t in slots) if x]
        info['sliders'], extra_old = todos[:5], todos[5:]
    else:
        extra_old = []
    info['extras'] = [x for x in (_slot(t) for t in (val('signature_extras', 'extras') or [])) if x] + extra_old
    info['colores'] = [x for x in (_color(t) for t in (val('color_uniforms', 'colors') or [])) if x]
    fuente = val('source', 'sources')
    info['fuente'] = fuente
    info['feedback'] = val('feedback')
    if info['feedback'] is None and 'HAS_FEEDBACK' in asign:
        info['feedback'] = _lit(asign['HAS_FEEDBACK'])
    info['shader'] = val('shader')
    if not info['shader']:
        f, d = (_lit(asign[k]) if k in asign else None for k in ('SHADER_FILE', 'SHADER_RELDIR'))
        if f:
            info['shader'] = (d + '/' + f) if d else f
    info['nombre_cfg'] = val('name')
    return info


LIB_PLANTILLA = {f[:-3] for f in os.listdir(os.path.join(PLANTILLA, '_lib')) if f.endswith('.py')}


def dependencias(show, texto):
    """libs = 'modulo.nombre' que el builder usa de un modulo que tambien tiene la plantilla (el import revisa
    que el show los tenga) · libs_show = '_lib/x.py' propios del show (el import los copia si faltan)."""
    mods = set()
    for linea in re.findall(r'^\s*import\s+([\w ,]+)', texto, re.M):
        mods.update(m.strip().split(' as ')[0] for m in linea.split(','))
    mods.update(re.findall(r'^\s*from\s+(\w+)\s+import', texto, re.M))
    libs, propios = set(), []
    for m in sorted(mods):
        if not os.path.isfile(os.path.join(show, '_lib', m + '.py')):
            continue
        if m in LIB_PLANTILLA:
            libs.update(re.findall(r'\b(%s\.[A-Za-z_]\w*)' % m, texto))
        else:
            propios.append('_lib/%s.py' % m)
    return sorted(libs), propios


def descripcion(texto):
    """Primer comentario / docstring util, sin el nombre del archivo."""
    for linea in texto.splitlines()[:14]:
        l = linea.strip().lstrip('#').strip().strip('"').strip()
        l = re.sub(r'^[─=\-\s]+$', '', l)
        if not l or l.lower().startswith(('import', 'uso:', 'builder', 'ejecucion')):
            continue
        l = re.sub(r'^setup_\w+\.py\s*[:—–-]+\s*', '', l)
        if len(l) > 8:
            return l[:220]
    return ''


def normalizar(texto):
    t = RE_BASE.sub('baseN', texto)
    t = re.sub(r'#.*', '', t)
    return re.sub(r'\s+', ' ', t).strip()


def h(t):
    return hashlib.sha1(t.encode('utf-8', 'ignore')).hexdigest()[:12]


def resolver_shaders(show, texto, info, ruta_builder):
    """Rutas (relativas al show) de los shaders que usa el builder y que existen."""
    cands = set(RE_SHADER.findall(texto))
    if info.get('shader'):
        cands.add(info['shader'])
    out = []
    raiz_bld = os.path.dirname(os.path.dirname(ruta_builder))   # show (o cctv_filters)
    for c in sorted(cands):
        c = c.replace('\\', '/').lstrip('./')
        hallado = None
        for r in (show, raiz_bld):
            p = os.path.join(r, c)
            if os.path.isfile(p):
                hallado = p
                break
        if hallado is None:                                   # solo el nombre: buscar en shaders/ y *_glsl/
            nom = os.path.basename(c)
            for r in (show, raiz_bld):
                for sub in ('shaders', 'effects_glsl', 'visuals_glsl'):
                    d = os.path.join(r, sub)
                    if not os.path.isdir(d):
                        continue
                    for dd, _, fs in os.walk(d):
                        if nom in fs:
                            hallado = os.path.join(dd, nom)
                            break
                    if hallado:
                        break
                if hallado:
                    break
        if hallado:
            out.append(os.path.relpath(hallado, show).replace('\\', '/'))
    return sorted(set(out))


def etiquetas(texto, shader_txt, nombre, info, tipo):
    tb = texto + ' ' + nombre.replace('_', ' ')
    out = [e for e, rx, d in ETIQ_RE if rx.search(tb) or (d == 's' and rx.search(shader_txt))]
    if info.get('feedback') and 'feedback' not in out:
        out.append('feedback')
    if tipo in ('fx', 'escena') and 'camara' not in out:
        out.append('camara')
    return out


def slug_de(f):
    s = os.path.splitext(f)[0]
    s = re.sub(r'^setup_', '', s)
    s = re.sub(r'^(layout_)?(rs_|mv_)?', lambda m: m.group(0) if m.group(1) else '', s)
    s = re.sub(r'^base\d+_|^\d+_', '', s)
    return s


def tipo_viejo(f, texto, show):
    m = re.match(r'(?:setup_)?base0*(\d+)_', f)
    n = int(m.group(1)) if m else None
    if 'cctv_filters' in show.replace('\\', '/') or re.search(r'(?i)filter|build_effect|camara|video_expr', texto):
        if not re.search(r'GENERATIVE_ONLY\s*=\s*True', texto):
            return 'fx', n
    if n == 17:
        return 'escena', n
    if n is not None and n >= 18 and 'GENERATIVE_ONLY' not in texto:
        return 'fx', n
    return 'visual', n


def buscar_thumb(show, base_n, slug, tipo, ruta_builder):
    cands = []
    for d in ('control/thumbs', 'assets/thumbs'):
        if tipo == 'escena':
            cands += [os.path.join(show, d, os.path.splitext(os.path.basename(ruta_builder))[0].replace('setup_', '') + '.jpg')]
        if base_n is not None:
            cands += [os.path.join(show, d, 'base%d.jpg' % base_n)]
    for ext in ('.png', '.jpg'):               # previews exportados del show (Mercado Libre, Corona x Future)
        cands.append(os.path.join(show, 'exports', 'previews', slug + ext))
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def hacer_thumb(origen, destino, rapido):
    if rapido and os.path.isfile(destino):
        return True
    try:
        from PIL import Image
        im = Image.open(origen).convert('RGB')
        im.thumbnail((320, 180))
        im.save(destino, 'JPEG', quality=72, optimize=True)
        return True
    except Exception as e:
        print('  [thumb] no se pudo', origen, e)
        return False


RESUMEN_PRESET = [('Rampa', 'rampa'), ('Onda', 'onda'), ('Modo', 'mezcla'), ('Keymodo', 'key')]


def presets_sinte(shows):
    """SINTES: cada preset del modulo lzx_sinte (de fabrica: modulos/lzx_sinte/presets.json; de cada show:
    control/sinte_presets.json) es una entrada. Se cargan desde la pagina Sinte del show (no se importan)."""
    fuentes = [(os.path.join(PLANTILLA, 'modulos', 'lzx_sinte', 'presets.json'), PLANTILLA, 'de fabrica')]
    fuentes += [(os.path.join(sh, 'control', 'sinte_presets.json'), sh, 'del show') for sh in shows]
    porid = {}
    for ruta, show, origen in fuentes:
        if not os.path.isfile(ruta):
            continue
        try:
            data = json.load(open(ruta, encoding='utf-8'))
        except Exception as e:
            print('  [sinte] no se pudo leer', ruta, e)
            continue
        nombre_sh, anio = nombre_show(show) if show != PLANTILLA else ('PLANTILLA', None)
        fecha = time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(ruta)))
        for nom, vals in data.items():
            if not isinstance(vals, dict):
                continue
            iid = 'sinte_preset_' + re.sub(r'[^a-z0-9]+', '_', nom.lower()).strip('_')
            gens = sum(1 for k in range(1, 5) if float(vals.get('Nivel%d' % k, 0) or 0) > 0.01)
            partes = ['%d generador%s' % (gens, '' if gens == 1 else 'es')]
            for k in range(1, 5):
                if float(vals.get('Nivel%d' % k, 0) or 0) > 0.01:
                    partes.append('%s %s/%s' % ('ABCD'[k - 1], vals.get('Rampa%d' % k, '?'), vals.get('Onda%d' % k, '?')))
            if vals.get('Modo'):
                partes.append('mezcla ' + str(vals['Modo']))
            if float(vals.get('Fbcant', 0) or 0) > 0.01:
                partes.append('feedback %.2f' % float(vals['Fbcant']))
            desc = 'Preset del SINTE (%s): %s. Se carga en la pagina Sinte del show (modulo lzx_sinte).' % (
                origen, ' · '.join(partes))
            sl = [dict(par=k, default=v) for k, v in vals.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
            ap = dict(show=nombre_sh, anio=anio, carpeta=os.path.relpath(show, FREELANCE).replace(os.sep, '/'),
                      builder=os.path.relpath(ruta, show).replace(os.sep, '/'), base=None, fecha=fecha)
            if iid in porid:
                porid[iid]['versiones'][0]['apariciones'].append(ap)
                if nombre_sh not in porid[iid]['shows']:
                    porid[iid]['shows'].append(nombre_sh)
                continue
            extra = os.path.join(AQUI, 'thumbs_extra', iid + '.jpg')
            thumb = 'thumbs/' + iid + '.jpg' if os.path.isfile(extra) and hacer_thumb(
                extra, os.path.join(THUMBS, iid + '.jpg'), '--rapido' in sys.argv) else None
            v = dict(hash=iid, formato='preset', descripcion=desc, llamada=None, shaders=[], assets=[], lineas_shader=0,
                     sliders=[], extras=sl, colores=[], fuente=None, feedback=float(vals.get('Fbcant', 0) or 0) > 0.01,
                     etiquetas=['LZX', 'preset'], libs=[], apariciones=[ap], fecha=fecha, importable=False)
            porid[iid] = dict(id=iid, nombre=nom.upper(), tipo='sinte', shows=[nombre_sh], en_plantilla=show == PLANTILLA,
                              familia=None, ia=False, etiquetas=['LZX', 'preset'], thumb=thumb, thumb_extra=bool(thumb),
                              fecha=fecha, descripcion=desc, versiones=[v])
    return list(porid.values())


def main():
    rapido = '--rapido' in sys.argv
    t0 = time.time()
    os.makedirs(THUMBS, exist_ok=True)
    shows = buscar_shows()
    print('carpetas con builders:', len(shows))
    versiones = {}                 # hash de contenido -> version
    for show in shows:
        nombre, anio = nombre_show(show)
        lista = builders_de(show)
        print('  %-48s %3d builders' % (nombre[:48], len(lista)))
        for ruta, tipo, formato in lista:
            texto = leer(ruta)
            if not texto:
                continue
            m_paq = re.search(r"\[catalogo\] colocado desde visuales/(\w+)", texto.split('\n', 1)[0])
            if m_paq:                            # builder de un paquete del catalogo (visuales/LEEME.md)
                texto += '\n' + (leer(os.path.join(show, 'visuales', m_paq.group(1), 'setup.py')) or '')
            f = os.path.basename(ruta)
            info = leer_builder(texto)
            m = re.match(r'(?:setup_)?base0*(\d+)_', f)
            base_n = int(m.group(1)) if m else None
            if formato == 'antiguo':
                tipo, base_n = tipo_viejo(f, texto, show)
                if info['llamada'] is None and not info['sliders'] and not info.get('shader'):
                    continue                     # herramienta, no visual
            shaders = resolver_shaders(show, texto, info, ruta)
            sh_txt = {s: leer(os.path.join(show, s)) or '' for s in shaders}
            clave = h(normalizar(texto) + '|' + '|'.join(h(sh_txt[s]) for s in shaders))
            assets = sorted(set(RE_ASSET.findall(texto)))
            libs, libs_show = dependencias(show, texto)
            for extra_py in re.findall(r"project\.folder\s*\+\s*'/((?:control|builders/herramientas|visuales/\w+)/[^']+\.py)'", texto):
                if os.path.isfile(os.path.join(show, extra_py)):
                    assets.append(extra_py)
            assets = sorted(set(assets + libs_show))
            if info.get('tox'):
                assets.append('assets/tox_pal_norte/%s.tox' % info['tox'])
            mtime = os.path.getmtime(ruta)
            aparicion = dict(show=nombre, anio=anio, carpeta=os.path.relpath(show, FREELANCE).replace('\\', '/'),
                             builder=os.path.relpath(ruta, show).replace('\\', '/'), base=base_n,
                             fecha=time.strftime('%Y-%m-%d', time.localtime(mtime)))
            v = versiones.get(clave)
            if v is None:
                slug = info.get('nombre_cfg') if tipo == 'escena' and info.get('nombre_cfg') else slug_de(f)
                if tipo == 'escena':
                    slug = re.sub(r'^layout_(rs|mv|sp|sc)_|^layout_', '', slug)
                v = versiones[clave] = dict(
                    hash=clave, tipo=tipo, formato=formato, slug=slug, descripcion=descripcion(texto),
                    llamada=info['llamada'], shaders=shaders, assets=assets,
                    lineas_shader=sum(t.count('\n') for t in sh_txt.values()),
                    sliders=info['sliders'], extras=info['extras'], colores=info['colores'],
                    fuente=info['fuente'], feedback=info['feedback'],
                    etiquetas=etiquetas(texto, ' '.join(sh_txt.values()), slug, info, tipo),
                    libs=libs, _texto=texto[:4000],
                    apariciones=[], thumb_origen=None, fecha=aparicion['fecha'])
            v['apariciones'].append(aparicion)
            if aparicion['fecha'] > v['fecha']:
                v['fecha'] = aparicion['fecha']
            if v['thumb_origen'] is None:
                th = buscar_thumb(show, base_n, v['slug'], tipo, ruta)
                if th:
                    v['thumb_origen'] = th
    # agrupar versiones por (tipo, nombre)
    grupos = {}
    for v in versiones.values():
        grupos.setdefault((v['tipo'], v['slug'].lower()), []).append(v)
    items = []
    for (tipo, slug), vs in sorted(grupos.items()):
        vs.sort(key=lambda v: (v['formato'] != 'plantilla', v['fecha']), reverse=False)
        vs.sort(key=lambda v: v['fecha'], reverse=True)
        vs.sort(key=lambda v: v['formato'] != 'plantilla')       # la de plantilla mas nueva primero
        top = vs[0]
        iid = re.sub(r'[^a-z0-9]+', '_', ('%s_%s' % (tipo, slug)).lower()).strip('_')
        shows = []
        for v in vs:
            for a in v['apariciones']:
                if a['show'] not in shows:
                    shows.append(a['show'])
        thumb = None
        for v in vs:
            if v['thumb_origen']:
                dest = os.path.join(THUMBS, iid + '.jpg')
                if hacer_thumb(v['thumb_origen'], dest, rapido):
                    thumb = 'thumbs/' + iid + '.jpg'
                break
        extra = os.path.join(AQUI, 'thumbs_extra', iid + '.jpg')     # sacar_thumbs.py (render aproximado en TD)
        if thumb is None and os.path.isfile(extra) and hacer_thumb(extra, os.path.join(THUMBS, iid + '.jpg'), rapido):
            thumb = 'thumbs/' + iid + '.jpg'
            item_extra = True
        else:
            item_extra = False
        etq = []
        for v in vs:
            etq += [e for e in v['etiquetas'] if e not in etq]
        for v in vs:
            v.pop('thumb_origen', None)
            v.pop('slug', None)
            v.pop('tipo', None)
            v['importable'] = v['formato'] == 'plantilla' and v['llamada'] is not None
        if tipo == 'visual' and 'LZX' in etq:
            tipo = 'sinte'                          # SINTES: visuales de sintesis de video (LZX, Rutt/Etra, Sandin...)
        nombre = slug.replace('_', ' ').strip().upper()
        nombre = re.sub(r'^ISF ', '', nombre)       # pack ISF de la plantilla: "ISF MALA SENAL" -> "MALA SENAL"
        fam = familia(top.get('_texto', ''), slug, etq) if tipo == 'fx' else None
        for v in vs:
            v.pop('_texto', None)
        items.append(dict(id=iid, nombre=nombre, tipo=tipo, shows=shows, en_plantilla='PLANTILLA' in shows,
                          familia=fam, ia='IA' in etq,
                          etiquetas=etq, thumb=thumb, thumb_extra=item_extra, fecha=max(v['fecha'] for v in vs),
                          descripcion=top['descripcion'], versiones=vs))
    items += presets_sinte(shows)
    items.sort(key=lambda i: (i['tipo'], i['nombre']))
    cat = dict(generado=time.strftime('%Y-%m-%d %H:%M'), raiz=FREELANCE.replace('\\', '/'),
               shows=sorted({a['show'] for i in items for v in i['versiones'] for a in v['apariciones']}),
               items=items)
    with open(SALIDA, 'w', encoding='utf-8') as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    # resumen
    from collections import Counter
    print('\n==== catalogo: %d entradas (%d versiones) en %.0f s' % (len(items), len(versiones), time.time() - t0))
    print('por tipo:', dict(Counter(i['tipo'] for i in items)))
    print('importables:', sum(1 for i in items if i['versiones'][0]['importable']),
          '| con thumb:', sum(1 for i in items if i['thumb']),
          '| en varios shows:', sum(1 for i in items if len(i['shows']) > 1))
    print('por show:', dict(Counter(s for i in items for s in i['shows'])))
    print('etiquetas:', dict(Counter(e for i in items for e in i['etiquetas']).most_common()))
    print('familias (fx):', dict(Counter(i['familia'] for i in items if i['tipo'] == 'fx').most_common()),
          '| con IA:', sum(1 for i in items if i['ia']))
    print('->', SALIDA)


if __name__ == '__main__':
    main()
