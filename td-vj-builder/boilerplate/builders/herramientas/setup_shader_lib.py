# setup_shader_lib.py — LIBRERIA DE SHADERS en TD (Issue #17): /project2/shader_lib con un Text DAT por archivo de
# shaders/lib/ (ruido, formas, color), ligado al archivo (syncfile: editar el .glsl actualiza TD).
# Un shader la usa con:  #include </project2/shader_lib/ruido>
# (TD resuelve #include con la ruta de un DAT; tools/ci/validar_shaders.py hace lo mismo fuera de TD.)
# Idempotente. Lo corren armar.py y actualizar_boilerplate.py. Solo LEE los .glsl: nunca les asigna .text
# (un DAT con syncfile al que se le asigna .text reescribe el archivo con BOM).
import glob
import os

R = op('/project2')
C = R.op('shader_lib') or R.create(baseCOMP, 'shader_lib')
C.comment = 'Libreria de shaders (shaders/lib/*.glsl). Uso: #include </project2/shader_lib/ruido>'
C.allowCooking = True
if (C.nodeX, C.nodeY) == (0, 0):                 # en la fila del hub, despues del ultimo (show, ui_perform, td_mcp...)
    hub = [R.op(n) for n in ('show', 'ui_perform', 'td_mcp', '_respaldo') if R.op(n) is not None]
    if hub:
        C.nodeX = max(o.nodeX + o.nodeWidth for o in hub) + 60
        C.nodeY = hub[0].nodeY

hechos = []
for i, ruta in enumerate(sorted(glob.glob(project.folder + '/shaders/lib/*.glsl'))):
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    d = C.op(nombre) or C.create(textDAT, nombre)
    d.nodeX, d.nodeY = 0, -150 * i
    d.par.file = 'shaders/lib/%s.glsl' % nombre          # relativo a project.folder: sigue al show al copiarlo
    d.par.syncfile = True
    hechos.append(nombre)
print('[ok] shader_lib: %s  ·  #include </project2/shader_lib/<nombre>>' % ', '.join(hechos))
