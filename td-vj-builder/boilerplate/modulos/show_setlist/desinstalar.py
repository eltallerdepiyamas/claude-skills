# show_setlist/desinstalar.py — quita el setlist del .toe (nodos, pagina Setlist, barra y panel de la UI).
# No borra control/setlist.txt (es del show).
S = op('/project2/show')
for n in ('setlist', 'setlist_txt', 'setlist_lib', 'setlist_exec', 'setlist_cambio'):
    o = S.op(n)
    if o is not None:
        o.destroy()
for g in [g for g in S.customPages if g.name == 'Setlist']:
    g.destroy()
U = op('/project2/ui_perform')
if U is not None:
    p = project.folder + '/builders/herramientas/setup_ui.py'
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))
print('[ok] show_setlist desinstalado')
