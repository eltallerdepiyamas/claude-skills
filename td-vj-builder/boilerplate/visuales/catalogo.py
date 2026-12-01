# catalogo.py — CATALOGO DE VISUALES de la plantilla (Issue #24): lee los paquetes visuales/<nombre>/ y escoge.
# Sin TouchDesigner: lo usan colocar.py (dentro de TD), costo_gpu.py y hoja.py (fuera de TD).
#   python visuales/catalogo.py                 lista el catalogo (nombre, tags, LED, ms en esta compu)
#   python visuales/catalogo.py --escoger       que escogeria proyecto.json -> visuales, y en que base
#
# Un paquete = una carpeta visuales/<nombre>/ con visual.json + setup.py + shader(s) (+ thumb.jpg). LEEME.md.
import json
import os
import re
import socket
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ROLES = ('intensidad', 'velocidad', 'distorsion', 'color', 'firma')
MARCA = '[catalogo] colocado desde visuales/'       # primera linea de un builder que escribio colocar.py


def compu():
    """Llave de la compu para el costo de GPU (la misma que escribe la prueba de humo)."""
    return (os.environ.get('COMPUTERNAME') or socket.gethostname() or 'compu').upper()


def paquetes(raiz=RAIZ):
    """{nombre: visual.json + 'carpeta'} de todos los paquetes de <raiz>/visuales."""
    out = {}
    d = os.path.join(raiz, 'visuales')
    if not os.path.isdir(d):
        return out
    for n in sorted(os.listdir(d)):
        j = os.path.join(d, n, 'visual.json')
        if not os.path.isfile(j):
            continue
        with open(j, encoding='utf-8') as f:
            v = json.load(f)
        v['carpeta'] = 'visuales/' + n
        v.setdefault('nombre', n)
        out[n] = v
    return out


def ms_en(v, pc=None):
    """ms de GPU de este visual en la compu pc (None si la prueba de humo no lo ha medido ahi)."""
    m = (v.get('gpu_ms') or {}).get((pc or compu()).upper())
    return m.get('ms') if isinstance(m, dict) else m


def pasa(v, filtro, pc=None):
    """True si el visual cumple el filtro {tags, mood, solo_led, max_ms}. Sin medir en esta compu: entra (con aviso)."""
    tags = [t.lower() for t in filtro.get('tags') or []]
    if tags:
        suyos = [t.lower() for t in (v.get('tags') or []) + (v.get('mood') or [])]
        if not all(any(t in s for s in suyos) for t in tags):
            return False
    if filtro.get('solo_led') and not v.get('led'):
        return False
    tope = filtro.get('max_ms')
    if tope:
        ms = ms_en(v, pc)
        if ms is not None and ms > tope:
            return False
    return True


def escoger(cfg, catalogo=None, pc=None):
    """proyecto.json -> visuales: {"lista": [nombres en orden], "filtro": {...}, "cuantos": N}.
    Devuelve (nombres en orden, avisos). Lista vacia y sin filtro = no escoger nada (la plantilla como esta)."""
    cat = paquetes() if catalogo is None else catalogo
    sec = cfg.get('visuales') or {}
    lista = [n for n in sec.get('lista') or [] if n]
    filtro = {k: v for k, v in (sec.get('filtro') or {}).items() if not k.startswith('_') and v not in (None, [], False, '', 0)}
    avisos = []
    if not lista and not filtro:
        return [], avisos
    out = []
    for n in lista:
        if n not in cat:
            avisos.append('no hay paquete "%s" en visuales/ (python visuales/catalogo.py lista los que hay)' % n)
        elif n not in out:
            out.append(n)
    if filtro:
        for n, v in cat.items():
            if n not in out and pasa(v, filtro, pc):
                out.append(n)
                if filtro.get('max_ms') and ms_en(v, pc) is None:
                    avisos.append('%s entra sin medir en %s (corre la prueba de humo y costo_gpu.py)' % (n, (pc or compu())))
    cuantos = sec.get('cuantos')
    if cuantos:
        out = out[:int(cuantos)]
    return out, avisos


def stub_de(texto):
    """Nombre del paquete si el builder lo escribio colocar.py; si no, None."""
    m = re.search(re.escape(MARCA) + r'(\w+)', texto.split('\n', 2)[0] if texto else '')
    return m.group(1) if m else None


def escribir_stub(raiz, n, nombre):
    """builders/visuales/setup_base<n>_<nombre>.py: dos lineas que corren el setup.py del paquete con BASE='base<n>'.
    El nombre del archivo es el que ve la UI (setup_ui.nombre_de_base) y el que buscan build_all y el catalogo."""
    ruta = os.path.join(raiz, 'builders', 'visuales', 'setup_base%d_%s.py' % (n, nombre))
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8', newline='\n') as h:
        h.write('# %s%s -> base%d (lo escribe visuales/colocar.py: editar el paquete, no este archivo)\n' % (MARCA, nombre, n))
        h.write("p = project.folder + '/visuales/%s/setup.py'\n" % nombre)
        h.write("exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), BASE='base%d'))\n" % n)
    return ruta


def bases_colocadas(raiz):
    """{'base1': 'pulso_neon', ...} leyendo builders/visuales/ de <raiz> (los builders que vienen de un paquete)."""
    out = {}
    d = os.path.join(raiz, 'builders', 'visuales')
    if not os.path.isdir(d):
        return out
    for f in os.listdir(d):
        m = re.match(r'setup_(base\d+)_(\w+)\.py$', f)
        if not m:
            continue
        with open(os.path.join(d, f), encoding='utf-8', errors='ignore') as h:
            n = stub_de(h.readline())
        out[m.group(1)] = n or m.group(2)        # sin marca: el nombre del archivo (si coincide con un paquete)
    return out


def _main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    cat = paquetes()
    pc = compu()
    if '--escoger' in sys.argv:
        with open(os.path.join(RAIZ, 'proyecto.json'), encoding='utf-8') as f:
            cfg = json.load(f)
        nombres, avisos = escoger(cfg, cat)
        if not nombres:
            print('proyecto.json no escoge visuales: armar.py deja los de builders/visuales como estan.')
        for i, n in enumerate(nombres, 1):
            print('  base%-3d %s' % (i, n))
        for a in avisos:
            print('  [aviso]', a)
        return
    print('%-16s %-4s %-8s %s' % ('nombre', 'LED', pc[:8] + ' ms', 'tags'))
    for n, v in cat.items():
        ms = ms_en(v, pc)
        print('%-16s %-4s %-8s %s' % (n, 'si' if v.get('led') else 'no', '-' if ms is None else '%.2f' % ms,
                                      ', '.join((v.get('tags') or []) + (v.get('mood') or []))))


if __name__ == '__main__':
    _main()
