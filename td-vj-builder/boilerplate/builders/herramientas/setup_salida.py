# setup_salida.py — por donde sale el show: NDI, Spout o los dos. Hub /project2/show, pagina "Salida".
#   Salidatipo    Apagada · NDI · Spout · NDI + Spout (default Apagada; proyecto.json -> "salida_red" al armar)
#   Salidanombre  nombre con el que se anuncia (el mismo para NDI y Spout)
#   /project1/spoutout1 toma lo mismo que ndiout1 (test_switch: show o patron de Pantallas).
#   NDI sigue obedeciendo tambien a show.Ndi (pagina Pantallas, boton NDI del Stream Deck).
#   Solo cocina la salida elegida. MODO SHOW bloquea la pagina (setup_modo_show.py).
# Idempotente. armar.py lo corre despues de setup_test_pantallas.py.
S = op('/project2/show')
P1 = op('/project1')
nd = P1.op('ndiout1')
if S is None or nd is None:
    raise SystemExit('[alto] falta /project2/show o /project1/ndiout1')

pg = next((g for g in S.customPages if g.name == 'Salida'), None) or S.appendCustomPage('Salida')
if not hasattr(S.par, 'Hsalida'):
    pg.appendHeader('Hsalida', label='NDI / SPOUT')
S.par.Hsalida.label = 'NDI / SPOUT'     # "SALIDA" en la UI es la pantalla (pestana SALIDA); esto es el envio por red / GPU
if not hasattr(S.par, 'Salidatipo'):
    pg.appendMenu('Salidatipo', label='Sale por')
    S.par.Salidatipo = 'apagada'
# APAGADA (2026-11-30): sin NDI ni Spout no se manda nada (ndiout1 / spoutout1 inactivos = no gastan GPU ni red).
# Es el default de un show nuevo: se prende solo si se va a usar (proyecto.json -> "salida_red").
_antes = S.par.Salidatipo.eval()        # TD guarda la POSICION del menu: al agregar 'apagada' hay que regresar el valor
S.par.Salidatipo.menuNames = ['apagada', 'ndi', 'spout', 'ambos']
S.par.Salidatipo.menuLabels = ['Apagada (no se manda)', 'NDI', 'Spout', 'NDI + Spout']
if _antes in ('apagada', 'ndi', 'spout', 'ambos'):
    S.par.Salidatipo = _antes          # un show que ya mandaba NDI lo sigue mandando
S.par.Salidatipo.default = 'apagada'
_red = None
try:
    import json as _json
    _red = _json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('salida_red')
except Exception:
    pass
if __name__ == '__armar__' and _red in ('apagada', 'ndi', 'spout', 'ambos'):
    S.par.Salidatipo = _red              # solo al armar el show; despues manda lo que se elija en la UI
if not hasattr(S.par, 'Salidanombre'):
    pg.appendStr('Salidanombre', label='Nombre de la salida')
    S.par.Salidanombre = nd.par.name.eval() or 'TouchDesigner'
    S.par.Salidanombre.default = S.par.Salidanombre.eval()
pg.sort('Hsalida', 'Salidatipo', 'Salidanombre')

# Spout: misma imagen que NDI
sp = P1.op('spoutout1') or P1.create(syphonspoutoutTOP, 'spoutout1')
src = nd.inputs[0] if nd.inputs else P1.op('color_final')
sp.inputConnectors[0].connect(src)
sp.nodeX, sp.nodeY = nd.nodeX, nd.nodeY - 160
sp.comment = 'Spout del show · hub -> Salida · builders/herramientas/setup_salida.py'
sp.par.active.expr = "op('/project2/show').par.Salidatipo.eval() in ('spout', 'ambos')"
nom = getattr(sp.par, 'sendername', None) or getattr(sp.par, 'name', None)
if nom is not None:
    nom.expr = "op('/project2/show').par.Salidanombre.eval()"

nd.par.active.expr = ("op('/project2/show').par.Salidatipo.eval() in ('ndi', 'ambos') "
                      "and op('/project2/show').par.Ndi.eval()") if hasattr(S.par, 'Ndi') else \
                     "op('/project2/show').par.Salidatipo.eval() in ('ndi', 'ambos')"
nd.par.name.expr = "op('/project2/show').par.Salidanombre.eval()"

print('[ok] salida: %s · nombre %r · NDI %s · Spout %s' % (
    S.par.Salidatipo.eval(), S.par.Salidanombre.eval(), nd.par.active.eval(), sp.par.active.eval()))
