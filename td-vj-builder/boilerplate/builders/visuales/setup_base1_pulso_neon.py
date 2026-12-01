# [catalogo] colocado desde visuales/pulso_neon -> base1 (lo escribe visuales/colocar.py: editar el paquete, no este archivo)
p = project.folder + '/visuales/pulso_neon/setup.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), BASE='base1'))
