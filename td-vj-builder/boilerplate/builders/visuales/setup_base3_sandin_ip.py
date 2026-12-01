# [catalogo] colocado desde visuales/sandin_ip -> base3 (lo escribe visuales/colocar.py: editar el paquete, no este archivo)
p = project.folder + '/visuales/sandin_ip/setup.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), BASE='base3'))
