#!/usr/bin/env python3
"""isf_a_td.py — pasa un efecto ISF (formato de VDMX / Vidvox, archivos .fs) a un FX de la plantilla (Issue #18).

FUERA de TD:
    python tools/isf/isf_a_td.py efecto.fs                     -> shaders/efectos/<nombre>.frag + builder de ejemplo
    python tools/isf/isf_a_td.py efecto.fs --base base20 --nombre ondas
    python tools/isf/isf_a_td.py --lote <carpeta con .fs> [--salida <carpeta>]
        convierte TODOS, los compila con glslang (como CI) y deja REPORTE.md (sirve / ajustar / no sirve).
        Por default la salida va a _referencia/isf_td/ (fuera de git): de ahi se escogen los buenos y se pasan uno
        por uno con el primer modo.
Despues: revisar el builder (que base usar, rangos), correrlo en TD y probar con un lab.

Que traduce:
  - Encabezado JSON del ISF: INPUTS float / bool / long / color / point2D -> uniforms + sliders del contrato:
    los primeros 5 numericos son los 5 slots (en el orden del ISF: REVISAR que queden en orden de rol
    intensidad · velocidad · distorsion · color · firma), el resto extras, los color -> selector de color.
    bool y long llegan de TD como float (<nombre>_f) y un #define los regresa a bool / int como los espera el ISF.
  - inputImage (la imagen a procesar) -> sTD2DInputs[0]. Otras imagenes no se traducen (avisa).
  - IMG_NORM_PIXEL / IMG_PIXEL / IMG_THIS_PIXEL / IMG_THIS_NORM_PIXEL / IMG_SIZE, isf_FragNormCoord,
    vv_FragNormCoord, RENDERSIZE, TIME, TIMEDELTA, FRAMEINDEX, DATE, gl_FragColor, texture2D.
  - Lo que no sabe (PASSES de varias pasadas, persistentes, .vs propio, audio de ISF) lo avisa y no lo inventa.
LICENCIA (Issue #21): copia CREDIT / LICENSE del ISF al encabezado. Sin licencia = revisar antes de usarlo en un show.
"""
import json
import os
import re
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SIN_LICENCIA = 'SIN LICENCIA DECLARADA: revisar antes de usarlo en un show pagado (Issue #21)'
# pack oficial Vidvox/ISF-Files (MIT): estos creditos son de Vidvox y su gente; lo demas (ports de Shadertoy,
# GLSL Sandbox, otros autores) se marca para revisar.
VIDVOX = re.compile(r'vidvox|zoidberg|carter rosenberg|v002|\bvade\b|anton marini', re.I)
AJENO = re.compile(r'shadertoy|converted from|glslsandbox|glsl sandbox|by-nc|noncommercial|non-commercial|ported|based on', re.I)


def leer_isf(ruta):
    txt = open(ruta, encoding='utf-8-sig', errors='replace').read()
    m = re.match(r'\s*/\*(.*?)\*/', txt, re.S)
    if not m:
        raise ValueError('no tiene encabezado ISF (/*{ ... }*/ al principio)')
    meta = json.loads(m.group(1))
    return meta, txt[m.end():]


