# vincular_int_a_camaras.py: al mover "Camaras en multicam" (escena_modular.Int) se prenden / apagan
# los Hay{N} del show y la UI se rehace sola, asi que CAM 2, CAM 3... aparecen (o desaparecen) en la
# columna CAMARAS sin tener que re-correr nada. Idempotente.
# El acomodo persistente: lo corre armar.py en cada show y tambien se puede correr aqui en el
# boilerplate si se agrega una camara mas.

E = op('/project2/base17/escena_modular')
S = op('/project2/show')

if E is None or S is None:
    raise SystemExit('[alto] falta /project2/base17/escena_modular o /project2/show')

# 1 - asegurar Hay1..Hay6 (los crea setup_devices_camaras.py si no estan)
for i in range(1, 7):
    if not hasattr(S.par, 'Hay%d' % i):
        import os
        p = project.folder + '/builders/herramientas/setup_devices_camaras.py'
        if os.path.exists(p):
            exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))
        break

# 2 - nivelar Hay{N} con Int ahora mismo
n = int(E.par.Int.eval())
for i in range(1, 7):
    if hasattr(S.par, 'Hay%d' % i):
        getattr(S.par, 'Hay%d' % i).val = (i <= n)

# 3 - parexecDAT que escucha Int: refleja a Hay{N} y pide rehacer la UI
w = E.op('int_a_camaras') or E.create(parameterexecuteDAT, 'int_a_camaras')
w.par.op = E.path
w.par.pars = 'Int'
w.par.valuechange = True
w.par.active = True
w.text = (
    "# Int (camaras en multicam) -> show.Hay{N} + refresh de la UI\n"
    "# lo escribe builders/herramientas/vincular_int_a_camaras.py (no editar aqui)\n"
    "def onValueChange(par, prev):\n"
    "    S = op('/project2/show')\n"
    "    if S is None:\n"
    "        return\n"
    "    try:\n"
    "        n = int(par.eval())\n"
    "    except Exception:\n"
    "        return\n"
    "    cambio = False\n"
    "    for i in range(1, 7):\n"
    "        p = getattr(S.par, 'Hay%d' % i, None)\n"
    "        if p is None:\n"
    "            continue\n"
    "        nuevo = (i <= n)\n"
    "        if bool(p.eval()) != nuevo:\n"
    "            p.val = nuevo\n"
    "            cambio = True\n"
    "    if cambio:\n"
    "        try:\n"
    "            import tdvj_core\n"
    "            tdvj_core.refresh_ui()\n"
    "        except Exception:\n"
    "            import traceback; traceback.print_exc()\n"
    "    return\n"
)
w.nodeX, w.nodeY = -420, -40

activos = [i for i in range(1, 7) if hasattr(S.par, 'Hay%d' % i) and getattr(S.par, 'Hay%d' % i).eval()]
print('[ok] int_a_camaras instalado | Int=%d -> cams activas %s' % (n, activos))
