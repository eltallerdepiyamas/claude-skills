# prueba_humo.py — PRUEBA DE HUMO (Issue #25): recorre el lab solo y dice si algo se rompio.
#   Pone al aire cada ESCENA, cada VISUAL (switch2) y cada FX (switch23), prende y apaga cada MODULO instalado,
#   y en cada paso anota errores / avisos NUEVOS de los nodos, fps, el peor cuadro y los ms de GPU / CPU.
#   Al final regresa todo como estaba (escena, visual, FX, sliders del hub y de las bases, modulos).
#
#   SOLO EN UN LAB (cambia lo que sale por la salida unos minutos). Nunca en la plantilla ni al aire.
#   Textport:  exec(open(project.folder + '/control/prueba_humo.py', encoding='utf-8').read())
#   MCP:       correr_script control/prueba_humo.py
#   Regresa al instante y sigue solo, UN PASO POR CUADRO (como armar.py). Volver a correrlo mientras corre = dice
#   en que paso va. Cancelar: exec(..., dict(globals(), CANCELAR=True)) -> regresa todo y para.
#
#   Resultado:
#     control/prueba_humo_reporte.txt  legible: [ok] / [X] / [!] por paso
#     control/prueba_humo.json         ms por visual / FX / escena / modulo (lo usa el catalogo de visuales, Issue #24)
#     control/prueba_humo_log.txt      rastro: si TD truena, la ultima linea "-> " dice en que paso iba
#
# Reusa: la medicion de prueba_preshow.py (dt por cuadro + nodos que cocinaron), la lista de errores de
# errores_vivos.py / auditoria.py, base_de() de revisar_visuales_lib.py, el catalogo de modulos/modulos.py
# y el final de revisar_audio.py.
import json
import os
import time
import traceback

F = project.folder.replace('\\', '/')
if os.path.exists(F + '/ES_BOILERPLATE'):
    raise SystemExit('[alto] esto es la plantilla: corre la prueba en un lab (python control/nuevo_lab.py prueba_humo)')

ASIENTO = 30          # cuadros que se dejan pasar despues de cambiar (compila el shader, se llena el feedback)
MEDIR = 45            # cuadros en los que se mide el fps
MUESTRAS = 5          # cuadros en los que se anota lo que cocino cada nodo (uno por cuadro; cuenta la mediana)
PROBAR_IA = globals().get('PROBAR_IA', False)     # True = tambien prende ia_profundidad / ia_recorte (proceso aparte)
CANCELAR = globals().get('CANCELAR', False)

LOG = F + '/control/prueba_humo_log.txt'
REPORTE = F + '/control/prueba_humo_reporte.txt'
JSON = F + '/control/prueba_humo.json'
R = op('/project2')
FUERA = ('/_respaldo', '/_descartados', '/td_mcp')       # td_mcp = el puente con Claude (no es del show)
SISTEMA = ('local', 'sys', 'ui', 'perform')
CLAVE = 'prueba_humo'

# Como se prende cada modulo: [(parametro, valor prendido)]. El parametro se busca en el hub y en el modulo.
PRENDER = {
    'audio_auto': [('Audioauto', True)],
    'auto_capa': [('Capaauto', True)],
    'auto_piloto': [('Pilotoauto', True)],
    'ledfx_aro': [('Aroon', True)],
    'ledfx_barrido': [('Barridoon', True)],
    'ledfx_cascada': [('Cascadaon', True)],
    'ledfx_chaser': [('Chaseron', True)],
    'ledfx_eq': [('Eqon', True)],
    'ledfx_giro': [('Giroon', True)],
    'ledfx_onda': [('Ondaon', True)],
    'ledfx_respira': [('Respiraon', True)],
    'led_salida': [('Prueba', True)],
    'lzx_vveb': [('Vvebon', True)],
    'show_titulos': [('Tituloaire', True)],
    'ia_profundidad': [('Iapromodo', 'siempre')],
    'ia_recorte': [('Iarecmodo', 'siempre')],
}
# Lo que NO se prende solo (toca algo fuera de TD o abre ventanas): solo se mide como esta.
NO_PRENDER = {
    'ctl_gostream': 'manda cortes al switcher de verdad (Companion)',
    'vig_watchdog': 'arma el vigilante que reabre TD',
    'led_slices': 'abre la ventana de salida',
}


