# preshow_check.py — PRE-SHOW CHECK: todas las revisiones de un jalon, con semaforo. SOLO LEE (no cambia la salida).
#   Textport / MCP:  exec(open(project.folder + '/control/preshow_check.py', encoding='utf-8').read())
#   Resultado: lista en el Textport, control/preshow_reporte.txt y op('/project2').fetch('preshow_check')
#   (para la UI: {'cuando', 'resumen', 'nivel', 'items': [(nivel, titulo, detalle), ...]}).
#   Niveles: ok (verde) · ojo (ambar: revisar, no detiene el show) · mal (rojo: arreglar antes de abrir puertas).
# Junta lo que ya existe: revisar_guardado, prueba_preshow (en frio), revisar_audio, auditar_resolucion,
# mas MIDI, salida, energia y disco. La prueba de rendimiento escena por escena sigue en prueba_preshow.py
# (esa SI cambia lo que sale; no va aqui).
import contextlib
import io
import os
import re
import shutil
import sys
import time

CARPETA = project.folder.replace('\\', '/')
HERR = CARPETA + '/builders/herramientas/'
R2 = op('/project2')
SHOW = op('/project2/show')
ITEMS = []


def poner(nivel, titulo, detalle=''):
    ITEMS.append((nivel, titulo, detalle))


def correr(ruta, extra=None):
    """Corre un script del rig y regresa lo que imprimio (y su espacio de nombres)."""
    g = dict(globals())
    g.update(extra or {})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(open(ruta, encoding='utf-8').read(), ruta, 'exec'), g)
    return buf.getvalue(), g


def seguro(nombre):
    """Decorador: si una revision truena, sale en ambar con el error y las demas siguen."""
    def dec(f):
        def env():
            try:
                f()
            except Exception as e:
                poner('ojo', nombre, 'no se pudo revisar: %s' % repr(e)[:160])
        return env
    return dec


# ── 1. GUARDADO ───────────────────────────────────────────────────────────────────────────
@seguro('GUARDADO')
def guardado():
    n = project.name
    actual = CARPETA + '/' + n
    if not os.path.exists(actual):
        poner('mal', 'GUARDADO', 'el proyecto abierto (%s) no esta en disco: guarda ya' % n)
        return
    t = os.path.getsize(actual)
    base = re.sub(r'\.\d+(\.toe)$', r'\1', n, flags=re.I)
    detalle = '%s (%.0f KB)' % (n, t / 1024)
    if t < 20000:
        poner('mal', 'GUARDADO', detalle + ' esta CORTADO: no cierres TD y guarda otra vez')
        return
    if base != n and os.path.exists(CARPETA + '/' + base):
        p = os.path.getsize(CARPETA + '/' + base)
        if p != t:
            poner('mal' if p < t else 'ojo', 'GUARDADO',
                  '%s pesa %.0f KB y %s %.0f KB: %s' % (base, p / 1024, n, t / 1024,
                  'CORTADO, toca GUARDAR (lo repara) o abre el numerado' if p < t else 'son distintos, abre el numerado mas alto'))
            return
    hace = (time.time() - os.path.getmtime(actual)) / 60
    poner('ojo' if hace > 120 else 'ok', 'GUARDADO', detalle + ' · guardado hace %s' %
          ('%d min' % hace if hace < 120 else '%.1f h' % (hace / 60)))


# ── 2. PROYECTO EN FRIO (prueba_preshow.revisar) ─────────────────────────────────────────
REGLAS = [  # (empieza con, nivel si cuenta > 0, titulo)
    ('ERRORES', 'mal', 'ERRORES EN NODOS'),
    ('AVISOS', 'ojo', 'AVISOS EN NODOS'),
    ('ARCHIVOS QUE FALTAN', 'mal', 'ARCHIVOS QUE FALTAN'),
    ('ARCHIVOS FUERA', 'ojo', 'ARCHIVOS FUERA DE LA CARPETA'),
    ('DISPOSITIVOS', 'mal', 'DISPOSITIVOS QUE NO APARECEN'),
    ('TIPOGRAFIAS', 'ojo', 'TIPOGRAFIAS QUE FALTAN'),
    ('TOP MAS GRANDES', 'ojo', 'TOPs MAS GRANDES QUE LA SALIDA'),
]


@seguro('PROYECTO')
def proyecto():
    _, g = correr(HERR + 'prueba_preshow.py', {'SOLO_FUNCIONES': True})
    for L in g['revisar']():
        if L.startswith('PROYECTO'):
            poner('mal' if '<<<' in L else 'ok', 'LINEA DE TIEMPO',
                  'en pausa o sin tiempo real: ' + L if '<<<' in L else 'corriendo en tiempo real · meta %.0f fps' % project.cookRate)
        elif L.startswith('COMO ESTA PUESTO'):
            raros = [x.replace('  <<<', '') for x in L[len('COMO ESTA PUESTO'):].split(' · ') if '<<<' in x]
            poner('ojo' if raros else 'ok', 'COMO ESTA PUESTO', ('fuera de lo normal: ' + ', '.join(raros)) if raros else 'todo en su lugar')
        elif L.startswith('GUARDADO SIN USAR') and 'COCINA' in L and ': 0 nodos' not in L:
            poner('ojo', 'RESPALDOS QUE COCINAN', L[len('GUARDADO SIN USAR'):].strip())
        elif L.startswith('MEMORIA DE VIDEO'):
            mb = re.search(r'(\d+) MB', L)
            poner('ok', 'MEMORIA DE VIDEO', '%s MB en TOPs' % (mb.group(1) if mb else '?'))
        else:
            for ini, nivel, titulo in REGLAS:
                if L.startswith(ini):
                    m = re.match(r'^[^:]*?(\d+)(?::\s*(.*))?$', L)
                    n = int(m.group(1)) if m else 0
                    poner(nivel if n else 'ok', titulo, ('%d: %s' % (n, m.group(2) or '')) if n else 'ninguno')
                    break


