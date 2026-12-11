#!/usr/bin/env python3
"""validar_shaders.py — compila TODOS los shaders de la plantilla con glslang, fuera de TouchDesigner.

Lo corre GitHub Actions en cada push (.github/workflows/shaders.yml): si un shader no compila, el push sale en
rojo con el archivo y la linea, antes de abrir TD (2026-12-01).

TD le agrega a cada pixel shader su propio encabezado (version, sTD2DInputs, vUV, TDOutputSwizzle...). Aqui se
imita con PRELUDIO y se pone '#line 1' para que el numero de linea del error sea el del archivo real.
Si un shader nuevo usa otra funcion o uniform de TD (TDSimplexNoise, uTDOutputInfo...), agregarla a PRELUDIO.

Uso:  python tools/ci/validar_shaders.py            (necesita glslangValidator en el PATH)
      python tools/ci/validar_shaders.py archivo.frag
Salida 0 = todos compilan · 1 = alguno con error · 2 = no hay glslangValidator.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXT = ('.frag', '.glsl', '.vert')
# GLSL MAT (3D): *.vert = vertex shader · *_mat.frag / *_frag.glsl junto a un .vert del mismo nombre = pixel
# shader del MAT. Se compilan con el encabezado del MAT (P, uv, TDDeform, TDWorldToProj...), no con el del TOP.
SALTAR = ('_descartados', 'Backup', '.git', 'lib')      # shaders que ya no se usan · lib/ = piezas sin main
LIB = os.path.join(RAIZ, 'shaders', 'lib')
INCLUDE = re.compile(r'^[ \t]*#include\s*</project2/shader_lib/(\w+)>[^\n]*$', re.M)


def expandir(txt):
    """TD resuelve `#include </project2/shader_lib/ruido>` con el DAT de la libreria (setup_shader_lib.py);
    aqui se pega el archivo shaders/lib/ruido.glsl en su lugar, con #line para no mover los numeros de linea."""
    def pegar(m):
        linea = txt.count('\n', 0, m.start()) + 1
        ruta = os.path.join(LIB, m.group(1) + '.glsl')
        if not os.path.exists(ruta):
            return '#error no existe shaders/lib/%s.glsl\n#line %d' % (m.group(1), linea + 1)
        cuerpo = open(ruta, encoding='utf-8-sig').read()
        return '#line 1\n%s\n#line %d' % (cuerpo, linea + 1)
    return INCLUDE.sub(pegar, txt)

PRELUDIO = '''#version 460
// --- lo que TouchDesigner agrega a un GLSL TOP / GLSL Multi TOP (imitado para validar) ---
uniform sampler2D sTD2DInputs[8];
struct TDTexInfo { vec4 res; vec4 depth; };
uniform TDTexInfo uTD2DInfos[8];
in vec3 vUV;
vec4 TDOutputSwizzle(vec4 c) { return c; }
uvec4 TDOutputSwizzle(uvec4 c) { return c; }
#line 1
'''


PRELUDIO_MAT_VERT = '''#version 460
// --- lo que TouchDesigner agrega al vertex shader de un GLSL MAT (imitado para validar) ---
in vec3 P;
in vec3 N;
in vec4 Cd;
in vec4 T;
in vec3 uv[8];
vec4 TDDeform(vec3 p) { return vec4(p, 1.0); }
vec4 TDDeform(vec4 p) { return p; }
vec4 TDWorldToProj(vec4 p) { return p; }
vec4 TDWorldToProj(vec3 p) { return vec4(p, 1.0); }
int TDInstanceID() { return 0; }
int TDCameraIndex() { return 0; }
#line 1
'''
PRELUDIO_MAT_FRAG = '''#version 460
// --- lo que TouchDesigner agrega al pixel shader de un GLSL MAT (imitado para validar) ---
void TDCheckDiscard() {}
vec4 TDOutputSwizzle(vec4 c) { return c; }
#line 1
'''


def tipo(ruta):
    """'vert' / 'mat' (pixel de un GLSL MAT) / 'top'."""
    r = ruta.lower()
    if r.endswith('.vert'):
        return 'vert'
    if r.endswith('_mat.frag') or (r.endswith('_frag.glsl') and os.path.exists(ruta[:-len('_frag.glsl')] + '_vert.glsl')):
        return 'mat'
    if r.endswith('_vert.glsl') and os.path.exists(ruta[:-len('_vert.glsl')] + '_frag.glsl'):
        return 'vert'
    return 'top'


def rel(ruta):
    try:
        return os.path.relpath(ruta, RAIZ).replace(os.sep, '/')
    except ValueError:                       # otro disco (p. ej. un archivo de prueba en C: con la plantilla en H:)
        return ruta.replace(os.sep, '/')


def shaders(args):
    if args:
        return [os.path.abspath(a) for a in args]
    r = []
    for base, dirs, files in os.walk(RAIZ):
        dirs[:] = [d for d in dirs if d not in SALTAR]
        r += [os.path.join(base, f) for f in files if f.endswith(EXT)]
    return sorted(r)


def validar(ruta, exe):
    txt = open(ruta, encoding='utf-8-sig').read()
    txt = re.sub(r'^\s*#version[^\n]*\n', '', txt, count=1)     # TD pone la version; si el archivo trae una, se usa la nuestra
    txt = expandir(txt)
    t_ = tipo(ruta)
    pre = {'vert': PRELUDIO_MAT_VERT, 'mat': PRELUDIO_MAT_FRAG}.get(t_, PRELUDIO)
    with tempfile.NamedTemporaryFile('w', suffix='.vert' if t_ == 'vert' else '.frag', delete=False, encoding='utf-8') as t:
        t.write(pre + txt)
        tmp = t.name
    try:
        p = subprocess.run([exe, '-S', 'vert' if t_ == 'vert' else 'frag', tmp], capture_output=True, text=True)
    finally:
        os.remove(tmp)
    salida = (p.stdout + p.stderr).replace(tmp, rel(ruta))
    errores = [l for l in salida.splitlines() if l.startswith('ERROR:')
               and 'compilation terminated' not in l and 'compilation errors' not in l]   # sin el renglon resumen
    return p.returncode == 0, errores


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    # GitHub (Ubuntu): glslangValidator · Windows: ~/tools/glslang/bin/glslang.exe (release oficial de KhronosGroup)
    exe = (shutil.which('glslangValidator') or shutil.which('glslang')
           or next((p for p in (os.path.expanduser('~/tools/glslang/bin/glslang.exe'),) if os.path.exists(p)), None))
    if exe is None:
        print('No encuentro glslang (Ubuntu: sudo apt-get install glslang-tools; Windows: ~/tools/glslang/bin).')
        return 2
    lista = shaders(sys.argv[1:])
    malos = 0
    for s in lista:
        ok, errores = validar(s, exe)
        nombre = rel(s)
        if ok:
            print('[ok] ' + nombre)
            continue
        malos += 1
        print('[X]  ' + nombre)
        for e in errores[:12]:
            m = re.match(r'ERROR: 0:(\d+): (.*)', e)
            linea, msg = (m.group(1), m.group(2)) if m else ('?', e)
            print('       linea %s: %s' % (linea, msg))
            if os.environ.get('GITHUB_ACTIONS'):       # anotacion en el archivo y la linea, en GitHub
                print('::error file=%s,line=%s::%s' % (nombre, linea if linea != '?' else 1, msg))
    print('\n%d shaders · %d con error' % (len(lista), malos))
    return 1 if malos else 0


if __name__ == '__main__':
    sys.exit(main())