# ── utilidades ───────────────────────────────────────────────────────────────────────────
def _log(t):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(t + '\n')
        f.flush()
        os.fsync(f.fileno())


def _vivos():
    """Todos los nodos del show (sin respaldos ni sistema). Como prueba_preshow.vivos()."""
    return [o for r in op('/').children if r.isCOMP and r.name not in SISTEMA
            for o in [r] + list(r.findChildren()) if o.type != 'annotate' and not any(x in o.path for x in FUERA)]


def _problemas():
    """{ruta: 'error: ...' | 'aviso: ...'} como errores_vivos.py (sin _respaldo, sin los avisos de audioAnalysis)."""
    out = {}
    for o in _vivos():
        try:
            e = (o.errors(recurse=False) or o.scriptErrors(recurse=False) or '').strip()
            w = '' if '/audioAnalysis/' in o.path else (o.warnings(recurse=False) or '').strip()
        except Exception:
            continue
        if e:
            out[o.path] = 'error: ' + e.splitlines()[0][:140]
        elif w:
            out[o.path] = 'aviso: ' + w.splitlines()[0][:140]
    return out


def _par_guardar(p):
    return {'mode': str(p.mode), 'val': p.val, 'expr': p.expr, 'bind': p.bindExpr}


def _par_regresar(p, s):
    if s['mode'] == str(ParMode.EXPRESSION):
        if p.mode != ParMode.EXPRESSION or p.expr != s['expr']:
            p.expr = s['expr']
            p.mode = ParMode.EXPRESSION
    elif s['mode'] == str(ParMode.BIND):
        if p.mode != ParMode.BIND or p.bindExpr != s['bind']:
            p.bindExpr = s['bind']
            p.mode = ParMode.BIND
    elif s['mode'] == str(ParMode.EXPORT):
        return
    else:
        if p.mode != ParMode.CONSTANT:
            p.mode = ParMode.CONSTANT
        if p.val != s['val']:
            p.val = s['val']


def _foto(ops):
    """Valores de los parametros custom (sliders, toggles, menus) de esos nodos, para regresarlos al final."""
    out = {}
    for o in ops:
        if o is None:
            continue
        d = {}
        for p in getattr(o, 'customPars', []):
            if p.isPulse or getattr(p, 'isMomentary', False) or getattr(p, 'readOnly', False):
                continue
            try:
                d[p.name] = _par_guardar(p)
            except Exception:
                pass
        for n in ('index',):                        # switch2 / switch23: que esta al aire
            p = getattr(o.par, n, None)
            if p is not None and o.OPType == 'switchTOP':
                d[n] = _par_guardar(p)
        out[o.path] = d
    return out


def _regresar_foto(foto):
    cambiados = []
    for ruta, d in foto.items():
        o = op(ruta)
        if o is None:
            continue
        for n, s in d.items():
            p = getattr(o.par, n, None)
            if p is None:
                continue
            antes = (str(p.mode), p.val, p.expr)
            try:
                _par_regresar(p, s)
            except Exception:
                continue
            if (str(p.mode), p.val, p.expr) != antes:
                cambiados.append('%s.%s' % (ruta.split('/')[-1], n))
    return cambiados


def _base_de(k, sw):
    """La base que entra al switch por la entrada k (como revisar_visuales_lib.base_de)."""
    import re
    if k >= len(sw.inputs):
        return None
    o = sw.inputs[k]
    for _ in range(4):
        if o is None:
            return None
        if o.parent() != R:
            return o.parent()
        if re.match(r'base\d+$', o.name):
            return o
        nul = next((i for i in o.inputs if i.OPType == 'nullTOP'), None) if o.OPType == 'switchTOP' else None
        o = nul if nul is not None else (o.inputs[0] if o.inputs else None)
    return None


def _modulos():
    """[(nombre, {modulo.json})] de los instalados en este .toe (catalogo de modulos/modulos.py)."""
    g = dict(globals(), ACCION='nada')
    p = F + '/modulos/modulos.py'
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g)
    return [(n, m) for n, m in g['catalogo']().items() if g['instalado'](m)]


