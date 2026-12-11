#!/usr/bin/env python3
"""llevar_al_lab.py — lleva los cambios de la PLANTILLA a un LAB (y de regreso) sin pisar trabajo ajeno.

FUERA de TD, con Python normal, desde la carpeta de la plantilla:
    python control/llevar_al_lab.py _UI_LAB              plantilla -> lab (lo seguro; avisa los choques)
    python control/llevar_al_lab.py _UI_LAB --probar     solo dice que haria
    python control/llevar_al_lab.py _UI_LAB --traer      lab -> plantilla (lo que se cambio y probo en el lab)
    python control/llevar_al_lab.py _UI_LAB --forzar control/x.py   copia ESE archivo aunque choque
El lab se busca por nombre en 01. FREELANCE/2026/, D:/labs y C:/labs (o se da la ruta completa).

Como decide (2026-12-01: hoy se copiaron ~30 archivos a mano, comparando antes para no pisar otra sesion):
  - Guarda en el lab `.lab_base.json` = como estaba cada archivo la ultima vez que se sincronizo (huella).
  - Archivo igual en los dos: nada.        · Solo existe en la plantilla: se copia.
  - El lab NO lo toco desde la ultima vez (o es igual a lo commiteado): se copia (llevar).
  - El lab SI lo cambio y la plantilla tambien: CHOQUE -> no se toca, se lista (revisar a mano o --forzar).
  - Con --traer: al reves; se traen los que cambio el lab y la plantilla no.
Solo archivos de la plantilla que git conoce (versionados o nuevos sin ignorar): nunca .toe, medios ni secretos.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FREELANCE = os.path.dirname(RAIZ)
BASE = '.lab_base.json'


def huella(ruta):
    try:
        with open(ruta, 'rb') as f:
            return hashlib.sha1(f.read().replace(b'\r\n', b'\n')).hexdigest()   # CRLF / LF no cuenta como cambio
    except OSError:
        return None


def git(*args):
    return subprocess.run(['git'] + list(args), cwd=RAIZ, capture_output=True, text=True,
                          encoding='utf-8', errors='replace').stdout


def encontrar_lab(nombre):
    for c in (nombre, os.path.join(FREELANCE, '2026', nombre), os.path.join('D:/labs', nombre), os.path.join('C:/labs', nombre)):
        if os.path.isdir(c) and os.path.abspath(c) != RAIZ:
            return os.path.abspath(c)
    raise SystemExit('[X] no encuentro el lab "%s" (2026/, D:/labs o C:/labs, o la ruta completa)' % nombre)


NUNCA = ('ES_BOILERPLATE', '.gitignore', BASE)      # marca de la plantilla y cosas de git: no van a un lab
NUNCA_DIR = ('.github/', '_referencia/')          # lo mismo que deja fuera nuevo_lab.py


def huella_commiteada(f):
    r = subprocess.run(['git', 'show', 'HEAD:' + f], cwd=RAIZ, capture_output=True)
    return hashlib.sha1(r.stdout.replace(b'\r\n', b'\n')).hexdigest() if r.returncode == 0 else None


def es_version_vieja(f, h):
    """El archivo del lab es igual a ALGUNA version que tuvo la plantilla en git: esta viejo, no editado."""
    commits = subprocess.run(['git', 'rev-list', 'HEAD', '--', f], cwd=RAIZ, capture_output=True, text=True).stdout.split()
    for c in commits[:60]:
        r = subprocess.run(['git', 'show', '%s:%s' % (c, f)], cwd=RAIZ, capture_output=True)
        if r.returncode == 0 and hashlib.sha1(r.stdout.replace(b'\r\n', b'\n')).hexdigest() == h:
            return True
    return False


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    probar, traer = '--probar' in sys.argv, '--traer' in sys.argv
    forzar = set()
    if '--forzar' in sys.argv:
        forzar = {a.replace('\\', '/') for a in sys.argv[sys.argv.index('--forzar') + 1:] if not a.startswith('--')}
        args = args[:1]
    lab = encontrar_lab(args[0])
    archivos = sorted(f for f in set((git('ls-files') + git('ls-files', '--others', '--exclude-standard')).split('\n'))
                      if f and os.path.basename(f) not in NUNCA and not f.startswith(NUNCA_DIR))
    try:
        base = json.load(open(os.path.join(lab, BASE), encoding='utf-8'))
    except (OSError, ValueError):
        base = {}

    copiar, choques, iguales = [], [], 0
    for f in archivos:
        p, l = os.path.join(RAIZ, f), os.path.join(lab, f)
        hp, hl, hb = huella(p), huella(l), base.get(f)
        if hp is None:
            continue
        if hp == hl:
            iguales += 1
            base[f] = hp
            continue
        if traer:
            # lab -> plantilla: el lab lo cambio (vs base) y la plantilla sigue como en la base
            if hl is None:
                continue
            ref = hb or huella_commiteada(f)
            if f in forzar or (hl != ref and hp == ref):
                copiar.append((f, l, p))
            elif hl != ref and hp != ref:
                choques.append(f)
            continue
        if hl is None:
            copiar.append((f, p, l))                              # nuevo en la plantilla
            continue
        ref = hb or huella_commiteada(f)                          # como estaba el lab "sin tocar"
        if f in forzar or hl == ref or (hb is None and es_version_vieja(f, hl)):
            copiar.append((f, p, l))                              # el lab no lo edito: solo esta atrasado
        else:
            choques.append(f)

    accion = 'TRAER (lab -> plantilla)' if traer else 'LLEVAR (plantilla -> lab)'
    print('%s · lab: %s' % (accion, lab))
    print('%d iguales · %d por copiar · %d choques' % (iguales, len(copiar), len(choques)))
    for f, _o, _d in copiar:
        print('   ->  ' + f)
    for f in choques:
        print('   !!  %s  (los dos cambiaron: revisar a mano, o --forzar %s)' % (f, f))
    if probar:
        print('\n--probar: no se copio nada.')
        return 0
    for f, o, d in copiar:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(o, d)
        base[f] = huella(o)
    with open(os.path.join(lab, BASE), 'w', encoding='utf-8') as h:
        json.dump(base, h, indent=0, sort_keys=True)
    print('[ok] %d copiados%s' % (len(copiar), ' · revisa los choques' if choques else ''))
    if copiar and not traer:
        print('En TD: volver a correr lo que use esos archivos (instalar.py del modulo, builder o setup_ui.py).')
    return 1 if choques else 0


if __name__ == '__main__':
    sys.exit(main())
