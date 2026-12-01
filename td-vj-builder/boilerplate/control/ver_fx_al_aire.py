# que FX de camara (columna FX, base18-32 -> switch23 -> master_fx) esta al aire.
R = op('/project2')
sw = R.op('switch23')
i = int(sw.par.index.eval())
ent = sw.inputs[i] if i < len(sw.inputs) else None
print('switch23 index =', i, '· entrada =', ent.path if ent is not None else None, '· de', len(sw.inputs))
for k, e in enumerate(sw.inputs):
    b = e.parent() if e.parent().name.startswith('base') else e
    print('  %2d  %-28s %s' % (k, e.path, b.fetch('nombre', '', search=False) if hasattr(b, 'fetch') else ''))
act = op('/project2/ui_perform/ui_lib').module.activo('FX')
print('FX activo segun la UI:', act.path if act is not None else None)