def traducir(meta, codigo):
    avisos = []
    pasadas = meta.get('PASSES') or []
    if len(pasadas) > 1:
        avisos.append('tiene %d PASSES (varias pasadas): solo se traduce el codigo, las pasadas hay que armarlas a mano' % len(pasadas))
    if any(p.get('PERSISTENT') for p in pasadas):
        avisos.append('usa buffers PERSISTENT (feedback): en TD va con un Feedback TOP (build_effect(feedback=True))')
    if meta.get('IMPORTED'):
        avisos.append('usa imagenes IMPORTED (archivos): no se traducen')

    imagenes = [i['NAME'] for i in meta.get('INPUTS', []) if i.get('TYPE') == 'image']
    principal = 'inputImage' if 'inputImage' in imagenes else (imagenes[0] if imagenes else 'inputImage')
    for otra in imagenes:
        if otra != principal:
            avisos.append('imagen extra "%s": se lee de la entrada 0 (revisar a mano)' % otra)

    numericos, colores, puntos, defs = [], [], [], []
    for i in meta.get('INPUTS', []):
        t, n = i.get('TYPE'), i['NAME']
        if t in ('float', 'bool', 'long', 'event'):
            if t in ('bool', 'event'):
                mn, mx = 0.0, 1.0
            elif t == 'long':
                vals = i.get('VALUES') or []
                mn = float(min(vals)) if vals else float(i.get('MIN', 0))
                mx = float(max(vals)) if vals else float(i.get('MAX', 1))
            else:
                mn, mx = float(i.get('MIN', 0.0)), float(i.get('MAX', 1.0))
            d = i.get('DEFAULT', mn)
            d = (1.0 if d else 0.0) if isinstance(d, bool) else float(d)
            uni = n if t == 'float' else n + '_f'
            if t in ('bool', 'event'):
                defs.append((n, '(%s > 0.5)' % uni))
            elif t == 'long':
                defs.append((n, 'int(%s + 0.5)' % uni))
            numericos.append((n, uni, mn, mx, d, i.get('LABEL', n)))
        elif t == 'color':
            defs.append((n, 'vec4(%s_rgb, 1.0)' % n))
            d = i.get('DEFAULT', [1, 1, 1, 1])
            colores.append((n, tuple(float(x) for x in (list(d) + [1, 1, 1])[:3])))
        elif t == 'point2D':
            d = i.get('DEFAULT', [0, 0])
            puntos.append((n, i.get('MIN', [0, 0]), i.get('MAX', [1, 1]), d))
        elif t in ('audio', 'audioFFT'):
            avisos.append('entrada de AUDIO "%s": en el rig el audio llega por la pagina Audio (uEnergy), conectar a mano' % n)
        elif t != 'image':
            avisos.append('entrada "%s" tipo %s no se traduce' % (n, t))

    c = codigo
    rep = [(r'\bIMG_THIS_NORM_PIXEL\s*\(\s*\w+\s*\)', 'texture(sTD2DInputs[0], vUV.st)'),
           (r'\bIMG_THIS_PIXEL\s*\(\s*\w+\s*\)', 'texture(sTD2DInputs[0], vUV.st)'),
           (r'\bIMG_NORM_PIXEL\s*\(\s*\w+\s*,', 'texture(sTD2DInputs[0],'),
           (r'\bIMG_PIXEL\s*\(\s*\w+\s*,', 'isf_px(sTD2DInputs[0],'),
           (r'\bIMG_SIZE\s*\(\s*\w+\s*\)', 'vec2(textureSize(sTD2DInputs[0], 0))'),
           (r'\bisf_FragNormCoord\b', 'vUV.st'), (r'\bvv_FragNormCoord\b', 'vUV.st'),
           (r'\bRENDERSIZE\b', 'uResolution'), (r'\bTIMEDELTA\b', '(1.0 / 60.0)'), (r'\bTIME\b', 'uTime'),
           (r'\bFRAMEINDEX\b', 'int(uTime * 60.0)'), (r'\bDATE\b', 'vec4(2026.0, 1.0, 1.0, uTime)'),
           (r'\bgl_FragColor\b', 'fragColor'), (r'\btexture2D(Rect)?\s*\(', 'texture(')]
    for a, b in rep:
        c = re.sub(a, b, c)
    if principal:
        c = re.sub(r'(?<![.\w])%s\b' % re.escape(principal), 'sTD2DInputs[0]', c)   # la imagen usada directo como sampler
    # bool / long / color: se cambia el nombre en el codigo (no #define: un bool llamado r rompia el .r de un vec4)
    for n, expr in defs:
        c = re.sub(r'(?<![.\w])%s\b' % re.escape(n), expr, c)
    if 'PASSINDEX' in c:
        c = '#define PASSINDEX 0   // varias pasadas en ISF: aqui solo corre la primera\n' + c
    if re.search(r'\bIMG_\w+', c):
        avisos.append('quedaron funciones IMG_ sin traducir: %s' % ', '.join(sorted(set(re.findall(r'\bIMG_\w+', c)))))
    if 'PASSINDEX' in c:
        avisos.append('usa PASSINDEX (varias pasadas): revisar')
    if re.search(r'\bisf_\w+|\bvv_\w+', c):
        avisos.append('usa variables del vertex shader propio (%s): revisar' % ', '.join(sorted(set(re.findall(r'\b(?:isf|vv)_\w+', c)))))
    return dict(numericos=numericos, colores=colores, puntos=puntos, defs=defs, cuerpo=c, avisos=avisos,
                generador=not imagenes)


