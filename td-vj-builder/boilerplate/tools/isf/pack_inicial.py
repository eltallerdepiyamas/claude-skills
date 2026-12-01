#!/usr/bin/env python3
"""pack_inicial.py — los 8 FX ISF escogidos del pack Vidvox/ISF-Files (MIT), al contrato del rig (base20-27).

FUERA de TD:  python tools/isf/pack_inicial.py      (necesita el pack en _referencia/isf_vidvox: ver docs/flujo.md)
Escribe shaders/efectos/isf_<nombre>.frag + builders/efectos/setup_baseNN_isf_<nombre>.py. Correr otra vez si
cambia el convertidor (tools/isf/isf_a_td.py); lo escogido y el orden de los sliders vive aqui (PACK).

Contrato (los 5 sliders en orden de rol, igual que Trama):
  1 intensidad = Mezcla   (uMezcla: cuanto efecto sobre la imagen original; lo pone el envoltorio, igual en todos)
  2 velocidad             (la del ISF si tiene; si no, anima su parametro principal con uTime * uSpeed)
  3 distorsion            (parametro del ISF)
  4 color = Tinte         (uColor: tine el efecto con Tinta, color de la PALETA; envoltorio, igual en todos)
  5 firma                 (lo que hace unico al efecto)
Lo demas del ISF va de extras. Los point2D quedan fijos en su default (constante en el codigo).
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import isf_a_td as I  # noqa: E402

RAIZ = I.RAIZ
PACK_DIR = os.path.join(RAIZ, '_referencia', 'isf_vidvox', 'ISF')
LICENCIA = 'MIT (pack Vidvox/ISF-Files)'

# archivo ISF, base, nombre, velocidad (uniform del ISF o None = uSpeed nuevo), distorsion, firma,
# cambios en el codigo (identificador -> expresion; se aplican solo al cuerpo), (min, max, default) de uSpeed,
# puntos = point2D con otro valor fijo que su default (el centro del Caleidoscopio viene en la esquina)
PACK = [
    dict(isf='Bad TV', base='base20', nombre='mala_senal', titulo='Mala senal (TV vieja)',
         vel=('speed', 'Velocidad'), dist=('distortion1', 'Distorsion'), firma=('scanLineIntensity', 'Rayas')),
    dict(isf='JPEG Block Corruption', base='base21', nombre='jpeg_roto', titulo='JPEG roto',
         vel=None, vel_rango=(0.0, 4.0, 1.0), dist=('blockDisplace', 'Desplazar bloques', 0.35),
         firma=('blockSize', 'Tamano de bloque'),
         cambios={'seed': '(seed + floor(uTime * uSpeed * 8.0))'}),
    dict(isf='Glitch Shifter', base='base22', nombre='glitch_corte', titulo='Glitch de cortes',
         vel=None, vel_rango=(0.0, 4.0, 1.0), dist=('glitch_horizontal', 'Corrimiento'),
         firma=('glitch_size', 'Tamano del corte'), cambios={'uTime': '(uTime * uSpeed)'}),
    dict(isf='Chromatic Aberration', base='base23', nombre='aberracion', titulo='Aberracion cromatica',
         vel=None, vel_rango=(0.0, 4.0, 0.0), dist=('amount', 'Separacion'), firma=('falloff', 'Caida al borde'),
         cambios={'amount': '(amount * (1.0 + 0.6 * sin(uTime * uSpeed * 6.2832)))'}),
    dict(isf='Kaleidoscope', base='base24', nombre='caleidoscopio', titulo='Caleidoscopio',
         vel=None, vel_rango=(-1.0, 1.0, 0.1), dist=('slidex', 'Corrimiento horizontal'), firma=('sides', 'Lados'),
         cambios={'angle': '(angle + uTime * uSpeed)'}, puntos={'center': (0.5, 0.5)}),
    dict(isf='Shockwave', base='base25', nombre='onda_choque', titulo='Onda de choque',
         vel=None, vel_rango=(0.0, 2.0, 0.5), dist=('magnitude', 'Fuerza'), firma=('distortion', 'Anillo'),
         cambios={'positionVal': '(uSpeed > 0.0 ? fract(uTime * uSpeed) : positionVal)'}),
    dict(isf='Toon', base='base26', nombre='caricatura', titulo='Caricatura',
         vel=None, vel_rango=(0.0, 4.0, 0.0), dist=('normalEdgeThreshold', 'Bordes'), firma=('qLevel', 'Niveles'),
         cambios={'qLevel': '(qLevel * (1.0 + 0.5 * sin(uTime * uSpeed * 6.2832)))'}),
    dict(isf='Duotone', base='base27', nombre='duotono', titulo='Duotono',
         vel=None, vel_rango=(0.0, 2.0, 0.0), dist=('softness', 'Suavidad'), firma=('threshold', 'Corte'),
         cambios={'threshold': '(threshold + 0.25 * sin(uTime * uSpeed * 6.2832))'}),
]

# nombres claros en la UI para los extras (regla: nada ambiguo, en espanol)
ETIQUETAS = {
    'noiseLevel': 'Ruido', 'distortion2': 'Distorsion fina', 'scroll': 'Rodar la imagen',
    'scanLineThickness': 'Grosor de las rayas', 'scanLineOffset': 'Mover las rayas', 'quantize': 'Compresion',
    'chromaSubsample': 'Color en bloques', 'dcCorrupt': 'Bloques corruptos', 'seed': 'Semilla',
    'glitch_vertical': 'Corrimiento vertical', 'randomize_size': 'Tamano al azar', 'randomize_zoom': 'Zoom al azar',
    'use_alt_image': 'Segunda imagen (= la misma)', 'balance': 'Balance rojo / azul', 'direction': 'Hacia adentro',
    'angle': 'Angulo', 'slidey': 'Corrimiento vertical', 'positionVal': 'Posicion del anillo (con Velocidad en 0)',
    'background': 'Mostrar la imagen de fondo',
}

COLORES = {'brightColor': 'Claro', 'darkColor': 'Oscuro'}    # nombre del parametro de color en la UI

ENVOLTORIO = '''
// --- envoltorio del rig (tools/isf/pack_inicial.py): Mezcla (intensidad) y Tinte (color de la paleta) ---
void main()
{
    vec4 src = texture(sTD2DInputs[0], vUV.st);
    isf_main();
    vec4 fx = fragColor;
    float l = dot(fx.rgb, vec3(0.299, 0.587, 0.114));
    fx.rgb = mix(fx.rgb, l * uTinta * 1.4, uColor);
    fragColor = TDOutputSwizzle(mix(src, fx, uMezcla));
}
'''


def cambiar(cuerpo, ident, expr):
    return re.sub(r'(?<![.\w])%s\b' % re.escape(ident), expr, cuerpo)


def armar(e):
    ruta = os.path.join(PACK_DIR, e['isf'] + '.fs')
    nombre = 'isf_' + e['nombre']
    r = I.convertir(ruta, nombre, e['base'], LICENCIA)
    meta = r['meta']
    numericos = [s for s in r['slots'] + r['extras'] if s[5] != 'Libre']
    por_nombre = {s[0]: s for s in numericos}

    cab, cuerpo = r['frag'].split('out vec4 fragColor;', 1)
    cuerpo = re.sub(r'void\s+main\s*\(\s*(void)?\s*\)', 'void isf_main()', cuerpo, count=1)
    for i in meta.get('INPUTS', []):                       # point2D: fijos en su default
        if i.get('TYPE') == 'point2D':
            d = (e.get('puntos') or {}).get(i['NAME'], i.get('DEFAULT', [0.5, 0.5]))
            cuerpo = cambiar(cuerpo, i['NAME'], 'vec2(%s, %s)' % (float(d[0]), float(d[1])))
            cab = re.sub(r'uniform vec2\s+%s;[^\n]*\n' % re.escape(i['NAME']), '', cab)
    # el envoltorio pone sus 5 slots: los uLibreN del convertidor sobran (y TD avisa "sin asignar")
    cab = re.sub(r'uniform float uLibre\d+;[^\n]*\n', '', cab)
    for ident, expr in (e.get('cambios') or {}).items():
        uni = por_nombre[ident][1] if ident in por_nombre else ident
        cuerpo = cambiar(cuerpo, uni, expr.replace(ident, uni) if uni != ident else expr)
    extra_decl = ['uniform float uMezcla;', 'uniform float uColor;', 'uniform vec3  uTinta;']
    if e['vel'] is None:
        extra_decl.append('uniform float uSpeed;')
    frag = cab.replace('// Credito:', '// Pack: tools/isf/pack_inicial.py (%s) · contrato del rig con envoltorio\n// Credito:'
                       % e['titulo'], 1) + '\n'.join(extra_decl) + '\nout vec4 fragColor;' + cuerpo.rstrip() + '\n' + ENVOLTORIO

    def slot(par, clave, etiqueta, default=None):
        s = por_nombre[clave]
        return (par, s[1], s[2], s[3], s[4] if default is None else default, etiqueta)

    if e['vel'] is None:
        mn, mx, d = e['vel_rango']
        vel = ('Speed', 'uSpeed', mn, mx, d, 'Velocidad')
    else:
        vel = slot('Speed', e['vel'][0], e['vel'][1])
    dist = slot('Distorsion', e['dist'][0], e['dist'][1], e['dist'][2] if len(e['dist']) > 2 else None)
    firma = slot('Firma', e['firma'][0], e['firma'][1])
    usados = {e['dist'][0], e['firma'][0]} | ({e['vel'][0]} if e['vel'] else set())
    five = [('Mezcla', 'uMezcla', 0.0, 1.0, 1.0, 'Mezcla'), vel, dist, ('Color', 'uColor', 0.0, 1.0, 0.0, 'Tinte'), firma]
    par = lambda n: n[:1].upper() + re.sub(r'[^A-Za-z0-9]', '', n[1:]).lower()
    extras = [(par(s[0]), s[1], s[2], s[3], s[4], ETIQUETAS.get(s[0], s[5])) for s in numericos if s[0] not in usados]
    colores = [('Tinta', 'uTinta', (0.95, 0.35, 0.55))] + [(COLORES.get(n, par(n)), n + '_rgb', rgb) for n, rgb in r['colores']]

    fila = lambda s: '        (%r, %r, %s, %s, %s, %r),' % s
    builder = '''# setup_%(base)s_%(nombre)s.py — FX "%(titulo)s" del pack ISF de Vidvox (%(archivo)s).
# Lo escribe tools/isf/pack_inicial.py (no editar aqui: cambiar PACK alla y volver a correrlo).
# Credito: %(credito)s · Licencia: %(lic)s
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)
op('/project2/%(base)s').allowCooking = True

CONFIG = dict(
    base=%(base)r,
    shader='shaders/efectos/%(nombre)s.frag',
    five_slots=[
%(five)s
    ],
    signature_extras=[
%(extras)s
    ],
    color_uniforms=[
%(colores)s
    ],
)


def run():
    tdvj_core.build_effect(**CONFIG)
    op('/project2/%(base)s').store('nombre_fijo', %(corto)r)    # nombre en la UI (si no, saldria "Isf ...")

run()
''' % dict(base=e['base'], nombre=nombre, titulo=e['titulo'], archivo=e['isf'] + '.fs', credito=r['credito'],
           lic=LICENCIA, corto=e['titulo'].split(' (')[0], five='\n'.join(fila(s) for s in five), extras='\n'.join(fila(s) for s in extras),
           colores='\n'.join('        (%r, %r, %r),' % c for c in colores))
    open(os.path.join(RAIZ, 'shaders', 'efectos', nombre + '.frag'), 'w', encoding='utf-8').write(frag)
    bpath = os.path.join(RAIZ, 'builders', 'efectos', 'setup_%s_%s.py' % (e['base'], nombre))
    open(bpath, 'w', encoding='utf-8').write(builder)
    return nombre, r['avisos']


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    if not os.path.isdir(PACK_DIR):
        print('[X] falta el pack: git clone --depth 1 https://github.com/Vidvox/ISF-Files.git _referencia/isf_vidvox')
        return 1
    for e in PACK:
        nombre, avisos = armar(e)
        print('[ok] %s %s' % (e['base'], nombre))
        for a in avisos:
            if 'point2D' not in a:
                print('     [!] ' + a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
