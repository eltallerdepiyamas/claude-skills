# instalar.py — lzx_sinte: pone el SINTE en una base de visuales libre (o rehace la que ya lo tiene).
# Escribe builders/visuales/setup_baseN_sinte.py (asi build_all.py lo rehace) y lo construye.
# Idempotente: reinstalar = actualizar; conserva los valores de las perillas.
import os, re, sys
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import importlib, rig, tdvj_core
importlib.reload(rig)

VIS = project.folder + '/builders/visuales'
BUILDER = '''# setup_base{n}_sinte.py — SINTE (modulo lzx_sinte): instrumento de sintesis de video, MIDI Mix completo.
# La logica vive en modulos/lzx_sinte/sinte.py (shader shaders/visuales/sinte.glsl). Idempotente.
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())
construir('base{n}')
'''


def _libre(n):
    b = op('/project2/base%d' % n)
    if b is None or b.customPages or b.allowCooking:
        return False
    return not any(re.match(r'setup_base%d_' % n, f) for f in os.listdir(VIS))


ya = [f for f in os.listdir(VIS) if re.match(r'setup_base\d+_sinte\.py$', f)]
if ya:
    n = int(re.match(r'setup_base(\d+)_', ya[0]).group(1))
else:
    n = next((k for k in rig.VISUAL_BASES if _libre(k)), None)
if n is None:
    print('[lzx_sinte] no hay base de visuales libre (%s-%s): libera una y reinstala' % (rig.VISUAL_BASES[0], rig.VISUAL_BASES[-1]))
else:
    ruta = '%s/setup_base%d_sinte.py' % (VIS, n)
    with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
        f.write(BUILDER.format(n=n))
    root = op(tdvj_core.ROOT)
    root.store(tdvj_core.UI_FLAG, True)          # regla de modulos: la UI la rehace modulos.py al terminar
    try:
        exec(compile(open(ruta, encoding='utf-8').read(), ruta, 'exec'),
             dict(globals(), __file__=ruta, __name__='__tdvj_builder__'))
    finally:
        root.unstore(tdvj_core.UI_FLAG)
    acomoda = project.folder + '/builders/herramientas/acomodar_pads.py'
    if os.path.isfile(acomoda):
        exec(open(acomoda, encoding='utf-8').read(), dict(globals()))
    print('[ok] lzx_sinte en base%d (builders/visuales/setup_base%d_sinte.py)' % (n, n))
