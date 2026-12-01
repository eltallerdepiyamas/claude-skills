# recargar_piloto_lib.py - pone el texto de builders/herramientas/piloto_lib.py en /project2/show/piloto/piloto_lib
# sin tocar ajustes ni el estado del piloto (setup_piloto.py hace lo mismo y mas). Borra el cache de BANCOS
# para que se vuelva a leer con el codigo nuevo.
P = op('/project2/show/piloto')
lib = P.op('piloto_lib')
lib.text = open(project.folder + '/builders/herramientas/piloto_lib.py', encoding='utf-8').read().lstrip('﻿')
for k in ('bancos_cache', 'logos_cache'):
    P.unstore(k)
b = lib.module.bancos()
print('[ok] piloto_lib recargado · chip_tinta:', hasattr(lib.module, 'chip_tinta'),
      '· pads en BANCOS:', len(b), '· canales de logo:', P.fetch('logos_cache', None, search=False))
