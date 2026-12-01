#!/usr/bin/env python3
"""sincronizar_skills.py — pone al dia el espejo de la plantilla en el skill td-vj-builder (repo claude-skills).

FUERA de TD, con Python normal, desde la carpeta de la plantilla:
    python control/sincronizar_skills.py            -> pull request (lo revisas y le das Merge)
    python control/sincronizar_skills.py --merge    -> pull request y merge de una vez
    python control/sincronizar_skills.py --probar   -> solo dice que cambiaria (no sube nada)

Que hace (lo mismo que se hizo a mano el 2026-12-01; el espejo se habia quedado dos semanas atras):
  1. Clona claude-skills en una carpeta temporal (no toca tu ~/claude-skills).
  2. Copia a td-vj-builder/boilerplate/ lo COMMITEADO de la plantilla (git archive HEAD: sin .toe, medios,
     secretos ni trabajo a medias sin commitear) y quita del espejo el texto que la plantilla ya no tiene.
  3. REVISION DE PRIVACIDAD: claude-skills es PUBLICO. Si encuentra correos, telefonos, llaves o temas de ntfy,
     se detiene y no sube nada.
  4. Rama + commit + pull request. Con --merge, lo mezcla. Despues, si ~/claude-skills esta limpio en main,
     le hace pull (asi Claude usa ya la version nueva); si no, avisa.
Necesita git y gh (GitHub CLI) con sesion iniciada.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REPO = 'eltallerdepiyamas/claude-skills'
ESPEJO = 'td-vj-builder/boilerplate'
TEXTO = ('.py', '.md', '.json', '.frag', '.glsl', '.txt', '.bat', '.yml', '.html', '.js', '.companionconfig')
LOCAL = os.path.join(os.path.expanduser('~'), 'claude-skills')
PRIVADO = re.compile(
    r'[A-Za-z0-9._%+-]+@(gmail|hotmail|yahoo|outlook|icloud)\.com'      # correos personales
    r'|\b\d{3}[ -]\d{3}[ -]\d{4}\b'                                    # telefonos (3-3-4 digitos)
    r'|td-show-[0-9a-f]{6,}'                                           # tema de ntfy de un show
    r'|gh[op]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}'                    # llaves de GitHub / APIs
    r'|api[_-]?key\s*[:=]\s*["\'][^"\']{8,}', re.I)
# licencias que NO permiten uso comercial (los shows son trabajo pagado; Issue #21)
# Se buscan DECLARACIONES de licencia (como las trae un shader de Shadertoy), no menciones al explicar la regla.
NO_COMERCIAL = re.compile(r'Attribution-NonCommercial|Licen[cs]e\s*:?\s*CC[- ]BY[- ]NC|Prosperity Public License'
                          r'|PolyForm[- ]Noncommercial License', re.I)
NO_REVISAR = ('control/sincronizar_skills.py',)       # describe los patrones: se detectaria a si mismo


def sh(args, cwd=None, ok=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if ok and r.returncode != 0:
        raise SystemExit('[X] fallo: %s\n%s' % (' '.join(args), (r.stderr or r.stdout).strip()[-800:]))
    return r.stdout.strip()


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')         # la consola de Windows pintaba "·" como "?"
    except Exception:
        pass
    probar, mezclar = '--probar' in sys.argv, '--merge' in sys.argv
    version = sh(['git', 'rev-parse', '--short', 'HEAD'], cwd=RAIZ)
    if sh(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=RAIZ):
        print('[i] hay cambios sin commitear en la plantilla: NO se suben (solo va lo commiteado, %s)' % version)

    tmp = tempfile.mkdtemp(prefix='skills_sync_')
    fuente = tempfile.mkdtemp(prefix='plantilla_')
    try:
        # lo COMMITEADO (no el disco: ahi puede haber trabajo a medias de otra sesion)
        tar = os.path.join(fuente, '_plantilla.tar')
        sh(['git', 'archive', '--format=tar', '-o', tar, 'HEAD'], cwd=RAIZ)
        import tarfile
        with tarfile.open(tar) as t:
            t.extractall(fuente, filter='data')
        os.remove(tar)
        archivos = sh(['git', 'ls-tree', '-r', '--name-only', 'HEAD'], cwd=RAIZ).splitlines()

        # 3. privacidad ANTES de subir nada
        hallazgos = []
        for f in archivos:
            if not f.endswith(TEXTO):
                continue
            try:
                txt = open(os.path.join(fuente, f), encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for m in PRIVADO.finditer(txt):
                hallazgos.append('%s: %s' % (f, m.group(0)[:40]))
        if hallazgos:
            print('[X] DATOS PRIVADOS en archivos versionados; claude-skills es publico, no subo nada:')
            print('\n'.join('    ' + h for h in hallazgos[:20]))
            return 1

        # licencias (Issue #21): lo NO comercial no se publica; lo dudoso se avisa
        nc, dudas = [], []
        for f in archivos:
            if not f.endswith(TEXTO) or f in NO_REVISAR:
                continue
            try:
                txt = open(os.path.join(fuente, f), encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            if NO_COMERCIAL.search(txt):
                nc.append(f)
            if 'shadertoy.com/view' in txt:
                dudas.append('%s: viene de Shadertoy (CC BY-NC-SA por default: no comercial)' % f)
            if f.endswith('modulo.json') and 'SIN LICENCIA' in txt:
                dudas.append('%s: sin licencia declarada' % f)
        if nc:
            print('[X] LICENCIA NO COMERCIAL en archivos versionados; no subo nada (ni se usa en shows pagados):')
            print('\n'.join('    ' + f for f in nc[:20]))
            return 1
        for d in dudas:
            print('[!] licencia: ' + d)

        sh(['git', 'clone', '-q', 'https://github.com/%s.git' % REPO, tmp])
        sh(['git', 'config', 'core.autocrlf', 'false'], cwd=tmp)
        rama = 'td-vj-builder-plantilla-%s' % time.strftime('%Y-%m-%d-%H%M')
        sh(['git', 'checkout', '-q', '-b', rama], cwd=tmp)
        dest = os.path.join(tmp, ESPEJO)
        # 2. copiar lo versionado
        for f in archivos:
            src = os.path.join(fuente, f)
            if not os.path.isfile(src):
                continue
            d = os.path.join(dest, f)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(src, d)
        # ... y quitar del espejo el texto que la plantilla ya no tiene (los binarios como el .toe no se tocan)
        en_espejo = sh(['git', 'ls-files'], cwd=dest).splitlines()
        sobran = [f for f in en_espejo if f.endswith(TEXTO) and f not in set(archivos)]
        for f in sobran:
            sh(['git', 'rm', '-q', '-f', f], cwd=dest)    # -f: el clon es temporal; con fines de linea distintos git lo ve "modificado"
        sh(['git', 'add', '-A', ESPEJO], cwd=tmp)
        cambios = sh(['git', 'diff', '--cached', '--name-status'], cwd=tmp).splitlines()
        reales = sh(['git', 'diff', '--cached', '--ignore-cr-at-eol', '--name-only'], cwd=tmp).splitlines()
        if not cambios:
            print('[ok] el espejo ya esta al dia (plantilla %s)' % version)
            return 0
        print('%d archivos cambian (%d con cambios de verdad; el resto solo fines de linea) · %d salen' % (
            len(cambios), len(reales), len(sobran)))
        for c in cambios[:25]:
            print('   ' + c.replace(ESPEJO + '/', ''))
        if probar:
            print('\n--probar: no se subio nada.')
            return 0
        nombre = sh(['git', 'config', 'user.name'], cwd=RAIZ)
        correo = sh(['git', 'config', 'user.email'], cwd=RAIZ)
        msg = ('td-vj-builder: plantilla al dia (%s)\n\nEspejo de boilerplate-td (main %s) con '
               'control/sincronizar_skills.py: %d archivos, %d salen.\n\nCo-Authored-By: Claude Opus 5.5 '
               '<noreply@anthropic.com>' % (time.strftime('%Y-%m-%d'), version, len(cambios), len(sobran)))
        sh(['git', '-c', 'user.name=' + nombre, '-c', 'user.email=' + correo, 'commit', '-q', '-m', msg], cwd=tmp)
        sh(['git', 'push', '-q', '-u', 'origin', rama], cwd=tmp)
        cuerpo = ('Espejo de la plantilla (`boilerplate-td` main `%s`) en `%s/`, hecho con `control/sincronizar_skills.py`.'
                  '\n\n- %d archivos cambian (%d con cambios de verdad; el resto solo fines de linea)\n- %d salen'
                  '\n- Revisado: sin correos, telefonos, llaves ni temas de ntfy. Sin `.toe` ni medios.'
                  '\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)'
                  % (version, ESPEJO, len(cambios), len(reales), len(sobran)))
        url = sh(['gh', 'pr', 'create', '--repo', REPO, '--base', 'main', '--head', rama,
                  '--title', 'td-vj-builder: plantilla al dia (%s)' % time.strftime('%Y-%m-%d'), '--body', cuerpo])
        print('[ok] pull request: ' + url)
        if not mezclar:
            print('Revisalo y dale Merge en GitHub (o corre con --merge).')
            return 0
        sh(['gh', 'pr', 'merge', url, '--merge', '--delete-branch'])
        print('[ok] merge hecho')
        # 4. la carpeta que Claude usa como skills
        if os.path.isdir(os.path.join(LOCAL, '.git')):
            rama_local = sh(['git', 'branch', '--show-current'], cwd=LOCAL)
            sucio = sh(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=LOCAL)
            if rama_local == 'main' and not sucio:
                sh(['git', 'pull', '-q', '--ff-only'], cwd=LOCAL)
                print('[ok] %s al dia: Claude ya usa la version nueva' % LOCAL)
            else:
                print('[!] %s no esta limpio en main (rama %s): no le hice pull. Revisalo antes.' % (LOCAL, rama_local))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(fuente, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
