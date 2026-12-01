#!/usr/bin/env python3
"""marcar_show.py — deja anotado CON QUE VERSION de la plantilla salio un show (Issue #14).

FUERA de TD, desde la carpeta de la plantilla, justo despues de copiarla para un show:
    python control/marcar_show.py "28. ALONG"            (se busca en 01. FREELANCE/2026/ o la ruta completa)
    python control/marcar_show.py "28. ALONG" --probar   (solo dice que haria)
    python control/marcar_show.py "28. ALONG" --sin-tag  (sin etiqueta en GitHub)

Que hace:
  1. Escribe en el show `PLANTILLA_ORIGEN.json` (commit, fecha, repo, si habia cambios sin commitear) y
     `_lib/BOILERPLATE_VERSION` (antes decia "sin-git").
  2. Etiqueta ese commit en el repo de la plantilla: `show/<nombre>-<aaaa-mm>` (y la sube a GitHub).
Asi, si algo truena en ese show: `git show show/along-2026-12` dice con que plantilla salio, y
`git diff show/along-2026-12 main` que cambio desde entonces.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FREELANCE = os.path.dirname(RAIZ)
REPO = 'eltallerdepiyamas/boilerplate-td'


def git(*a, ok=True):
    r = subprocess.run(['git'] + list(a), cwd=RAIZ, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if ok and r.returncode != 0:
        raise SystemExit('[X] git %s: %s' % (' '.join(a), r.stderr.strip()[-300:]))
    return r.stdout.strip()


def slug(nombre):
    s = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^\d+\.\s*', '', s)                      # "28. ALONG" -> "along"
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'show'


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    probar, sin_tag = '--probar' in sys.argv, '--sin-tag' in sys.argv
    show = args[0] if os.path.isdir(args[0]) else os.path.join(FREELANCE, '2026', args[0])
    show = os.path.abspath(show)
    if not os.path.isdir(show) or show == RAIZ:
        raise SystemExit('[X] no encuentro el show "%s" (ruta completa o nombre en 01. FREELANCE/2026/)' % args[0])
    if os.path.exists(os.path.join(show, 'ES_BOILERPLATE')):
        print('[!] el show todavia tiene ES_BOILERPLATE (armar.py no corre asi): borrala al terminar de copiar')

    commit = git('rev-parse', 'HEAD')
    sucios = [l[3:] for l in git('status', '--porcelain', '--untracked-files=no').splitlines()]
    hoy = datetime.date.today()
    etiqueta = 'show/%s-%s' % (slug(os.path.basename(show)), hoy.strftime('%Y-%m'))
    origen = {'repo': REPO, 'commit': commit, 'commit_corto': commit[:7], 'fecha': hoy.isoformat(),
              'mensaje': git('log', '-1', '--format=%s'), 'etiqueta': None if sin_tag else etiqueta,
              'cambios_sin_commitear': sucios}
    print('show: %s' % show)
    print('plantilla: %s (%s) · %s' % (commit[:7], origen['mensaje'][:70], hoy))
    if sucios:
        print('[!] la plantilla tenia %d archivos sin commitear al copiar: quedan anotados (no estan en el commit)' % len(sucios))
    if probar:
        print('--probar: escribiria PLANTILLA_ORIGEN.json y _lib/BOILERPLATE_VERSION%s' % ('' if sin_tag else ' y la etiqueta ' + etiqueta))
        return 0

    with open(os.path.join(show, 'PLANTILLA_ORIGEN.json'), 'w', encoding='utf-8') as f:
        json.dump(origen, f, indent=2, ensure_ascii=False)
    if os.path.isdir(os.path.join(show, '_lib')):
        with open(os.path.join(show, '_lib', 'BOILERPLATE_VERSION'), 'w', encoding='utf-8') as f:
            f.write('%s %s %s\n' % (commit[:7], hoy.isoformat(), REPO))
    print('[ok] PLANTILLA_ORIGEN.json escrito')
    if not sin_tag:
        if git('tag', '-l', etiqueta):
            print('[i] la etiqueta %s ya existe (no se mueve)' % etiqueta)
        else:
            git('tag', '-a', etiqueta, '-m', 'Show %s salio de esta version de la plantilla' % os.path.basename(show))
            r = subprocess.run(['git', 'push', '-q', 'origin', etiqueta], cwd=RAIZ, capture_output=True, text=True)
            print('[ok] etiqueta %s%s' % (etiqueta, '' if r.returncode == 0 else ' (local; no se pudo subir: %s)' % r.stderr.strip()[-120:]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