# ── 3. AUDIO ──────────────────────────────────────────────────────────────────────────────
@seguro('AUDIO')
def audio():
    out, _ = correr(HERR + 'revisar_audio.py')
    if '[ok] audio al cien' in out:
        f = re.search(r'fuente: (\S+).*pico de entrada: ([\d.]+)', out)
        poner('ok', 'AUDIO', 'al cien · fuente %s · pico %s' % (f.group(1), f.group(2)) if f else 'al cien')
    else:
        fallas = [l[4:] for l in out.splitlines() if l.startswith('[X]')]
        poner('mal', 'AUDIO', ' · '.join(fallas) or out.strip()[-200:])
    if SHOW is not None and getattr(SHOW.par, 'Audiofuente', None) is not None and SHOW.par.Audiofuente.eval() == 'archivo':
        poner('ojo', 'FUENTE DE AUDIO', 'esta en ARCHIVO (ensayo). En show va en VIVO')


# ── 4. RESOLUCION ─────────────────────────────────────────────────────────────────────────
@seguro('RESOLUCION')
def resolucion():
    out, _ = correr(HERR + 'auditar_resolucion.py')
    W = re.search(r'maestra \(show\): (\d+) x (\d+)', out)
    mal = [l.split()[0] for l in out.splitlines() if 'NO COINCIDE' in l]
    sueltas = re.search(r'SUELTAS: (.*)', out)
    sueltas = sueltas.group(1).strip() if sueltas and sueltas.group(1).strip() != '-' else ''
    fijos = out.split('resolucion fija')[-1]
    nfijos = 0 if 'ninguno' in fijos else len([l for l in fijos.splitlines()[1:] if l.strip()])
    txt = '%sx%s' % W.groups() if W else '?'
    if mal:
        poner('mal', 'RESOLUCION', '%s · no coinciden: %s (corre aplicar_resolucion.py)' % (txt, ', '.join(mal)))
    elif sueltas or nfijos:
        poner('ojo', 'RESOLUCION', '%s · %s%s' % (txt, ('bases sueltas: ' + sueltas + ' ') if sueltas else '',
                                                  ('%d TOP con tamano fijo' % nfijos) if nfijos else ''))
    else:
        poner('ok', 'RESOLUCION', '%s · todo la sigue' % txt)


# ── 5. RENDIMIENTO AHORA ──────────────────────────────────────────────────────────────────
@seguro('RENDIMIENTO')
def rendimiento():
    tomado = R2.fetch('preshow_perf', None, search=False)      # lo guarda el boton CHECK al tocar
    if tomado and time.time() - tomado[0] < 5:
        fps, ms = tomado[1], tomado[2]
    else:
        pf = op('/project2/ui_perform/perf_carga')
        fps = pf['fps'].eval() if pf is not None and pf['fps'] is not None else 1.0 / max(absTime.stepSeconds, 0.001)
        ms = pf['msec'].eval() if pf is not None and pf['msec'] is not None else 0.0
    meta = project.cookRate
    pres = 1000.0 / meta
    nivel = 'mal' if fps < meta * 0.8 else ('ojo' if fps < meta * 0.95 or ms > pres * 0.85 else 'ok')
    poner(nivel, 'RENDIMIENTO', '%.0f de %.0f fps · %.1f ms de %.1f por cuadro%s' % (
        fps, meta, ms, pres, '' if nivel == 'ok' else ' (prueba escena por escena: prueba_preshow.py)'))


# ── 6. MIDI ───────────────────────────────────────────────────────────────────────────────
@seguro('MIDI')
def midi():
    nombres = {'midi_midiin1': 'MIDI Mix', 'midi_midiin1_crudo': 'MIDI Mix', 'midi_midiin2': 'BeatStep'}
    ins = [o for o in R2.findChildren(type=CHOP, maxDepth=1) if o.OPType == 'midiinCHOP' or o.OPType == 'midiinmapCHOP']
    if not ins:
        poner('ok', 'MIDI', 'el show no usa MIDI')
        return
    malos, bien = [], []
    for o in ins:
        quien = nombres.get(o.name, o.name)
        txt = (o.errors(recurse=False) or o.warnings(recurse=False) or '').strip()
        (malos if txt else bien).append(quien if not txt else '%s (%s)' % (quien, txt.splitlines()[0][:60]))
    poner('ojo' if malos else 'ok', 'MIDI', ('sin conectar: ' + ', '.join(malos)) if malos else 'conectados: ' + ', '.join(bien))


