# captura_ui.py — deja /project2/_cap_ui (OP Viewer TOP de la UI de perform, 1920x1080) para ver la UI
# como imagen (mcp ver_salida /project2/_cap_ui). BORRAR = True lo quita. OJO: rinde la UI entera en cada
# cuadro y tumba los FPS (de 30 a ~4): borrarlo en cuanto se tome la foto.
try:
    BORRAR
except NameError:
    BORRAR = False
R = op('/project2')
c = R.op('_cap_ui')
if BORRAR:
    if c is not None:
        c.destroy()
    print('[ok] _cap_ui borrado')
else:
    c = c or R.create(opviewerTOP, '_cap_ui')
    c.par.opviewer = '/project2/ui_perform'
    c.par.outputresolution = 'custom'
    c.par.resolutionw, c.par.resolutionh = 1920, 1080
    c.nodeX, c.nodeY = -800, 2400
    c.cook(force=True)
    print('[ok] /project2/_cap_ui listo')
