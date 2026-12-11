#!/usr/bin/env python3
"""nuevo_lab.py — crea un LAB desechable para una tarea: una copia de la plantilla donde probar sin pisar a nadie.

FUERA de TD, con Python normal, desde la carpeta de la plantilla:
    python control/nuevo_lab.py ia               -> 01. FREELANCE/2026/_IA_LAB  (IA_LAB.toe)
    python control/nuevo_lab.py ia --sin-video   -> sin los videos de assets/ (164 MB menos; la CAM de stock queda negra)
    python control/nuevo_lab.py ia --local       -> D:/labs/_IA_LAB (fuera de Drive y de C: mas rapido y sin .toe cortados)

Por que (2026-12-01): tres sesiones probaban a la vez en el mismo UI_LAB: la UI se veia encimada mientras otra la
rehacia y TD crasheo con varias trabajando juntas. Un lab por tarea = cada sesion prueba sola.

Que hace: copia la plantilla (sin Backup/, renders/, exports/, VIDEOS_ARTISTA/, _referencia/, git ni la marca
ES_BOILERPLATE), el .toe numerado mas alto que este completo como <NOMBRE>_LAB.toe, y deja la huella para
control/llevar_al_lab.py (asi lo que cambie en la plantilla se lleva despues sin pisar lo que edites en el lab).
Despues: abrir el .toe y correr armar.py (o builders/herramientas/actualizar_boilerplate.py) para ponerlo al dia.
Al terminar la tarea: llevar lo bueno con `python control/llevar_al_lab.py <lab> --traer` y borrar la carpeta.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FREELANCE = os.path.dirname(RAIZ)
FUERA_DIR = {'Backup', 'renders', 'exports', 'VIDEOS_ARTISTA', '_referencia', '__pycache__', '.git', '.github'}
FUERA = {'ES_BOILERPLATE', '.git', '.gitignore', '.token'}
VIDEO = ('.mov', '.mp4', '.avi', '.mkv')


def mejor_toe():
    cands = []
    for p in glob.glob(os.path.join(RAIZ, 'BOILERPLATE.*.toe')):
        m = re.search(r'\.(\d+)\.toe$', p)
        if m and os.path.getsize(p) > 20000:
            cands.append((int(m.group(1)), p))
    if cands:
        return max(cands)[1]
    p = os.path.join(RAIZ, 'BOILERPLATE.toe')
    return p if os.path.exists(p) and os.path.getsize(p) > 20000 else None


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    nombre = re.sub(r'[^A-Za-z0-9]+', '_', args[0]).strip('_').upper()
    # local = fuera de Drive y fuera de C (pedido del usuario 2026-12-01: C es del sistema): D:/labs; sin D, C:/labs
    base = ('D:/labs' if os.path.isdir('D:/') else 'C:/labs') if '--local' in sys.argv else os.path.join(FREELANCE, '2026')
    if '--en' in sys.argv:                                   # otra carpeta (pruebas)
        base = sys.argv[sys.argv.index('--en') + 1]
        args = [a for a in args if a != base]
    lab = os.path.join(base, '_%s_LAB' % nombre)
    if os.path.exists(lab):
        raise SystemExit('[X] ya existe %s: usa otro nombre o llevale cambios con llevar_al_lab.py' % lab)
    toe = mejor_toe()
    if toe is None:
        raise SystemExit('[X] la plantilla no tiene un .toe completo (todos cortados): abre el numerado mas alto y guarda')
    sin_video = '--sin-video' in sys.argv

    n, mb = 0, 0.0
    for raiz, dirs, files in os.walk(RAIZ):
        dirs[:] = [d for d in dirs if d not in FUERA_DIR]
        rel = os.path.relpath(raiz, RAIZ)
        for f in files:
            if f in FUERA or f.endswith('.toe') or f.startswith('CrashAutoSave') or f.endswith('.pyc'):
                continue
            if sin_video and f.lower().endswith(VIDEO):
                continue
            o = os.path.join(raiz, f)
            d = os.path.join(lab, rel, f)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(o, d)
            n += 1
            mb += os.path.getsize(o) / 1e6
    destino_toe = os.path.join(lab, '%s_LAB.toe' % nombre)
    shutil.copy2(toe, destino_toe)

    # huella para llevar_al_lab.py: el lab nace igual a la plantilla
    sys.path.insert(0, os.path.dirname(__file__))
    import llevar_al_lab as ll
    archivos = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=RAIZ,
                              capture_output=True, text=True).stdout.split('\n')        # tambien lo nuevo sin commitear
    huellas = {f: ll.huella(os.path.join(RAIZ, f)) for f in archivos if f and os.path.exists(os.path.join(lab, f))}
    with open(os.path.join(lab, ll.BASE), 'w', encoding='utf-8') as h:
        json.dump(huellas, h, indent=0, sort_keys=True)

    print('[ok] lab: %s' % lab)
    print('     %d archivos (%.0f MB)%s · .toe: %s -> %s' % (n, mb, ' sin videos' if sin_video else '',
                                                            os.path.basename(toe), os.path.basename(destino_toe)))
    print('Siguiente: abrir %s en TD y correr armar.py (o actualizar_boilerplate.py) para ponerlo al dia.'
          % os.path.basename(destino_toe))
    print('Al terminar: python control/llevar_al_lab.py %s --traer   y borrar la carpeta del lab.' % os.path.basename(lab))
    return 0


if __name__ == '__main__':
    sys.exit(main())
