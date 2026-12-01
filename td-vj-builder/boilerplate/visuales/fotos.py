# fotos.py — toma la foto de cada visual del catalogo que esta colocado en este lab (para su thumb.jpg).
# DENTRO de TD, en un LAB armado (nunca en la plantilla):
#   exec(open(project.folder + '/visuales/fotos.py', encoding='utf-8').read())
# Reusa builders/herramientas/hoja_contacto.py: deja correr las bases unos segundos (feedback y simulaciones
# arrancan) y guarda control/hoja/baseN_b.jpg. Cuando exista control/hoja/listo.txt, fuera de TD:
#   python visuales/hoja.py "<carpeta del lab>"     -> copia las fotos a visuales/<nombre>/thumb.jpg y arma la hoja
import os
import sys

F = project.folder
if os.path.exists(F + '/ES_BOILERPLATE'):
    raise SystemExit('[alto] esto es la plantilla: toma las fotos en un lab (python control/nuevo_lab.py catalogo)')
if F + '/visuales' not in sys.path:
    sys.path.insert(0, F + '/visuales')
import catalogo

bases = sorted(int(b[4:]) for b, n in catalogo.bases_colocadas(F).items() if n in catalogo.paquetes(F))
CUADROS = globals().get('CUADROS', 150)       # ~5 s a 30 fps: el feedback ya se lleno
os.makedirs(F + '/control/hoja', exist_ok=True)
with open(F + '/control/hoja/pedido.txt', 'w') as h:
    h.write('%s | %d' % (' '.join(str(b) for b in bases), CUADROS))
print('[fotos] bases del catalogo:', bases)
p = F + '/builders/herramientas/hoja_contacto.py'
exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals()))
