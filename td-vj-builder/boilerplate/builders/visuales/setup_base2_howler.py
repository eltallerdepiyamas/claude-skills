# [catalogo] colocado desde visuales/howler -> base2 (lo escribe visuales/colocar.py: editar el paquete, no este archivo)
p = project.folder + '/visuales/howler/setup.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), BASE='base2'))
