# importar.py — trae un visual / FX / escena del CATALOGO DE VISUALES al show abierto.
# Corre DENTRO de TD (Textport), con el id que da la pagina del catalogo (boton COPIAR):
#   exec(open(project.folder + '/tools/catalogo/importar.py', encoding='utf-8').read()); importar('visual_sinte_lzx')
# Opciones: importar(id, base=7)  -> en esa base (si esta libre) · version=1 -> otra version del catalogo
#           importar(id, solo_copiar=True) -> copia archivos y escribe el builder, sin construir
#           buscar('lzx') -> lista ids que coinciden
# Que hace: copia el builder (con su numero de base nuevo) + shaders + assets que falten, revisa que el
# _lib del show tenga lo que el builder usa, lo construye en la primera base LIBRE (sin paginas, sin cook,
# sin builder), acomoda la fila (acomodar_pads.py) y la UI se rehace sola. Las carpetas de origen solo se leen.
# Un shader con el mismo nombre pero otro contenido no se pisa: se copia como <nombre>__<origen>.<ext>.
import json, os, re, shutil, sys, traceback

_TIPOS = {'visual': ('visuales', 'VISUAL_BASES'), 'fx': ('efectos', 'EFFECT_BASES'), 'escena': ('layouts', None),
          'sinte': ('visuales', 'VISUAL_BASES')}       # SINTES = visuales de sintesis de video


def _catalogo_ruta():
    """El catalogo vive en la PLANTILLA (BOILERPLATE_TD/tools/catalogo); si no se encuentra, el de este show."""
    d = project.folder
    for _ in range(5):
        p = os.path.join(d, 'BOILERPLATE_TD', 'tools', 'catalogo', 'catalogo.json')
        if os.path.isfile(p):
            return p
        d = os.path.dirname(d)
    return os.path.join(project.folder, 'tools', 'catalogo', 'catalogo.json')


def _cargar():
    with open(_catalogo_ruta(), encoding='utf-8') as f:
        return json.load(f)


def buscar(texto=''):
    t = texto.lower()
    for i in _cargar()['items']:
        if t in (i['id'] + ' ' + ' '.join(i['etiquetas']) + ' ' + ' '.join(i['shows'])).lower():
            print('%-34s %-7s %-40s %s' % (i['id'], i['tipo'], ', '.join(i['shows'])[:40], ' '.join(i['etiquetas'])))


def _lib_tiene(mod, nombre):
    p = os.path.join(project.folder, '_lib', mod + '.py')
    if not os.path.isfile(p):
        return False
    txt = open(p, encoding='utf-8', errors='ignore').read()
    return re.search(r'^(def|class)\s+%s\b|^%s\s*=' % (nombre, nombre), txt, re.M) is not None


def _base_libre(n, carpeta):
    b = op('/project2/base%d' % n)
    if b is None:
        return False
    if b.customPages or b.allowCooking:
        return False
    return not any(re.match(r'setup_base%d_' % n, f) for f in os.listdir(carpeta))


def _copiar(src, rel, slug_origen, avisos):
    """Copia src a project.folder/rel; si ya hay otro archivo distinto ahi, a rel__origen. Devuelve la rel final."""
    dst = os.path.join(project.folder, rel)
    if os.path.isfile(dst):
        if open(dst, 'rb').read() == open(src, 'rb').read():
            return rel
        raiz, ext = os.path.splitext(rel)
        rel = '%s__%s%s' % (raiz, slug_origen, ext)
        dst = os.path.join(project.folder, rel)
        avisos.append('ya habia otro %s: se copio como %s' % (os.path.basename(raiz + ext), rel))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return rel


