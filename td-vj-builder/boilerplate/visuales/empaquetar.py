#!/usr/bin/env python3
"""empaquetar.py — convierte el builder de un visual (de un show o de la plantilla) en un paquete del catalogo.

FUERA de TD, desde la carpeta de la plantilla:
    python visuales/empaquetar.py "<carpeta del show>/builders/visuales/setup_base4_lluvia.py"
    python visuales/empaquetar.py <builder> --nombre lluvia --show "Flow Fest 2026" --probar
Opciones: --nombre (default: lo que sigue a setup_baseN_) · --show (de que show salio; default: la carpeta del show)
          --probar (solo dice que haria) · --forzar (rehace setup.py y shaders de un paquete que ya existe;
          el visual.json se conserva y solo se le agregan los campos que falten)

Que hace (la carpeta de origen solo se lee):
  - visuales/<nombre>/setup.py = el builder con base='baseN' -> base=BASE (lo pone colocar.py) y las rutas de sus
    shaders apuntando al paquete.
  - copia los shaders que el builder nombra (.glsl / .frag) a visuales/<nombre>/.
  - visual.json con lo que se puede leer del builder (los 5 sliders con su comentario, feedback, audio) y lo demas
    "por llenar" (descripcion, mood, tags, LED, licencia).
Lo que no copia (y avisa): .tox, videos, funciones de un _lib propio del show. Ver docs/visuales.md.
"""
import ast
import json
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import catalogo  # noqa: E402

RE_SHADER = re.compile(r"""(['"])([\w./ -]*?\.(?:glsl|frag|vert|comp))\1""")
RE_BASE = re.compile(r"""\bbase\s*=\s*['"]base0*\d+['"]""")
AUDIO = ('u_bass', 'u_low', 'u_mid', 'u_high', 'u_kick')
POR_LLENAR = 'POR LLENAR'
CABEZA = '''# setup.py del paquete visuales/%(nombre)s (catalogo de visuales, visuales/LEEME.md).
# No se corre solo: lo corre builders/visuales/setup_baseN_%(nombre)s.py (lo escribe visuales/colocar.py) con BASE='baseN'.
BASE = globals().get('BASE')
if not BASE:
    raise SystemExit('[alto] %(nombre)s: corre builders/visuales/setup_baseN_%(nombre)s.py, no este setup.py (falta BASE)')
'''


def raiz_show(ruta):
    """La carpeta del show: la primera hacia arriba que tenga builders/ o shaders/."""
    d = os.path.dirname(os.path.abspath(ruta))
    for _ in range(6):
        if os.path.isdir(os.path.join(d, 'shaders')) or os.path.basename(d) == 'builders':
            return os.path.dirname(d) if os.path.basename(d) == 'builders' else d
        d = os.path.dirname(d)
    return os.path.dirname(os.path.dirname(os.path.abspath(ruta)))


def sliders(texto):
    """five_slots del builder -> [{rol, nombre, uniform, min, max, default, hace}] (hace = el comentario de la linea)."""
    lineas = texto.splitlines()
    try:
        arbol = ast.parse(texto)
    except SyntaxError:
        return []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.keyword) and nodo.arg == 'five_slots' and isinstance(nodo.value, (ast.List, ast.Tuple)):
            out = []
            for i, el in enumerate(nodo.value.elts[:5]):
                try:
                    t = ast.literal_eval(el)
                except ValueError:
                    continue
                com = lineas[el.lineno - 1].split('#', 1)
                hace = re.sub(r'^S\d\s*', '', com[1].strip()) if len(com) > 1 else POR_LLENAR
                out.append(dict(rol=catalogo.ROLES[i], nombre=t[0], uniform=t[1], min=t[2], max=t[3], default=t[4],
                                hace=hace))
            return out
    return []