def _faltan():
    """Los modulos en true en proyecto.json que no quedaron instalados (un instalador que fallo o no hizo nada)."""
    g = dict(globals(), ACCION='nada')
    p = F + '/modulos/modulos.py'
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g)
    cat = g['catalogo']()
    return sorted(n for n in g['del_proyecto']() if n in cat and not g['instalado'](cat[n]))


def _detectados(m):
    d = m.get('detecta')
    d = d if isinstance(d, list) else ([d] if d else [])
    return [op(x) for x in d if op(x) is not None]


def _dueno(par, m):
    cands = [R.op('show')] + _detectados(m)
    cands += [o.parent() for o in _detectados(m)] + [op('/project1/slices'), op('/project1/led')]
    for o in cands:
        if o is not None and getattr(o.par, par, None) is not None:
            return o
    return None


# ── medir ────────────────────────────────────────────────────────────────────────────────
def _muestra(ops):
    """Lo que cocino en el ultimo cuadro: {ruta: (ms cpu, ms gpu)}. Corre al empezar el cuadro (run), antes de que
    TD cocine este, asi que cuenta el anterior."""
    f = absTime.frame
    out = {}
    for o in ops:
        try:
            if f - o.cookAbsFrame > 1:
                continue
            out[o.path] = (o.cpuCookTime, o.gpuCookTime if o.isTOP else 0.0)
        except Exception:
            continue
    return out


def _costo(muestras, duenos=None):
    """Mediana por nodo de las muestras (un pico suelto, como compilar un shader, no cuenta).
    Regresa (cpu total, gpu total, cpu propio, gpu propio, [(ms, ruta)] mas caros)."""
    rutas = set(k for m in muestras for k in m)
    cpu = gpu = pc = pg = 0.0
    caros = []
    mitad = len(muestras) // 2
    for r in rutas:
        cs = sorted(m.get(r, (0.0, 0.0))[0] for m in muestras)
        gs = sorted(m.get(r, (0.0, 0.0))[1] for m in muestras)
        c, g = cs[mitad], gs[mitad]
        cpu, gpu = cpu + c, gpu + g
        if duenos and any(r == x or r.startswith(x + '/') for x in duenos):
            pc, pg = pc + c, pg + g
        if c + g > 0.3:
            caros.append((round(c + g, 2), r))
    caros.sort(reverse=True)
    return cpu, gpu, pc, pg, caros[:5]


# ── pasos ────────────────────────────────────────────────────────────────────────────────
def _armar_pasos():
    pasos = [{'tipo': 'base', 'cual': 'como estaba'}]
    E = op('/project2/base17/escena_modular')
    if E is not None and getattr(E.par, 'Modoescena', None) is not None:
        for n in E.par.Modoescena.menuNames:
            pasos.append({'tipo': 'escena', 'cual': n})
    for sw, tipo in (('switch2', 'visual'), ('switch23', 'fx')):
        s = R.op(sw)
        if s is None:
            continue
        for k in range(len(s.inputs)):
            b = _base_de(k, s)
            pasos.append({'tipo': tipo, 'cual': k, 'base': b.name if b is not None else '?',
                          'vacia': b is not None and not b.allowCooking})
    for n, m in _modulos():
        if n in NO_PRENDER:
            pasos.append({'tipo': 'modulo', 'cual': n, 'solo_medir': NO_PRENDER[n]})
        elif n in PRENDER and (PROBAR_IA or not n.startswith('ia_')):
            pasos.append({'tipo': 'modulo', 'cual': n})
        else:
            pasos.append({'tipo': 'modulo', 'cual': n,
                          'solo_medir': 'IA apagada en la prueba (PROBAR_IA=True para prenderla)' if n.startswith('ia_')
                          else 'no tiene interruptor: se mide como esta'})
    pasos.append({'tipo': 'final', 'cual': 'regresar todo'})
    return pasos


