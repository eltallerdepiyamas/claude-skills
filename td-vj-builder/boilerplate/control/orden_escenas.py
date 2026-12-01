# orden_escenas.py — reacomoda el menu de escenas (Modoescena) y blend_switch con la regla de escena_registro:
# SINGLE CAM primero (9-1 = CAMARA UNICA), MULTIVIEW despues (9-2). Conserva la escena al aire por nombre.
# Despues: setup_ui.py (thumbs en su pad) y regenerar Companion si el show lo usa.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import tdvj_core, escena_registro
importlib.reload(tdvj_core)
importlib.reload(escena_registro)
n = escena_registro.sincronizar()
print('[ok] escenas en orden:', ' · '.join('9-%d %s' % (i + 1, x) for i, x in enumerate(n)))