def usa_audio(shaders_txt):
    """True si algun shader USA (no solo declara) un uniform de audio."""
    for t in shaders_txt:
        cuerpo = re.sub(r'^\s*uniform[^\n]*', '', t, flags=re.M)
        if any(re.search(r'\b%s\b' % u, cuerpo) for u in AUDIO):
            return True
    return False


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opc = {}
    for k in ('--nombre', '--show'):
        if k in sys.argv:
            v = sys.argv[sys.argv.index(k) + 1]
            opc[k[2:]] = v
            args = [a for a in args if a != v]
    if not args:
        print(__doc__)
        return 2
    builder = os.path.abspath(args[0])
    probar, forzar = '--probar' in sys.argv, '--forzar' in sys.argv
    texto = open(builder, encoding='utf-8-sig').read()
    if catalogo.stub_de(texto):
        raise SystemExit('[X] %s ya viene de un paquete (%s): copia la carpeta visuales/%s entera'
                         % (os.path.basename(builder), catalogo.stub_de(texto), catalogo.stub_de(texto)))
    show = raiz_show(builder)
    m = re.match(r'setup_base\d+_(\w+)\.py$', os.path.basename(builder))
    nombre = opc.get('nombre') or (m.group(1) if m else os.path.basename(builder)[:-3])
    nombre = re.sub(r'[^a-z0-9_]+', '_', nombre.lower()).strip('_')
    dest = os.path.join(RAIZ, 'visuales', nombre)
    if os.path.isdir(dest) and not forzar:
        raise SystemExit('[X] ya hay un paquete visuales/%s (--forzar lo rehace; --nombre otro)' % nombre)
    if not RE_BASE.search(texto):
        raise SystemExit("[X] no encuentro base='baseN' en el builder: adaptalo a mano (docs/visuales.md)")

    avisos, copias, sh_txt = [], [], []
    nuevo = RE_BASE.sub('base=BASE', texto)
    for _, rel in sorted(set(RE_SHADER.findall(texto))):
        src = os.path.join(show, rel)
        if not os.path.isfile(src):
            avisos.append('no encuentro el shader %s en %s' % (rel, show))
            continue
        final = 'visuales/%s/%s' % (nombre, os.path.basename(rel))
        copias.append((src, os.path.join(RAIZ, final)))
        sh_txt.append(open(src, encoding='utf-8', errors='ignore').read())
        nuevo = re.sub(r"""(['"])%s\1""" % re.escape(rel), lambda mm: mm.group(1) + final + mm.group(1), nuevo)
    codigo = '\n'.join(l.split('#', 1)[0] for l in nuevo.splitlines())     # sin comentarios
    if re.search(r'\bbase0*\d+\b', codigo):
        avisos.append('el builder todavia nombra una base fija (baseN) fuera de base=: revisa setup.py')
    for pat, que in ((r'\.tox\b', '.tox'), (r'\.(mov|mp4)\b', 'video'),
                     (r'^\s*import (?!(?:sys|importlib|os|re|math|json|tdvj_core|rig)\b)(\w+)', '_lib')):
        for mm in re.finditer(pat, texto, re.M):
            avisos.append('usa %s (%s): no se copia; anotalo en "requiere" del visual.json' % (que, mm.group(0).strip()))

    # cabecera: sin "setup_baseN_x.py — " ni la linea "Uso: Text DAT ..." (el paquete no se corre solo)
    nuevo = re.sub(r'^# setup_base\d+_\w+\.py\s*[—-]\s*', '# ', nuevo, count=1, flags=re.M)
    nuevo = re.sub(r'^#[^\n]*\bUso:[^\n]*\n', '', nuevo, flags=re.M)

    sl = sliders(texto)
    if len(sl) < 5:
        avisos.append('no pude leer los 5 sliders (five_slots): llenalos a mano en visual.json')
    v = dict(
        nombre=nombre, titulo=nombre.replace('_', ' ').capitalize(),
        descripcion=next((re.sub(r'^#\s*(setup_base\d+_\w+\.py\s*[—-]\s*)?', '', l).strip()
                          for l in texto.splitlines() if l.startswith('#') and len(l) > 3), POR_LLENAR),
        mood=[], tags=[], sliders=sl,
        feedback=bool(re.search(r'feedback\s*=\s*True', texto)),
        audio=usa_audio(sh_txt), led=None, led_nota=POR_LLENAR,
        licencia=POR_LLENAR, show=opc.get('show') or os.path.basename(show), requiere=[],
        gpu_ms={})
    jpath = os.path.join(dest, 'visual.json')
    if os.path.isfile(jpath):
        viejo = json.load(open(jpath, encoding='utf-8'))
        for k, val in v.items():
            viejo.setdefault(k, val)
        v = viejo

    print('%s -> visuales/%s/' % (os.path.relpath(builder, show), nombre))
    for s, d in copias:
        print('  shader', os.path.relpath(d, RAIZ))
    for a in avisos:
        print('  [aviso]', a)
    if probar:
        print('(--probar: no se escribio nada)')
        return 0
    os.makedirs(dest, exist_ok=True)
    for s, d in copias:
        shutil.copyfile(s, d)
    with open(os.path.join(dest, 'setup.py'), 'w', encoding='utf-8', newline='\n') as h:
        h.write(CABEZA % {'nombre': nombre} + nuevo)
    with open(jpath, 'w', encoding='utf-8', newline='\n') as h:
        json.dump(v, h, indent=2, ensure_ascii=False)
        h.write('\n')
    print('[ok] visuales/%s · llena lo "%s" en visual.json y revisa la licencia (regla 8 de modulos/LEEME.md)'
          % (nombre, POR_LLENAR))
    return 0


if __name__ == '__main__':
    sys.exit(main())
