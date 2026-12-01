# colocar.py — pone en base1, base2, ... los visuales que escoge proyecto.json -> "visuales" (Issue #24).
# DENTRO de TD, como paso de armar.py ANTES de build_all.py (armar lo corre solo). A mano en un lab:
#   exec(open(project.folder + '/visuales/colocar.py', encoding='utf-8').read())
# Fuera de TD, para ver que haria: python visuales/catalogo.py --escoger
#
# Que hace:
#   - proyecto.json no dice nada (lista vacia y sin filtro) -> no toca nada: el show sale igual que la plantilla.
#   - si escoge: borra los builders que colocar.py escribio antes (llevan la MARCA en la primera linea), escribe
#     builders/visuales/setup_baseN_<nombre>.py (dos lineas que corren visuales/<nombre>/setup.py con BASE='baseN')
#     y vacia las bases que quedaron sin visual (vaciar_bases.py). build_all.py los construye despues.
#   - un builder escrito a mano (sin la marca) se respeta: su base no se usa.
import importlib
import json
import os
import re
import sys

F = project.folder
if F + '/visuales' not in sys.path:
    sys.path.insert(0, F + '/visuales')
import catalogo
importlib.reload(catalogo)
if F + '/_lib' not in sys.path:
    sys.path.insert(0, F + '/_lib')
import rig

DIR = F + '/builders/visuales'
cfg = json.load(open(F + '/proyecto.json', encoding='utf-8'))
nombres, avisos = catalogo.escoger(cfg)
for a in avisos:
    print('  [aviso] visuales:', a)
if not nombres:
    print('  [ok] proyecto.json no escoge visuales: se quedan los de builders/visuales')
else:
    antes = {}
    for f in os.listdir(DIR):
        m = re.match(r'setup_base(\d+)_\w+\.py$', f)
        if m:
            antes[f] = (int(m.group(1)), catalogo.stub_de(open(os.path.join(DIR, f), encoding='utf-8').readline()))
    a_mano = {n for n, paq in antes.values() if paq is None}
    viejas = {n for n, paq in antes.values() if paq is not None}
    for f, (n, paq) in antes.items():
        if paq is not None:
            os.remove(os.path.join(DIR, f))
    libres = [n for n in rig.VISUAL_BASES if n not in a_mano]
    if len(nombres) > len(libres):
        print('  [aviso] visuales: %d escogidos y solo %d bases libres; quedan fuera: %s'
              % (len(nombres), len(libres), ', '.join(nombres[len(libres):])))
    puestas = set()
    for n, nombre in zip(libres, nombres):
        catalogo.escribir_stub(F, n, nombre)
        puestas.add(n)
        print('  [ok] base%d <- %s' % (n, nombre))
    sobran = sorted(viejas - puestas - a_mano)      # una base con builder a mano nunca se vacia
    if sobran:
        p = F + '/builders/herramientas/vaciar_bases.py'
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), BASES=sobran))