def _aplicar(s, p):
    """Pone al aire lo de este paso. Regresa lo que hay que deshacer al cerrar."""
    t = p['tipo']
    if t == 'escena':
        op('/project2/base17/escena_modular').par.Modoescena = p['cual']
    elif t in ('visual', 'fx'):
        R.op('switch2' if t == 'visual' else 'switch23').par.index = p['cual']
    elif t == 'modulo' and not p.get('solo_medir'):
        m = dict(_modulos()).get(p['cual'], {})
        hecho = []
        for par, val in PRENDER[p['cual']]:
            o = _dueno(par, m)
            if o is None:
                p['nota'] = 'no encontre el parametro %s' % par
                continue
            q = getattr(o.par, par)
            if q.isMenu and val not in q.menuNames:
                p['nota'] = '%s no tiene la opcion %s' % (par, val)
                continue
            hecho.append((o.path, par, _par_guardar(q)))
            q.val = val
        p['deshacer'] = hecho
    elif t == 'final':
        p['cambiados'] = _regresar_foto(s['foto'])


def _apagar(p):
    for ruta, par, guardado in p.pop('deshacer', []):
        o = op(ruta)
        if o is not None and getattr(o.par, par, None) is not None:
            _par_regresar(getattr(o.par, par), guardado)


def _regresar_al_aire(s):
    """Despues de cada paso el rig queda como estaba (escena, visual y FX al aire)."""
    for ruta in (s['escena'], s['sw2'], s['sw23']):
        if ruta is None:
            continue
        o = op(ruta)
        for n, g in s['foto'].get(ruta, {}).items():
            if n in ('Modoescena', 'index'):
                _par_regresar(getattr(o.par, n), g)


# ── la maquina: un pedacito por cuadro ──────────────────────────────────────────────────
ESTADO = {}


def _cuadro(pid):
    s = ESTADO.get(pid)
    if s is None or s.get('fase') != 'corriendo':
        return
    if R.fetch(CLAVE, {}, search=False).get('cancelar'):
        return _terminar(s, 'cancelada')
    try:
        ahora = time.perf_counter()
        dt, s['t'] = (ahora - s['t'] if s['t'] else None), ahora
        p = s['pasos'][s['i']]
        n = s['n']
        if n == 0:
            _log('-> %d/%d %s %s' % (s['i'] + 1, len(s['pasos']), p['tipo'], p.get('base') or p['cual']))
            R.store(CLAVE, {'pid': os.getpid(), 'fase': 'corriendo', 'paso': s['i'], 'de': len(s['pasos'])})
            p['dts'], p['muestras'] = [], []
            _aplicar(s, p)
        elif n <= ASIENTO:
            pass
        elif n <= ASIENTO + MEDIR:
            if dt is not None:
                p['dts'].append(dt)
        elif n <= ASIENTO + MEDIR + MUESTRAS:
            p['muestras'].append(_muestra(s['ops']))
        else:
            if _cerrar(s, p):                 # un cuadro se congelo: medir otra vez el mismo paso
                s['n'] = ASIENTO + 1
                run('args[0](args[1])', _cuadro, pid, delayFrames=1)
                return
            s['i'] += 1
            s['n'] = 0
            if s['i'] >= len(s['pasos']):
                return _terminar(s, 'completa')
            run('args[0](args[1])', _cuadro, pid, delayFrames=1)
            return
        s['n'] = n + 1
    except BaseException:
        s['errores'].append(traceback.format_exc().strip().splitlines()[-1])
        _log('   X ' + s['errores'][-1])
        try:
            _cerrar(s, s['pasos'][s['i']], fallo=True)
        except BaseException:
            pass
        s['i'] += 1
        s['n'] = 0
        if s['i'] >= len(s['pasos']):
            return _terminar(s, 'completa con fallas')
    run('args[0](args[1])', _cuadro, pid, delayFrames=1)