def licencia_de(meta, ruta, por_default=''):
    lic = (meta.get('LICENSE') or '').strip()
    if lic:
        return lic
    texto = open(ruta, encoding='utf-8-sig', errors='replace').read()
    credito = meta.get('CREDIT', '') or ''
    if por_default and VIDVOX.search(credito) and not AJENO.search(texto):
        return por_default
    if AJENO.search(texto):
        return SIN_LICENCIA + ' · menciona otra fuente (Shadertoy / port): revisar su licencia original'
    return SIN_LICENCIA


def convertir(ruta, nombre, base='baseXX', licencia_default=''):
    meta, codigo = leer_isf(ruta)
    t = traducir(meta, codigo)
    avisos = list(t['avisos'])
    if os.path.exists(os.path.splitext(ruta)[0] + '.vs'):
        avisos.append('trae vertex shader propio (%s.vs): lo que calcula ahi no existe en TD, revisar' % os.path.splitext(os.path.basename(ruta))[0])
    credito = meta.get('CREDIT', '') or 'sin credito'
    licencia = licencia_de(meta, ruta, licencia_default)
    numericos, colores, puntos = t['numericos'], t['colores'], t['puntos']

    decl = ['uniform float uTime;', 'uniform vec2  uResolution;', 'uniform float uEnergy;']
    decl += ['uniform float %s;' % s[1] for s in numericos]
    decl += ['uniform vec3  %s_rgb;' % n for n, _ in colores]
    decl += ['uniform vec2  %s;' % n for n, *_ in puntos]
    libres = ['uLibre%d' % i for i in range(1, 6 - len(numericos))] if len(numericos) < 5 else []
    decl += ['uniform float %s;   // slot sin uso (el ISF tenia menos de 5 numericos)' % n for n in libres]
    ayuda = ['vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }']
    frag = ['// %s.frag — FX traducido de ISF con tools/isf/isf_a_td.py (%s)' % (nombre, os.path.basename(ruta)),
            '// Credito: %s' % credito, '// Licencia: %s' % licencia,
            '// Descripcion: %s' % (meta.get('DESCRIPTION', '') or '-'), ''] + decl + \
        ['out vec4 fragColor;'] + ayuda + [''] + [t['cuerpo'].strip(), '']

    slots = [(s[0], s[1], s[2], s[3], s[4], s[5]) for s in numericos[:5]]
    slots += [(n, n, 0.0, 1.0, 0.0, 'Libre') for n in libres]
    extras = [(s[0], s[1], s[2], s[3], s[4], s[5]) for s in numericos[5:]]
    for n, mn, mx, d in puntos:
        avisos.append('point2D "%s": va como uniform vec2 fijo en %s (agregalo a mano si se mueve)' % (n, d))
    par = lambda s: s[:1].upper() + re.sub(r'[^A-Za-z0-9]', '', s[1:]).lower()
    fila = lambda s: "        (%r, %r, %s, %s, %s, %r)" % (par(s[0]), s[1], s[2], s[3], s[4], s[5])
    builder = '''# setup_%(base)s_%(nombre)s.py — FX "%(nombre)s" traducido de ISF (%(archivo)s) con tools/isf/isf_a_td.py.
# Credito: %(credito)s
# Licencia: %(licencia)s
# REVISAR antes de usar: base (%(base)s), que los 5 slots queden en orden de rol (intensidad · velocidad ·
# distorsion · color · firma) y los rangos. Los colores van a mano: la regla del rig es color de la PALETA.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)

CONFIG = dict(
    base=%(base)r,
    shader='shaders/efectos/%(nombre)s.frag',
    five_slots=[
%(slots)s
    ],
    signature_extras=[
%(extras)s
    ],
    color_uniforms=[
%(colores)s
    ],
)


def run():
    op('/project2/' + CONFIG['base']).allowCooking = True
    tdvj_core.build_effect(**CONFIG)


run()
''' % dict(base=base, nombre=nombre, archivo=os.path.basename(ruta), credito=credito, licencia=licencia,
           slots=',\n'.join(fila(s) for s in slots), extras=',\n'.join(fila(s) for s in extras),
           colores=',\n'.join("        (%r, %r, %r)" % (par(n), n + '_rgb', rgb) for n, rgb in colores))
    return dict(frag='\n'.join(frag), builder=builder, avisos=avisos, slots=slots, extras=extras, colores=colores,
                licencia=licencia, credito=credito, generador=t['generador'], meta=meta)


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def uno(ruta):
    opc = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    nombre = slug(opc('--nombre', os.path.splitext(os.path.basename(ruta))[0]))
    base = opc('--base', 'baseXX')
    r = convertir(ruta, nombre, base, opc('--licencia', ''))
    dest_frag = os.path.join(RAIZ, 'shaders', 'efectos', nombre + '.frag')
    open(dest_frag, 'w', encoding='utf-8').write(r['frag'])
    dest_b = os.path.join(RAIZ, 'builders', 'efectos', 'setup_%s_%s.py' % (base, nombre)) if base != 'baseXX' else \
        os.path.join(RAIZ, 'tools', 'isf', 'salida', 'setup_baseXX_%s.py' % nombre)
    os.makedirs(os.path.dirname(dest_b), exist_ok=True)
    open(dest_b, 'w', encoding='utf-8').write(r['builder'])
    print('[ok] %s\n[ok] %s' % (os.path.relpath(dest_frag, RAIZ), os.path.relpath(dest_b, RAIZ)))
    print('     slots: %s · extras: %d · colores: %d' % (', '.join(s[0] for s in r['slots']), len(r['extras']), len(r['colores'])))
    if r['generador']:
        print('[!] no recibe imagen: es un GENERADOR (va como visual, no como FX de camara)')
    for a in r['avisos']:
        print('[!] ' + a)
    if r['licencia'].startswith('SIN LICENCIA'):
        print('[!] licencia: ' + r['licencia'])
    return 0


