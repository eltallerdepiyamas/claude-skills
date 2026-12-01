# auto_piloto — instala el piloto automatico + vigia de video (builders/herramientas/setup_piloto.py).
# La pestana PILOTO y el chip AUTO los pone setup_ui.py cuando existe show.Pilotoauto.
p = project.folder + '/builders/herramientas/setup_piloto.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p))
# la UI (pestana PILOTO, chip AUTO) la rehace modulos.py al terminar de instalar (directo, no diferido)