def _cerrar(s, p, fallo=False):
    """Cierra un paso. Regresa True si hay que medirlo otra vez (un cuadro congelado de mas de 1 s)."""
    d = p.pop('dts', [])
    med = sum(d) / len(d) if d else 0.0
    p['fps'] = round(1.0 / med, 1) if med > 0 else 0.0
    p['peor_ms'] = round(max(d) * 1000, 1) if d else 0.0
    if not fallo and p['peor_ms'] > 1000 and not p.get('congelado'):
        p['congelado'] = p['peor_ms']
        p['muestras'] = []
        _log('   [!] un cuadro de %.1f s: lo mido otra vez' % (p['peor_ms'] / 1000))
        return True
    dueno = None
    if p['tipo'] in ('visual', 'fx') and p.get('base') not in (None, '?'):
        dueno = ['/project2/' + p['base']]
    elif p['tipo'] == 'modulo':
        m = dict(_modulos()).get(p['cual'], {})
        dueno = [o.path for o in _detectados(m)]
    cpu, gpu, pc, pg, p['caros'] = _costo(p.pop('muestras', []) or [{}], dueno)
    p['cpu_ms'], p['gpu_ms'] = round(cpu, 2), round(gpu, 2)
    if dueno:      # lo que cocino adentro de la base / del modulo (sus nodos)
        p['propio_cpu_ms'], p['propio_gpu_ms'] = round(pc, 2), round(pg, 2)
    # errores / avisos nuevos: contra todo lo que ya se habia visto (cada uno sale una vez, en el paso que lo causo)
    ahora = _problemas()
    p['nuevos'] = sorted('%s  %s' % (k, v) for k, v in ahora.items() if s['vistos'].get(k) != v)
    s['vistos'].update(ahora)
    if p['tipo'] == 'modulo':
        _apagar(p)
    if p['tipo'] in ('escena', 'visual', 'fx', 'modulo'):
        _regresar_al_aire(s)
    meta = s['meta']
    err = [x for x in p['nuevos'] if '  error:' in x]
    if fallo or err:
        p['marca'] = '[X]'
    elif p['nuevos'] or (p['fps'] and p['fps'] < meta * 0.9) or p.get('nota'):
        p['marca'] = '[!]'
    else:
        p['marca'] = '[ok]'
    if p['tipo'] in ('visual', 'fx') and p.get('vacia') and p['marca'] != '[X]':
        p['marca'] = '[--]'
    _log('   %s %.1f fps · GPU %.2f ms · CPU %.2f ms%s' % (p['marca'], p['fps'], p['gpu_ms'], p['cpu_ms'],
                                                     (' · %d nuevos' % len(p['nuevos'])) if p['nuevos'] else ''))
    return False


def _terminar(s, como):
    s['fase'] = 'listo'
    try:
        cambiados = _regresar_foto(s['foto'])        # por si un paso se quedo a medias
        for p in s['pasos']:
            if p.get('deshacer'):
                _apagar(p)
    except Exception as x:
        cambiados = ['no pude regresar todo: %r' % x]
    if s['reloj'] is not None and op('/').time.play != s['reloj']:
        op('/').time.play = s['reloj']
    audio = ''
    try:
        import contextlib
        import io
        buf = io.StringIO()
        ruta = F + '/builders/herramientas/revisar_audio.py'
        with contextlib.redirect_stdout(buf):
            exec(compile(open(ruta, encoding='utf-8').read(), ruta, 'exec'), dict(globals()))
        audio = buf.getvalue().strip().splitlines()[-1]
    except Exception as x:
        audio = '[!] no se pudo revisar el audio: %r' % x
    s['audio'] = audio
    s['regreso'] = cambiados
    _escribir(s, como)
    R.store(CLAVE, {'pid': os.getpid(), 'fase': 'listo', 'como': como, 'cuando': s['cuando']})
    ESTADO.pop(s['pid'], None)