def importar(iid, base=None, version=0, solo_copiar=False, otra_vez=False):
    cat = _cargar()
    item = next((i for i in cat['items'] if i['id'] == iid), None)
    if item is None:
        print('[catalogo] no hay "%s". buscar("palabra") lista los ids.' % iid)
        return None
    v = item['versiones'][version]
    tipo = item['tipo']
    if not v.get('importable'):
        print('[catalogo] %s es de un show de formato viejo (%s): no se monta solo. Builder: %s' % (
            iid, v['formato'], v['apariciones'][0]['carpeta'] + '/' + v['apariciones'][0]['builder']))
        return None
    # origen: la primera aparicion cuyos archivos existan (no este mismo show)
    aqui = os.path.normcase(os.path.normpath(project.folder))
    ap = None
    for a in v['apariciones']:
        raiz = os.path.join(cat['raiz'], a['carpeta'])
        if os.path.isfile(os.path.join(raiz, a['builder'])):
            ap = a
            if os.path.normcase(os.path.normpath(raiz)) != aqui:
                break
    if ap is None:
        print('[catalogo] no encuentro el builder de origen de', iid)
        return None
    raiz = os.path.join(cat['raiz'], ap['carpeta'])
    origen = re.sub(r'[^a-z0-9]+', '_', ap['show'].lower()).strip('_')[:24]
    sub, lista_bases = _TIPOS[tipo]
    carpeta = os.path.join(project.folder, 'builders', sub)
    os.makedirs(carpeta, exist_ok=True)
    avisos = []

    # 1) lo que el builder usa del _lib del show
    faltan = []
    for ref in v.get('libs', []):
        mod, nom = ref.split('.', 1)
        if not _lib_tiene(mod, nom):
            faltan.append(ref)
    if faltan:
        print('[catalogo] el _lib de este show no tiene: %s (viene de %s). Pon al dia el _lib con la plantilla '
              'o copia esas funciones; no se importo nada.' % (', '.join(faltan), ap['show']))
        return None
    if tipo == 'escena' and op('/project2/base17') is None:
        print('[catalogo] este show no tiene ESCENA (modulos.escena_modular): no se puede traer una escena.')
        return None

    # 2) base libre (y que no este ya en el show)
    cola = re.sub(r'^setup_base\d+_', '', os.path.basename(ap['builder']))
    ya = [f for f in os.listdir(carpeta) if re.sub(r'^setup_base\d+_', '', f) == cola]
    if ya and tipo != 'escena' and not otra_vez:
        print('[catalogo] este show ya tiene %s. importar(%r, otra_vez=True) para tener otra copia.' % (ya[0], iid))
        return None
    texto = open(os.path.join(raiz, ap['builder']), encoding='utf-8-sig').read()
    if tipo != 'escena':
        if project.folder + '/_lib' not in sys.path:
            sys.path.insert(0, project.folder + '/_lib')
        import rig
        bases = getattr(rig, lista_bases)
        if base is None:
            base = next((n for n in bases if _base_libre(n, carpeta)), None)
            if base is None:
                print('[catalogo] no hay base libre en %s (%s-%s).' % (lista_bases, bases[0], bases[-1]))
                return None
        elif not _base_libre(base, carpeta):
            print('[catalogo] base%d no esta libre (tiene paginas, cocina o ya tiene builder).' % base)
            return None
        vieja = ap.get('base')
        if vieja is not None:
            texto = re.sub(r'\bbase0*%d\b' % vieja, 'base%d' % base, texto)
        nombre_bld = 'setup_base%d_%s.py' % (base, re.sub(r'^setup_base\d+_', '', os.path.basename(ap['builder'])[:-3]))
    else:
        nombre_bld = os.path.basename(ap['builder'])
        if os.path.isfile(os.path.join(carpeta, nombre_bld)):
            print('[catalogo] este show ya tiene %s.' % nombre_bld)
            return None

    # 3) shaders y assets (solo los que falten; nunca se pisa algo distinto)
    for rel in v['shaders'] + v.get('assets', []):
        src = os.path.join(raiz, rel)
        if not os.path.isfile(src):
            avisos.append('no esta en el origen: ' + rel)
            continue
        final = _copiar(src, rel, origen, avisos)
        if final != rel:
            texto = texto.replace(rel, final)
            if os.path.basename(rel) in texto and rel not in texto:   # builders que nombran solo el archivo
                texto = texto.replace("'%s'" % os.path.basename(rel), "'%s'" % os.path.basename(final))

    # 4) builder
    marca = '# [catalogo] importado de %s (%s) el %s\n' % (ap['show'], ap['builder'], __import__('time').strftime('%Y-%m-%d'))
    ruta_bld = os.path.join(carpeta, nombre_bld)
    with open(ruta_bld, 'w', encoding='utf-8', newline='\n') as f:
        f.write(marca + texto)
    print('[catalogo] builder -> builders/%s/%s' % (sub, nombre_bld))
    for a in avisos:
        print('  [aviso]', a)
    if solo_copiar:
        return ruta_bld

    # 5) construir y acomodar
    try:
        exec(compile(open(ruta_bld, encoding='utf-8').read(), ruta_bld, 'exec'),
             dict(globals(), __file__=ruta_bld, __name__='__tdvj_builder__'))
    except Exception:
        traceback.print_exc()
        print('[catalogo] el builder fallo; quedo en builders/%s/%s para revisarlo.' % (sub, nombre_bld))
        return None
    if tipo != 'escena':
        for g in op('/project2/base%d' % base).findChildren(type=glslTOP):
            for w in re.findall(r"Uniform '(\w+)' is not assigned", g.warnings() or ''):
                print("  [aviso] %s: el uniform %s no esta ligado (en %s lo ligaba otro script del show, p.ej. logo_tamano.py)"
                      % (g.name, w, ap['show']))
        ap_py = project.folder + '/builders/herramientas/acomodar_pads.py'
        if os.path.isfile(ap_py):
            try:
                exec(open(ap_py, encoding='utf-8').read(), dict(globals()))
            except Exception as e:
                print('  [aviso] acomodar_pads:', e)
    print('[catalogo] listo: %s (%s) %s' % (item['nombre'], ap['show'], ('-> base%d' % base) if base else '-> ESCENA'))
    return base or nombre_bld
