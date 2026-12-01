# log del compilador de un GLSL TOP (por un Info DAT temporal) y sus entradas.
RUTA = '/project2/ui_perform/pgl_visual_glsl'
g = op(RUTA)
print('entradas:', [o.name for o in g.inputs])
p = g.parent()
i = p.op('_glsl_info') or p.create(infoDAT, '_glsl_info')
i.par.op = g
i.cook(force=True)
print(i.text[:3000])
i.destroy()
