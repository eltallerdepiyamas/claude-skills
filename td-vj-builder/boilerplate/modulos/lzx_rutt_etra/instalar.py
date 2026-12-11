# instalar.py — lzx_rutt_etra: pone el RUTT/ETRA en una base de visuales libre (o rehace la que ya lo tiene).
# Escribe builders/visuales/setup_baseN_rutt_etra.py (asi build_all.py lo rehace) y lo construye.
# Idempotente: reinstalar = actualizar; conserva los valores de las perillas.
import os, re, sys
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import importlib, rig, tdvj_core
importlib.reload(rig)

VIS = project.folder + '/builders/visuales'
# rutt_vert.glsl usa #include </project2/shader_lib/ruido>: en un .toe sin poner al dia (sin armar.py /
# actualizar_boilerplate.py) la libreria no existe y el material no compila (2026-12-10, SINTES_LAB)
if op('/project2/shader_lib') is None:
    exec(open(project.folder + '/builders/herramientas/setup_shader_lib.py', encoding='utf-8').read(), dict(globals()))
BUILDER = '''# setup_base{n}_rutt_etra.py — RUTT/ETRA (modulo lzx_rutt_etra): scan processor, MIDI Mix completo.
# La logica vive en modulos/lzx_rutt_etra/rutt.py (usa el motor de instrumento de modulos/lzx_sinte). Idempotente.
exec(open(project.folder + '/modulos/lzx_rutt_etra/rutt.py', encoding='utf-8').read())
construir('base{n}')
'''


def _libre(n):
    b = op('/project2/base%d' % n)
    if b is None or b.customPages or b.allowCooking:
        return False
    return not any(re.match(r'setup_base%d_' % n, f) for f in os.listdir(VIS))


ya = [f for f in os.listdir(VIS) if re.match(r'setup_base\d+_rutt_etra\.py$', f)]
if ya:
    n = int(re.match(r'setup_base(\d+)_', ya[0]).group(1))
else:
    n = next((k for k in rig.VISUAL_BASES if _libre(k)), None)
if n is None:
    print('[lzx_rutt_etra] no hay base de visuales libre (%s-%s): libera una y reinstala' % (rig.VISUAL_BASES[0], rig.VISUAL_BASES[-1]))
else:
    ruta = '%s/setup_base%d_rutt_etra.py' % (VIS, n)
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
    print('[ok] lzx_rutt_etra en base%d (builders/visuales/setup_base%d_rutt_etra.py)' % (n, n))