def lote(carpeta, salida):
    sys.path.insert(0, os.path.join(RAIZ, 'tools', 'ci'))
    import shutil
    import validar_shaders as V
    exe = (shutil.which('glslangValidator') or shutil.which('glslang')
           or next((p for p in (os.path.expanduser('~/tools/glslang/bin/glslang.exe'),) if os.path.exists(p)), None))
    os.makedirs(os.path.join(salida, 'frag'), exist_ok=True)
    os.makedirs(os.path.join(salida, 'builders'), exist_ok=True)
    filas = []
    for f in sorted(os.listdir(carpeta)):
        if not f.endswith('.fs'):
            continue
        ruta, nombre = os.path.join(carpeta, f), slug(os.path.splitext(f)[0])
        try:
            r = convertir(ruta, nombre, 'baseXX', 'MIT (pack Vidvox/ISF-Files)')
        except Exception as e:
            filas.append(dict(archivo=f, nombre=nombre, estado='no sirve', tipo='?', nota='no se pudo leer: %s' % e,
                              licencia='-', errores=[]))
            continue
        fr = os.path.join(salida, 'frag', nombre + '.frag')
        open(fr, 'w', encoding='utf-8').write(r['frag'])
        open(os.path.join(salida, 'builders', 'setup_baseXX_%s.py' % nombre), 'w', encoding='utf-8').write(r['builder'])
        ok, errores = V.validar(fr, exe) if exe else (None, ['sin glslang'])
        graves = [a for a in r['avisos'] if re.search(r'PASSES|PERSISTENT|PASSINDEX|IMPORTED|vertex shader|sin traducir', a)]
        estado = 'no compila' if ok is False else ('ajustar' if graves else 'sirve')
        filas.append(dict(archivo=f, nombre=nombre, estado=estado, tipo='generador' if r['generador'] else 'FX',
                          nota=' · '.join(r['avisos']), licencia=r['licencia'], errores=errores[:2],
                          desc=r['meta'].get('DESCRIPTION', '') or '', cat=', '.join(r['meta'].get('CATEGORIES', []) or [])))
    cuenta = {}
    for x in filas:
        cuenta[x['estado']] = cuenta.get(x['estado'], 0) + 1
    rev = sum(1 for x in filas if x['licencia'].startswith('SIN LICENCIA'))
    md = ['# Pack ISF convertido (tools/isf/isf_a_td.py --lote)', '',
          'Origen: `%s` · %d archivos · ' % (carpeta.replace(os.sep, '/'), len(filas)) +
          ' · '.join('%s: %d' % kv for kv in sorted(cuenta.items())) + ' · licencia por revisar: %d' % rev, '',
          '- **sirve**: compila igual que en TD y es de una pasada. Pasarlo al rig con el modo de uno (`--base baseNN --nombre ...`).',
          '- **ajustar**: compila pero usa varias pasadas, feedback o su propio vertex shader: hay que armarlo a mano.',
          '- **no compila**: el traductor no lo entendio (error abajo).', '']
    for est in ('sirve', 'ajustar', 'no compila', 'no sirve'):
        grupo = [x for x in filas if x['estado'] == est]
        if not grupo:
            continue
        md += ['## %s (%d)' % (est.upper(), len(grupo)), '', '| archivo | tipo | categoria | licencia | nota |', '|---|---|---|---|---|']
        for x in grupo:
            nota = x['nota'] or (x.get('desc') or '')
            if x['errores']:
                nota = '; '.join(x['errores'])
            md.append('| %s | %s | %s | %s | %s |' % (x['archivo'], x['tipo'], x.get('cat', ''),
                                                      'revisar' if x['licencia'].startswith('SIN LICENCIA') else x['licencia'],
                                                      nota.replace('|', '/')[:220]))
        md.append('')
    open(os.path.join(salida, 'REPORTE.md'), 'w', encoding='utf-8').write('\n'.join(md))
    json.dump(filas, open(os.path.join(salida, 'reporte.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('%d archivos · %s · licencia por revisar: %d' % (len(filas), ' · '.join('%s: %d' % kv for kv in sorted(cuenta.items())), rev))
    print('reporte: ' + os.path.join(salida, 'REPORTE.md'))
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    if '--lote' in sys.argv:
        carpeta = sys.argv[sys.argv.index('--lote') + 1]
        salida = sys.argv[sys.argv.index('--salida') + 1] if '--salida' in sys.argv else os.path.join(RAIZ, '_referencia', 'isf_td')
        return lote(carpeta, salida)
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and not sys.argv[i - 1].startswith('--')]
    if not args:
        print(__doc__)
        return 2
    try:
        return uno(args[0])
    except ValueError as e:
        print('[X] %s: %s' % (args[0], e))
        return 1


if __name__ == '__main__':
    sys.exit(main())