# ── 7. SALIDA ─────────────────────────────────────────────────────────────────────────────
@seguro('SALIDA')
def salida():
    if SHOW is None:
        return
    p = getattr(SHOW.par, 'Salidatipo', None)
    tipo = p.eval() if p is not None else '?'
    nombre = SHOW.par.Salidanombre.eval() if getattr(SHOW.par, 'Salidanombre', None) is not None else ''
    nd = op('/project1/ndiout1')
    err = (nd.errors(recurse=False) or '').strip() if nd is not None else ''
    if err and tipo in ('ndi', 'ambos'):
        poner('mal', 'NDI / SPOUT', 'NDI con error: ' + err.splitlines()[0][:100])
    else:
        poner('ok', 'NDI / SPOUT', 'apagado (no se envia por red)' if tipo == 'apagada' else '%s · "%s"' % (tipo.upper(), nombre))
    if getattr(SHOW.par, 'Pantallas', None) is not None and SHOW.par.Pantallas.eval():
        poner('ojo', 'TEST PATTERN', 'esta AL AIRE: apagalo antes de abrir puertas')
    m = getattr(SHOW.par, 'Master', None)
    if m is not None and m.eval() < 0.99:
        poner('ojo', 'MASTER', 'esta en %d %%' % round(m.eval() * 100))


# ── 8. COMPUTADORA: energia y disco ───────────────────────────────────────────────────────
@seguro('ENERGIA')
def energia():
    if sys.platform.startswith('win'):
        import ctypes

        class SPS(ctypes.Structure):
            _fields_ = [('ac', ctypes.c_byte), ('flag', ctypes.c_byte), ('pct', ctypes.c_byte),
                        ('saver', ctypes.c_byte), ('life', ctypes.c_ulong), ('full', ctypes.c_ulong)]
        s = SPS()
        if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)):
            return
        pct = s.pct & 0xFF
        if s.flag & 0xFF == 128:          # sin bateria: de escritorio
            poner('ok', 'ENERGIA', 'computadora de escritorio')
        elif s.ac == 1:
            poner('ojo' if s.saver else 'ok', 'ENERGIA', 'conectada a la corriente · bateria %d %%%s' % (
                pct, ' · AHORRO DE BATERIA prendido' if s.saver else ''))
        else:
            poner('mal', 'ENERGIA', 'EN BATERIA (%d %%): conecta el cargador, la GPU baja de velocidad' % pct)
    elif sys.platform == 'darwin':
        import subprocess
        out = subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True, timeout=3).stdout
        pct = re.search(r'(\d+)%', out)
        en_ac = 'AC Power' in out
        poner('ok' if en_ac else 'mal', 'ENERGIA', ('conectada a la corriente' if en_ac else 'EN BATERIA: conecta el cargador')
              + (' · bateria %s %%' % pct.group(1) if pct else ''))


@seguro('DISCO')
def disco():
    libre = shutil.disk_usage(CARPETA).free / 1e9
    rec = bool(getattr(SHOW.par, 'Rec', None) is not None and SHOW.par.Rec.eval()) if SHOW is not None else False
    nivel = 'mal' if libre < 5 else ('ojo' if libre < 30 else 'ok')
    poner(nivel, 'DISCO', '%.0f GB libres donde esta el show%s' % (libre, ' · GRABANDO' if rec else ''))


# ── correr todo ───────────────────────────────────────────────────────────────────────────
def main():
    t0 = time.perf_counter()
    for f in (guardado, proyecto, audio, resolucion, rendimiento, midi, salida, energia, disco):
        f()
    orden = {'mal': 0, 'ojo': 1, 'ok': 2}
    ITEMS.sort(key=lambda x: orden[x[0]])
    n = {k: sum(1 for i in ITEMS if i[0] == k) for k in orden}
    nivel = 'mal' if n['mal'] else ('ojo' if n['ojo'] else 'ok')
    resumen = {'mal': 'NO ESTA LISTO', 'ojo': 'LISTO CON AVISOS', 'ok': 'LISTO PARA EL SHOW'}[nivel]
    cuando = time.strftime('%Y-%m-%d %H:%M')
    marca = {'mal': '[X] ', 'ojo': '[!] ', 'ok': '[ok]'}
    L = ['PRE-SHOW CHECK  %s  ·  %s' % (project.name, cuando),
         '%s  ·  %d rojo · %d ambar · %d verde  (%.1f s)' % (resumen, n['mal'], n['ojo'], n['ok'], time.perf_counter() - t0), '']
    L += ['%s %-30s %s' % (marca[a], b, c) for a, b, c in ITEMS]
    txt = '\n'.join(L)
    try:
        with open(CARPETA + '/control/preshow_reporte.txt', 'w', encoding='utf-8') as h:
            h.write(txt + '\n')
    except OSError:
        pass
    R2.store('preshow_check', {'cuando': cuando, 'resumen': resumen, 'nivel': nivel, 'items': list(ITEMS)})
    print(txt)


main()
