# boilerplate_una_cam.py: deja el boilerplate con 1 camara activa (CAM 1) y regenera la UI.
# Crea Hay1..Hay6 (via setup_devices_camaras.py), apaga Hay2..Hay6, baja Int a 1 y pone la escena
# en layout_rs_camara_unica. Luego regenera setup_ui.py y los ui.py de los modulos.
# Idempotente. Uso: mcp correr_script control/boilerplate_una_cam.py
F = project.folder
E = op('/project2/base17/escena_modular')
S = op('/project2/show')

# 1 · asegurar Hay1..Hay6 (setup_devices_camaras.py los crea)
p = F + '/builders/herramientas/setup_devices_camaras.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))

# 2 · dejar activa solo CAM 1
for i in range(1, 7):
    h = getattr(S.par, 'Hay%d' % i, None)
    if h is not None:
        h.val = (i == 1)

# 3 · 1 cam en multicam y la escena en camara unica
if hasattr(E.par, 'Int'):
    E.par.Int = 1
if hasattr(E.par, 'Modoescena'):
    E.par.Modoescena = 'layout_rs_camara_unica'
if hasattr(E.par, 'Menu2'):
    E.par.Menu2 = 'CAM_1'

print('[ok] Hay1=%s · Hay2..6=%s · Int=%s · escena=%s · unica=%s' % (
    S.par.Hay1.eval(), [getattr(S.par, 'Hay%d' % i).eval() for i in range(2, 7)],
    E.par.Int.eval(), E.par.Modoescena.eval(), E.par.Menu2.eval()))

# 4 · regenerar la UI (setup_ui.py + ui.py de modulos instalados)
p = F + '/builders/herramientas/setup_ui.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))
