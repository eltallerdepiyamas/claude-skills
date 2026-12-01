#!/usr/bin/env python3
"""costo_gpu.py — pasa los ms de GPU de la PRUEBA DE HUMO al visual.json de cada paquete (Issue #24).

FUERA de TD, desde la carpeta de la plantilla, despues de correr control/prueba_humo.py en un lab:
    python visuales/costo_gpu.py "<carpeta del lab>"            (o el nombre: _CATALOGO_LAB)
    python visuales/costo_gpu.py "<carpeta del lab>" --probar   solo dice que escribiria
    python visuales/costo_gpu.py "<carpeta del lab>" --compu PC-ESCENARIO   otra llave (default: la del json)

Lee <lab>/control/prueba_humo.json (ms por base) y <lab>/builders/visuales/ (que paquete esta en cada base) y escribe
en visuales/<nombre>/visual.json -> "gpu_ms": {"<COMPU>": {"ms": GPU propio de la base, "total_ms": GPU de todo el
show con ese visual al aire, "fps": ..., "fecha": ..., "td": ...}}. "ms" es lo que usa el filtro max_ms de proyecto.json.
Si la base no tiene la medida propia, "ms" = total (se nota con "solo_total": true).
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import catalogo  # noqa: E402


def buscar_lab(x):
    if os.path.isdir(x):
        return os.path.abspath(x)
    d = RAIZ                                    # 01. FREELANCE/2026/<lab> (tambien desde un worktree) o C:/labs
    for _ in range(6):
        d = os.path.dirname(d)
        for p in (os.path.join(d, '2026', x), os.path.join('C:/labs', x)):
            if os.path.isdir(p):
                return p
    raise SystemExit('[X] no encuentro el lab %s' % x)


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    pc = None
    if '--compu' in sys.argv:
        pc = sys.argv[sys.argv.index('--compu') + 1]
        args = [a for a in args if a != pc]
    lab = buscar_lab(args[0]) if args else RAIZ
    jp = os.path.join(lab, 'control', 'prueba_humo.json')
    if not os.path.isfile(jp):
        raise SystemExit('[X] no hay %s: corre control/prueba_humo.py en el lab primero' % jp)
    datos = json.load(open(jp, encoding='utf-8'))
    pc = (pc or datos.get('compu') or catalogo.compu()).upper()
    if not datos.get('compu'):
        print('[aviso] prueba_humo.json no dice la compu (prueba vieja): uso %s' % pc)
    fecha = (datos.get('cuando') or '')[:10]
    colocadas = catalogo.bases_colocadas(lab)
    cat = catalogo.paquetes(RAIZ)
    n = 0
    for base, r in sorted((datos.get('visuales') or {}).items()):
        nombre = colocadas.get(base)
        if nombre not in cat:
            print('  %-7s %-14s (no es un paquete del catalogo: no se anota)' % (base, nombre or '?'))
            continue
        if r.get('marca') == '[X]':
            print('  %-7s %-14s [X] fallo en la prueba: no se anota' % (base, nombre))
            continue
        propio = r.get('propio_gpu_ms')
        m = dict(ms=propio if propio is not None else r.get('gpu_ms'), total_ms=r.get('gpu_ms'), fps=r.get('fps'),
                 fecha=fecha, td=datos.get('td'), lab=os.path.basename(lab))
        if propio is None:
            m['solo_total'] = True
        m = {k: v for k, v in m.items() if v is not None}
        print('  %-7s %-14s %s: %.2f ms (total %.2f · %s fps)' % (base, nombre, pc, m.get('ms', 0), m.get('total_ms', 0), m.get('fps')))
        if '--probar' in sys.argv:
            continue
        p = os.path.join(RAIZ, cat[nombre]['carpeta'], 'visual.json')
        v = json.load(open(p, encoding='utf-8'))
        v.setdefault('gpu_ms', {})[pc] = m
        with open(p, 'w', encoding='utf-8', newline='\n') as h:
            json.dump(v, h, indent=2, ensure_ascii=False)
            h.write('\n')
        n += 1
    print('[ok] %d visual.json con ms de %s%s' % (n, pc, ' (--probar: nada escrito)' if '--probar' in sys.argv else ''))


if __name__ == '__main__':
    main()
