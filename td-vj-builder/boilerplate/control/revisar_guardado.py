# revisar_guardado.py — corre la misma revision del boton GUARDAR sin guardar: repara X.toe si quedo cortado.
import os
U = op('/project2/ui_perform')
m = U.op('uimod_guardar').module
b = m.principal()
def pesos():
    return {n: os.path.getsize(m.ruta(n)) for n in (project.name, b) if n and os.path.exists(m.ruta(n))}
print('antes', pesos())
m.revisar()
print('despues', pesos(), '| iguales:', bool(b) and m.leer(b) == m.leer(project.name), '| boton:', m.texto())
