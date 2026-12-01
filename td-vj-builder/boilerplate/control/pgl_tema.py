# pgl_tema.py — cambia el tema de los paneles de parametros: plano -> google -> apple -> clasico -> plano ... (o FIJO).
# Fijo: poner FIJO = 'plano' | 'google' | 'apple' | 'clasico'. La eleccion se guarda en /project2/show.
FIJO = None          # o 'clasico' (el de TD, default de la plantilla) | 'plano' (look de VJ) | 'google' | 'apple'
S = op('/project2/show')
actual = S.fetch('ui_tema_paneles', 'plano', search=False)
TEMA_LAB = FIJO or {'plano': 'google', 'google': 'apple', 'apple': 'clasico', 'clasico': 'plano'}.get(actual, 'plano')
p = project.folder + '/builders/herramientas/ui_panel_gl.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p, TEMA=TEMA_LAB))
print('[ok] paneles:', TEMA_LAB)