def _escribir(s, como):
    meta = s['meta']
    hechos = sum(1 for p in s['pasos'] if p.get('marca'))
    pasos = [p for p in s['pasos'] if p['tipo'] != 'final' and p.get('marca')]      # cancelada: solo lo que se alcanzo
    fin = next((p for p in s['pasos'] if p['tipo'] == 'final'), {})
    base = next((p for p in pasos if p['tipo'] == 'base'), {})
    n = {k: sum(1 for p in pasos if p.get('marca') == k) for k in ('[ok]', '[!]', '[X]', '[--]')}
    resumen = 'ALGO SE ROMPIO' if n['[X]'] or s['errores'] else ('BIEN CON AVISOS' if n['[!]'] or s.get('faltan') else 'TODO BIEN')
    if como == 'cancelada':
        resumen = 'CANCELADA en el paso %d de %d (%s hasta ahi)' % (hechos + 1, len(s['pasos']), resumen)
    L = ['PRUEBA DE HUMO  %s  ·  %s  ·  %s' % (project.name, s['cuando'], como),
         '%s  ·  %d ok · %d avisos · %d rotos · %d vacios  ·  meta %.0f fps  ·  %.0f s' % (
             resumen, n['[ok]'], n['[!]'], n['[X]'], n['[--]'], meta, time.time() - s['t0']),
         'Como estaba: %.1f fps · GPU %.2f ms · CPU %.2f ms · %d errores / avisos que ya habia (no cuentan)' % (
             base.get('fps', 0), base.get('gpu_ms', 0), base.get('cpu_ms', 0), len(s['base_prob'])), '']
    titulos = {'escena': 'ESCENAS', 'visual': 'VISUALES (switch2)', 'fx': 'FX (switch23)', 'modulo': 'MODULOS (prender y apagar)'}
    for t, tit in titulos.items():
        ps = [p for p in pasos if p['tipo'] == t]
        if not ps:
            continue
        L.append(tit)
        for p in ps:
            nombre = ('%d %s' % (p['cual'], p.get('base', ''))) if t in ('visual', 'fx') else str(p['cual'])
            if p.get('marca') == '[--]':
                L.append('  [--] %-26s base vacia (sin contenido)' % nombre)
                continue
            extra = ''
            if 'propio_gpu_ms' in p:
                extra = ' · propio GPU %.2f / CPU %.2f ms' % (p['propio_gpu_ms'], p['propio_cpu_ms'])
            if p.get('solo_medir'):
                extra += ' · no se prendio: ' + p['solo_medir']
            if p.get('nota'):
                extra += ' · ' + p['nota']
            if p.get('congelado'):
                extra += ' · se congelo un cuadro de %.1f s (se midio otra vez)' % (p['congelado'] / 1000)
            L.append('  %-4s %-26s %5.1f fps · peor %5.1f ms · GPU %6.2f ms · CPU %6.2f ms%s' % (
                p.get('marca', '[X]'), nombre[:26], p.get('fps', 0), p.get('peor_ms', 0), p.get('gpu_ms', 0),
                p.get('cpu_ms', 0), extra))
            for x in p.get('nuevos', [])[:6]:
                L.append('         nuevo: ' + x)
            if len(p.get('nuevos', [])) > 6:
                L.append('         (+%d mas)' % (len(p['nuevos']) - 6))
            if p.get('marca') in ('[X]', '[!]') and p.get('caros'):
                L.append('         lo mas caro: ' + ' · '.join('%s %.1f' % (r.replace('/project2/', ''), v) for v, r in p['caros'][:3]))
        L.append('')
    L.append('AL FINAL')
    if s.get('faltan'):
        L.append('  [!] en proyecto.json pero NO instalados (no se probaron): ' + ', '.join(s['faltan']))
    sobran = sorted(k for k in _problemas() if k not in s['base_prob'])
    L.append('  %s errores / avisos que quedaron y no estaban: %s' % ('[ok]' if not sobran else '[X]', len(sobran)))
    for x in sobran[:8]:
        L.append('         ' + x)
    L.append('  [ok] regresado como estaba' + ('' if not fin.get('cambiados') and not s['regreso']
                                                  else ' (se regresaron: %s)' % ', '.join((fin.get('cambiados') or []) + s['regreso'])[:300]))
    L.append('  ' + s['audio'])
    for x in s['errores']:
        L.append('  [X] la prueba fallo en un paso: ' + x)
    txt = '\n'.join(L)
    with open(REPORTE, 'w', encoding='utf-8') as h:
        h.write(txt + '\n')
    datos = {'proyecto': project.name, 'cuando': s['cuando'], 'td': app.build, 'meta_fps': meta,
             'compu': (os.environ.get('COMPUTERNAME') or __import__('socket').gethostname()).upper(),  # llave de visual.json -> gpu_ms
             'como_estaba': {k: base.get(k) for k in ('fps', 'peor_ms', 'gpu_ms', 'cpu_ms')},
             'visuales': {}, 'fx': {}, 'escenas': {}, 'modulos': {}, 'modulos_faltan': s.get('faltan', [])}
    for p in pasos:
        r = {k: p.get(k) for k in ('fps', 'peor_ms', 'gpu_ms', 'cpu_ms', 'propio_gpu_ms', 'propio_cpu_ms', 'marca', 'congelado')
             if p.get(k) is not None}
        r['errores_nuevos'] = len(p.get('nuevos', []))
        if p['tipo'] in ('visual', 'fx'):
            if p.get('vacia') or p.get('base') == '?':
                continue
            r['entrada'] = p['cual']
            datos['visuales' if p['tipo'] == 'visual' else 'fx'][p['base']] = r
        elif p['tipo'] == 'escena':
            datos['escenas'][p['cual']] = r
        elif p['tipo'] == 'modulo':
            if p.get('solo_medir'):
                r['no_se_prendio'] = p['solo_medir']
            datos['modulos'][p['cual']] = r
    with open(JSON, 'w', encoding='utf-8') as h:
        json.dump(datos, h, indent=1, ensure_ascii=False)
    _log('==== listo (%s): %s' % (como, resumen))
    print(txt)
    print('[ok] reporte: control/prueba_humo_reporte.txt · ms por visual: control/prueba_humo.json')


