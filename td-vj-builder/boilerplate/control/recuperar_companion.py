# recuperar_companion.py — recupera las paginas de un Companion anterior (p. ej. v5.0: MENU, VISUALES, LOGOS,
# AJUSTES, ENSAYO...) de su base de datos y las deja en un archivo para importar, junto con SWITCHER y VVEB
# (control/gen_companion_gostream.py las agrega al final, con INICIO / SWITCHER para ir y venir).
#   Lee una COPIA de %APPDATA%/companion/<version>/db.sqlite (no toca Companion).
#   Los botones viejos pasan a usar las conexiones del Companion actual (misma osc), asi no se duplican.
#
# Uso (fuera de TD, desde la carpeta del show o del boilerplate):
#   python control/recuperar_companion.py            -> la version anterior a la mas nueva
#   python control/recuperar_companion.py v5.0       -> esa version
# Deja control/companion_recuperado.companionconfig y corre gen_companion_gostream.py sobre el ->
# control/streamdeck_xl.companionconfig (importar COMPLETO en Companion: trae todas las paginas).
import glob, gzip, json, os, shutil, sqlite3, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'companion_base_export.companionconfig')
DST = os.path.join(HERE, 'companion_recuperado.companionconfig')
RAIZ = os.path.join(os.environ.get('APPDATA', ''), 'companion')


def leer(db):
    tmp = tempfile.mkdtemp()
    for s in ('', '-wal', '-shm'):
        if os.path.exists(db + s):
            shutil.copy(db + s, os.path.join(tmp, 'db.sqlite' + s))
    c = sqlite3.connect(os.path.join(tmp, 'db.sqlite'))
    tabla = lambda t: {i: json.loads(v) for i, v in c.execute('select id, value from %s' % t)}
    out = {t: tabla(t) for t in ('pages', 'controls', 'instances', 'custom_variables')}
    c.close()
    return out


def version(d):
    return [int(x) for x in os.path.basename(d.rstrip('/\\'))[1:].split('.') if x.isdigit()]


dirs = sorted([d for d in glob.glob(os.path.join(RAIZ, 'v*')) if os.path.exists(os.path.join(d, 'db.sqlite'))], key=version)
if not dirs:
    sys.exit('No encuentro Companion en ' + RAIZ)
actual = dirs[-1]
if len(sys.argv) > 1:
    vieja = os.path.join(RAIZ, sys.argv[1])
elif len(dirs) > 1:
    vieja = dirs[-2]
else:
    sys.exit('Solo hay una version de Companion (%s): no hay paginas anteriores que recuperar' % actual)
old, new = leer(os.path.join(vieja, 'db.sqlite')), leer(os.path.join(actual, 'db.sqlite'))
print('recupero de %s -> para %s' % (os.path.basename(vieja), os.path.basename(actual)))

# conexiones: las viejas, pero con el id que ya tiene el Companion actual para el mismo modulo
nuevo_id = {}
for i, v in new['instances'].items():
    nuevo_id.setdefault(v.get('moduleId'), i)
mapa_ids = {}
instancias = {}
for i, v in old['instances'].items():
    j = nuevo_id.get(v.get('moduleId'), i)
    mapa_ids[i] = j
    instancias[j] = new['instances'].get(j, v)


def remapear(o):
    if isinstance(o, dict):
        return {k: (mapa_ids.get(v, v) if k == 'connectionId' else remapear(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [remapear(x) for x in o]
    return o


cfg = json.loads(gzip.open(BASE).read().decode('utf-8'))
paginas = {}
for k, p in sorted(old['pages'].items(), key=lambda kv: int(kv[0])):
    q = {'id': p.get('id'), 'name': p.get('name', 'PAGINA %s' % k), 'controls': {},
         'gridSize': cfg['pages']['1'].get('gridSize'), 'pageVariables': p.get('pageVariables', {})}
    for r, fila in p.get('controls', {}).items():
        for col, cid in fila.items():
            ctl = old['controls'].get(cid)
            if ctl is not None:
                q['controls'].setdefault(r, {})[col] = remapear(ctl)
    paginas[str(len(paginas) + 1)] = q
cfg['pages'] = paginas
cfg['instances'] = instancias
cfg['custom_variables'] = old['custom_variables']
cfg['surfaces'] = {}
with gzip.open(DST, 'wb') as f:
    f.write(json.dumps(cfg, separators=(',', ':')).encode('utf-8'))
print('paginas recuperadas:', ', '.join('%s %s (%d botones)' % (k, p['name'], sum(len(x) for x in p['controls'].values()))
                                        for k, p in paginas.items()))
print('conexiones:', {k: v.get('moduleId') for k, v in instancias.items()})
print('->', DST)

# SWITCHER + VVEB al final, con navegacion
subprocess.run([sys.executable, os.path.join(HERE, 'gen_companion_gostream.py'), DST], check=True)
