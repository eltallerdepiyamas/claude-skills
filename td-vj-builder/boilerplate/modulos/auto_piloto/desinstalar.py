# auto_piloto/desinstalar.py — quita el piloto del .toe y deja la cadena como de fabrica:
#   switch2 -> level1 directo (sin piloto_b / piloto_cross), sin /project2/show/piloto,
#   sin paginas Piloto · Repertorio · Vigia, y rehace la UI (se van la pestana PILOTO y el chip AUTO).
R = op('/project2')
S = R.op('show')
sw, lv = R.op('switch2'), R.op('level1')
hecho = []

if lv is not None and sw is not None and R.op('piloto_cross') is not None:
    lv.inputConnectors[0].connect(sw)
    hecho.append('level1 <- switch2')
for n in ('piloto_cross', 'piloto_b'):
    o = R.op(n)
    if o is not None:
        o.destroy()
        hecho.append('fuera ' + n)
P = S.op('piloto')
if P is not None:
    P.destroy()
    hecho.append('fuera show/piloto')
for g in [g for g in S.customPages if g.name in ('Piloto', 'Repertorio', 'Vigia')]:
    nombre = g.name
    g.destroy()
    hecho.append('pagina ' + nombre)

p = project.folder + '/builders/herramientas/setup_ui.py'
if R.op('ui_perform') is not None:
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))
print('[ok] auto_piloto desinstalado:', ', '.join(hecho) or 'no estaba')