def arrancar():
    E = op('/project2/base17/escena_modular')
    sw2, sw23 = R.op('switch2'), R.op('switch23')
    mods = _modulos()
    duenos = [R.op('show'), E, sw2, sw23] + [b for b in R.findChildren(name='base*', depth=1)]
    duenos += [op('/project1/slices'), op('/project1/led')] + [o for _, m in mods for o in _detectados(m) if o.isCOMP]
    pid = int(time.time() * 1000)
    s = {'pid': pid, 'fase': 'corriendo', 'i': 0, 'n': 0, 't': None, 't0': time.time(), 'errores': [],
         'cuando': time.strftime('%Y-%m-%d %H:%M'), 'meta': project.cookRate,
         'escena': E.path if E is not None and getattr(E.par, 'Modoescena', None) is not None else None,
         'sw2': sw2.path if sw2 is not None else None, 'sw23': sw23.path if sw23 is not None else None,
         'foto': _foto(duenos), 'base_prob': _problemas(), 'faltan': _faltan(),
         'ops': [o for o in _vivos() if not o.isCOMP], 'reloj': op('/').time.play}
    if s['escena']:
        s['foto'].setdefault(E.path, {})['Modoescena'] = _par_guardar(E.par.Modoescena)
    s['vistos'] = dict(s['base_prob'])
    s['pasos'] = _armar_pasos()
    if not op('/').time.play:
        op('/').time.play = True
    ESTADO.clear()
    ESTADO[pid] = s
    open(LOG, 'w', encoding='utf-8').close()
    _log('==== prueba de humo: %s · %d pasos · %s' % (project.name, len(s['pasos']), s['cuando']))
    R.store(CLAVE, {'pid': os.getpid(), 'fase': 'corriendo', 'paso': 0, 'de': len(s['pasos'])})
    seg = len(s['pasos']) * (ASIENTO + MEDIR + MUESTRAS + 2) / max(project.cookRate, 1)
    print('[ok] prueba de humo corriendo: %d pasos (%d escenas · %d visuales · %d FX · %d modulos), ~%.0f s.' % (
        len(s['pasos']), *[sum(1 for p in s['pasos'] if p['tipo'] == t) for t in ('escena', 'visual', 'fx', 'modulo')], seg))
    print('     No toques TD hasta "==== listo" en control/prueba_humo_log.txt. Reporte: control/prueba_humo_reporte.txt')
    run('args[0](args[1])', _cuadro, pid, delayFrames=1)


# ── entrada ──────────────────────────────────────────────────────────────────────────────
# El estado vive en el modulo del script (no en el storage: se guarda con el .toe). El store solo dice que corre,
# con el pid del proceso: si el .toe se abre de nuevo, un "corriendo" de otro proceso ya no cuenta.
_st = R.fetch(CLAVE, {}, search=False)
_corre = _st.get('fase') == 'corriendo' and _st.get('pid') == os.getpid()
if CANCELAR:
    if _corre:
        _st['cancelar'] = True
        R.store(CLAVE, _st)
        print('[ok] cancelando: en el siguiente cuadro regresa todo y escribe lo que alcanzo a medir')
    else:
        print('no hay una prueba corriendo')
elif _corre:
    print('corriendo: paso %d de %d (ver control/prueba_humo_log.txt)' % (_st.get('paso', 0) + 1, _st.get('de', 0)))
else:
    arrancar()
