# setup_fxg_preview.py — preview con COLOR aplicado del FX seleccionado en la pestana FX GLOBALES.
# Problema: el visualizador grande arriba muestra siempre /project1/ndiout1 (= lo que esta al aire con color).
# Si un FX esta APAGADO, ahi NO se ve. Y el thumbnail chico de la cadena muestra crudo (sin color_final).
# Solucion: duplicar el color_final en un nodo /project1/preview_fxg que recibe el cuadro del FX seleccionado,
# para poder PREVIAR ese FX ya con la paleta/color del show, incluso si no esta al aire.
# Idempotente. Lo llama setup_ui.py despues de ui_fx_globales.
P1 = op('/project1')
CF = P1.op('color_final')
assert CF is not None, 'falta /project1/color_final'

# 1. select dinamico: lee el cuadro del FX seleccionado (uimod_fxglobales.cuadro(sel()))
src = P1.op('preview_fxg_src') or P1.create(selectTOP, 'preview_fxg_src')
src.nodeX, src.nodeY = CF.nodeX - 260, CF.nodeY + 200
src.par.top.expr = (
    "op(op('/project2/ui_perform/uimod_fxglobales').module.cuadro("
    "op('/project2/ui_perform/uimod_fxglobales').module.sel()))"
    " if op('/project2/ui_perform/uimod_fxglobales') is not None else op('/project1/select2')"
)

# 2. glslTOP que reusa el pixel shader de color_final (mismo look, cualquier cambio en el shader se propaga)
prev = P1.op('preview_fxg') or P1.create(glslTOP, 'preview_fxg')
prev.nodeX, prev.nodeY = CF.nodeX, CF.nodeY + 200
prev.par.pixeldat = CF.par.pixeldat.eval()
# copiar la resolucion y el formato del color_final (mismas dimensiones que lo que va al aire)
for pn in ('outputresolution', 'resolution1', 'resolution2', 'format', 'rgbatype'):
    p = getattr(CF.par, pn, None)
    if p is not None and hasattr(prev.par, pn):
        try:
            if p.mode == ParMode.EXPRESSION:
                getattr(prev.par, pn).expr = p.expr
            else:
                getattr(prev.par, pn).val = p.eval()
        except Exception:
            pass
# Vectors: copiar los uniforms con nombre (vecNname / vecNvaluex/y/z/w) del color_final.
# En color_final solo hay vec0 (uMaster = /project2/show.Master), pero esto es generico.
for i in range(24):
    nm = getattr(CF.par, 'vec%dname' % i, None)
    if nm is None or not nm.eval():
        continue
    getattr(prev.par, 'vec%dname' % i).val = nm.eval()
    for ax in ('x', 'y', 'z', 'w'):
        src_ax = getattr(CF.par, 'vec%dvalue%s' % (i, ax), None)
        dst_ax = getattr(prev.par, 'vec%dvalue%s' % (i, ax), None)
        if src_ax is None or dst_ax is None:
            continue
        try:
            if src_ax.mode == ParMode.EXPRESSION and src_ax.expr:
                dst_ax.expr = src_ax.expr
            else:
                dst_ax.val = src_ax.eval()
        except Exception:
            pass

prev.inputConnectors[0].connect(src)

# 3. decir al visualizador grande que cuando esta en la pestana FX GLOBALES muestre preview_fxg,
#    si no, el ndiout1 de siempre. prev_show vive en /project2/ui_perform.
up = op('/project2/ui_perform/prev_show')
if up is not None:
    up.par.top.expr = (
        "op('/project1/preview_fxg') if parent().fetch('tab_show', 'hub') == 'fxg'"
        " else op('/project1/ndiout1')"
    )
    print('[ok] preview_fxg: visualizador grande pasa al FX seleccionado (con color) en pestana FX GLOBALES')
else:
    print('[aviso] /project2/ui_perform/prev_show no existe (ui_perform aun no se armo)')
