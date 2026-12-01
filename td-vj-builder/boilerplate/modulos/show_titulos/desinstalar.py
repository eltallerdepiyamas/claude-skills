# show_titulos/desinstalar.py — quita titulos y creditos: /project1 vuelve a color_final directo, se va
# /project2/show/titulos, la pagina Titulos y el boton / panel de la UI. No borra los .txt (son del show).
p = project.folder + '/modulos/show_titulos/instalar.py'
exec(compile(open(p, encoding='utf-8').read().replace('\nQUITAR = False\n', '\nQUITAR = True\n', 1), p, 'exec'),
     dict(globals(), __file__=p))
if op('/project2/ui_perform') is not None:
    u = project.folder + '/builders/herramientas/setup_ui.py'
    exec(compile(open(u, encoding='utf-8').read(), u, 'exec'), dict(globals(), __file__=u))
