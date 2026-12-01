# auto_capa — ALTERNA SOLO los efectos de la segunda capa (chaser, barrido y los ledfx_* que vengan) encima del visual.
# Idempotente. Origen: Casa Bacardi x Corona Capital (2026-11-20). Apagado por default (Capaauto).
#
# Cada cuanto: cada N COMPASES con el BPM detectado (audio_tempo: el cambio cae justo en el 1 del compas) o cada N
# segundos (sin tempo, o si se elige). En segundos puede esperar al kick (maximo 1 s).
# Que pone: un efecto solo, combinaciones de dos o solo el visual; con led_slices a veces SOLO EFECTOS (sin visual) (cada opcion se prende / apaga en la pagina); nunca repite
# la anterior. Variar = cada vez que entra un efecto le cambia el patron (chaser) o la forma (barrido).
# Pagina Capa en el mismo COMP de los efectos (/project1/slices con led_slices; si no, /project1/led). Log: control/capa_log.txt
# Efectos que conoce: los TOP con tag 'ledfx' del COMP. Para uno nuevo: store('on_par', 'Xon') y opcional
# store('var_par', 'Xpatron') en su TOP (los de chaser / barrido ya vienen aqui en EFECTOS).
import json

EFECTOS = {'chaser_led': ('Chaseron', 'Chaserpatron', 'CHASER'), 'barrido_led': ('Barridoon', 'Barridoforma', 'BARRIDO'),
           'eq_led': ('Eqon', 'Eqmodo', 'EQ'), 'onda_led': ('Ondaon', 'Ondadesde', 'ONDA'),
           'cascada_led': ('Cascadaon', 'Cascadaorden', 'CASCADA'), 'giro_led': ('Giroon', 'Giromodo', 'GIRO'),
           'respira_led': ('Respiraon', 'Respiraforma', 'RESPIRA')}


def host():
    for p in ('/project1/slices', '/project1/led'):
        o = op(p)
        if o is not None and any(o.op(n) is not None for n in EFECTOS):
            return o
    return None


LIB = r'''# capa_lib — alterna los efectos de la segunda capa (lo escribe modulos/auto_capa/instalar.py; no editar aqui)
import math, random, time
H = me.parent()
EFECTOS = __EFECTOS__
LOG = project.folder + '/control/capa_log.txt'


def log(txt):
    try:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S  ') + txt + chr(10))
    except Exception:
        pass


def efectos():
    """[(nombre corto, Par on, Par variar o None)] de los ledfx que hay en este COMP."""
    out = []
    for o in sorted([o for o in H.children if o.isTOP and 'ledfx' in o.tags], key=lambda o: o.fetch('orden', 50, search=False)):
        on, var, nom = EFECTOS.get(o.name, (o.fetch('on_par', None, search=False), o.fetch('var_par', None, search=False),
                                            o.name.replace('_led', '').upper()))
        pon = getattr(H.par, on, None) if on else None
        if pon is None:
            continue
        incluir = getattr(H.par, 'Capa' + nom.lower(), None)
        if incluir is not None and not incluir.eval():
            continue
        out.append((nom, pon, getattr(H.par, var, None) if var else None))
    return out


def opciones():
    fx = efectos()
    ops = [[f] for f in fx]
    if H.par.Capaambos.eval():                    # combinaciones de dos (todos a la vez seria demasiado)
        ops += [[a, b] for k, a in enumerate(fx) for b in fx[k + 1:]]
    if H.par.Capanada.eval():
        ops.append([])
    return ops


def tempo():
    t = op('/project2/audio/tempo/tempo_lib')
    return t.module if t is not None else None


def st():
    d = H.fetch('capa', None, search=False)
    if d is None:
        d = {'actual': None, 'prox': 0.0, 'bloque': None, 'espera': 0.0}
        H.store('capa', d)
    return d


def elegir_pesado(lista):
    # v1.5: peso por efecto (Capapeso<efecto>, sin par = 1); combinaciones = promedio; solo visual = 1
    def w(o):
        if not o:
            return 1.0
        ps = [float(getattr(H.par, 'Capapeso' + f[0].lower()).eval()) if getattr(H.par, 'Capapeso' + f[0].lower(), None) is not None else 1.0 for f in o]
        return max(0.0, sum(ps) / len(ps))
    ws = [w(o) for o in lista]
    if sum(ws) <= 0:
        return random.choice(lista)
    r = random.random() * sum(ws)
    for o, x in zip(lista, ws):
        r -= x
        if r <= 0:
            return o
    return lista[-1]


def cambiar(motivo):
    d = st()
    ops = opciones()
    if not ops:
        return
    nombres = lambda o: '+'.join(f[0] for f in o) or 'SOLO VISUAL'
    candidatos = [o for o in ops if nombres(o) != d['actual']] or ops
    # v1.4: CUANTO EFECTO (Capacantidad 0-1; 1 = como antes). Con menos: mas veces solo el visual y casi sin
    # combinaciones de dos (la rampa por hora lo va subiendo, ver rampa_tick).
    q = float(H.par.Capacantidad.eval()) if getattr(H.par, 'Capacantidad', None) is not None else 1.0
    if getattr(H.par, 'Capaciclo', None) is not None and H.par.Capaciclo.eval():
        # v1.7 (modo demo): orden fijo, uno de cada uno: EQ, CHASER, ONDA, ... y SOLO VISUAL
        pref = ['EQ', 'CHASER', 'ONDA']
        seq = sorted([o for o in ops if len(o) == 1], key=lambda o: (pref.index(o[0][0]) if o[0][0] in pref else 9, o[0][0]))
        if [] in ops:
            seq.append([])
        d['ciclo'] = (d.get('ciclo', -1) + 1) % max(1, len(seq))
        elegido = seq[d['ciclo']]
    elif q < 0.999:
        fx1 = [o for o in candidatos if len(o) == 1]
        fx2 = [o for o in candidatos if len(o) >= 2]
        if random.random() > q:
            elegido = []
        elif fx2 and (random.random() < q * q or not fx1):
            elegido = random.choice(fx2)
        else:
            elegido = elegir_pesado(fx1 or candidatos)
    else:
        elegido = elegir_pesado(candidatos)
    prender = {f[0] for f in elegido}
    for nom, pon, pvar in efectos():
        on = nom in prender
        if on and not pon.eval() and H.par.Capavariar.eval() and pvar is not None and pvar.isMenu:
            otros = [n for n in pvar.menuNames if n != pvar.eval()]
            if pvar.name == 'Barridoforma' and getattr(H.par, 'Capabarridolineal', None) is not None and H.par.Capabarridolineal.eval():
                # solo barras: horizontal (sube de abajo a arriba) y vertical (corre de lado); sin diagonal ni circulo
                otros = [n for n in otros if n in ('horizontal', 'vertical')] or [n for n in pvar.menuNames if n in ('horizontal', 'vertical')]
            if pvar.name == 'Aromodo':          # ARO v3: solo las formas limpias (menos es mas)
                limpios = [n for n in pvar.menuNames if n in ('segmentos', 'marcas', 'trazo')]
                otros = [n for n in otros if n in limpios] or limpios
            if otros:
                pvar.val = random.choice(otros)
            if pvar.name == 'Eqmodo':          # EQ v2: orden de bandas y dos tintas al azar
                if getattr(H.par, 'Eqorden', None) is not None:
                    H.par.Eqorden.val = random.choice(H.par.Eqorden.menuNames)
                if getattr(H.par, 'Eqdostintas', None) is not None:
                    H.par.Eqdostintas = random.random() < 0.5
        if on and not pon.eval() and getattr(H.par, 'Capacolor', None) is not None and H.par.Capacolor.eval():
            pt = getattr(H.par, pon.name[:-2] + 'tinta', None)          # Barridoon -> Barridotinta, Eqon -> Eqtinta
            if pt is not None and pt.isMenu:
                otros = [n for n in pt.menuNames if n != pt.eval()]
                if otros:
                    pt.val = random.choice(otros)
        pon.val = on
    d['actual'] = nombres(elegido)
    sm = getattr(H.par, 'Salemezcla', None)          # QUE SALE de led_slices: a veces solo efectos (sobre color)
    if sm is not None and getattr(H.par, 'Capasoloefectos', None) is not None:
        solo = (H.par.Capasoloefectos.eval() and prender and not (prender & {'CASCADA', 'GIRO'})
                and random.random() < H.par.Capasoloprob.eval() * q)
        # v1.2: EQ sobre color solido (A o B al azar) y la luz del EQ en la otra tinta
        eqsol = prender == {'EQ'} and getattr(H.par, 'Capaeqsolido', None) is not None and H.par.Capaeqsolido.eval()
        # v1.3: el EQ tambien entra sobre el visual (Capaeqsolidoprob = que tan seguido va sobre color solido)
        if eqsol and getattr(H.par, 'Capaeqsolidoprob', None) is not None:
            eqsol = random.random() < H.par.Capaeqsolidoprob.eval()
        sm.val = 'efectos' if (solo or eqsol) else 'visual'
        if eqsol and getattr(H.par, 'Basetinta', None) is not None and getattr(H.par, 'Eqtinta', None) is not None:
            base = random.choice(['a', 'b'])
            H.par.Basetinta = base
            H.par.Eqtinta = 'b' if base == 'a' else 'a'
            d['actual'] += ' · SOBRE COLOR ' + base.upper()
        elif solo:
            d['actual'] += ' · SOLO EFECTOS'
    H.par.Capaestado = d['actual']
    log('%s -> %s' % (motivo, d['actual']))


def kick():
    m = op('/project2/audio/master_audio')
    try:
        return float(m['kick'].eval()) > 0.5
    except Exception:
        return False


def rampa_tick():
    # v1.4: sube Capacantidad con la hora del dia: Desde (h) -> Hasta (h), de Minimo a Maximo (curva suave).
    if getattr(H.par, 'Caparampa', None) is None or not H.par.Caparampa.eval():
        return
    lt = time.localtime()
    h = lt.tm_hour + lt.tm_min / 60.0
    a, b = float(H.par.Caparampadesde.eval()), float(H.par.Caparampahasta.eval())
    x = 0.0 if h <= a else 1.0 if h >= b or b <= a else (h - a) / (b - a)
    x = x * x * (3.0 - 2.0 * x)
    v = round(float(H.par.Caparampamin.eval()) + (float(H.par.Caparampamax.eval()) - float(H.par.Caparampamin.eval())) * x, 3)
    if abs(float(H.par.Capacantidad.eval()) - v) > 0.004:
        H.par.Capacantidad = v


def tick():
    d = st()
    if time.time() - d.get('t_rampa', 0.0) >= 5.0:
        d['t_rampa'] = time.time()
        rampa_tick()
    if not H.par.Capaauto.eval():
        d['bloque'] = None
        return
    if H.par.Capamodo.eval() == 'visual':
        # v1.6: un efecto (o ninguno) por visual; cambia cuando el piloto empieza el fundido al siguiente
        pl = op('/project2/show/piloto/piloto_lib')
        pd = pl.module.st() if pl is not None else {}
        tr = pd.get('trans')
        sw = op('/project2/switch2')
        obj = tr['c'][3] if tr else (int(sw.par.index.eval()) if sw is not None else 0)
        ahora = time.time()
        largo = max(10.0, float(H.par.Capavisualmax.eval())) if getattr(H.par, 'Capavisualmax', None) is not None else 50.0
        if d.get('vis') is None:
            d['vis'], d['t_vis'] = obj, ahora
            if d['actual'] is None:
                cambiar('arranque')
        elif obj != d['vis']:
            d['vis'], d['t_vis'] = obj, ahora
            cambiar('visual')
        elif ahora - d['t_vis'] > largo:
            d['t_vis'] = ahora + 1e9                 # una sola vez por visual largo
            cambiar('visual largo')
        H.store('capa_faltan', max(0.0, d['t_vis'] + largo - ahora) if d['t_vis'] < ahora + 1e8 else 0.0)
        return
    t = tempo()
    if H.par.Capamodo.eval() == 'compases' and t is not None:
        beats = 4.0 * max(1, int(H.par.Capacompases.eval()))
        b = math.floor(t.fase() / beats)
        if d['bloque'] is None:
            d['bloque'] = b
            if d['actual'] is None:
                cambiar('arranque')
        elif b < d['bloque']:
            d['bloque'] = b                  # el tempo corrigio la fase hacia atras: no es un compas nuevo
        elif b > d['bloque']:
            d['bloque'] = b
            minimo = 0.5 * beats * 60.0 / max(1.0, t.bpm())     # una correccion de fase no dispara dos cambios seguidos
            if time.time() - d.get('t_ult', 0.0) >= minimo:
                d['t_ult'] = time.time()
                cambiar('compas')
        faltan = (beats - (t.fase() % beats)) * 60.0 / max(1.0, t.bpm())
    else:
        ahora = time.time()
        if d['prox'] <= 0 or d['actual'] is None:
            d['prox'] = ahora + float(H.par.Capacada.eval())
            if d['actual'] is None:
                cambiar('arranque')
        if ahora >= d['prox']:
            if H.par.Capakick.eval() and not kick():
                d['espera'] = d['espera'] or ahora
                if ahora - d['espera'] < 1.0:
                    return
            d['espera'] = 0.0
            d['prox'] = ahora + float(H.par.Capacada.eval())
            cambiar('tiempo')
        faltan = max(0.0, d['prox'] - ahora)
    H.store('capa_faltan', faltan)


def siguiente():
    d = st()
    d['prox'] = time.time() + float(H.par.Capacada.eval())
    cambiar('boton')


def estado_txt():
    if not H.par.Capaauto.eval():
        return 'apagada'
    f = H.fetch('capa_faltan', 0.0, search=False)
    return '%s · cambia en %d:%02d' % (st()['actual'] or '-', f // 60, f % 60)
'''

H = host()
if H is None:
    print('[fallo] auto_capa: no hay efectos de segunda capa: instala antes ledfx_chaser / ledfx_barrido (en led_slices)')
else:
    exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read())
    pg = next((g for g in H.customPages if g.name == 'Capa'), None) or H.appendCustomPage('Capa')

    def tog(n, label, v):
        if not hasattr(H.par, n):
            p = pg.appendToggle(n, label=label)[0]
            p.default = v
            p.val = v
        return getattr(H.par, n)

    def num(n, label, v, lo, hi):
        if not hasattr(H.par, n):
            p = pg.appendInt(n, label=label)[0]
            p.default = v
            p.val = v
        p = getattr(H.par, n)
        p.normMin, p.normMax, p.clampMin, p.min = lo, hi, True, lo
        return p

    tog('Capaauto', 'Alternar efectos solo', False)
    if not hasattr(H.par, 'Capasiguiente'):
        pg.appendPulse('Capasiguiente', label='Siguiente ya')
    if not hasattr(H.par, 'Capamodo'):
        p = pg.appendMenu('Capamodo', label='Cambia cada')[0]
        p.menuNames = ['compases', 'segundos']
        p.menuLabels = ['N compases (BPM detectado)', 'N segundos']
    num('Capacompases', 'Compases (4 tiempos)', 8, 1, 64)
    num('Capacada', 'Segundos', 30, 5, 600)
    tog('Capakick', 'En segundos: esperar el kick', True)
    NOMBRES = {'CHASER': 'Chaser', 'BARRIDO': 'Barrido', 'EQ': 'EQ de bocinas', 'ONDA': 'Onda de kick',
               'CASCADA': 'Cascada de tiempo', 'GIRO': 'Giro por bocina', 'RESPIRA': 'Respiracion'}
    hay = [v[2] for n, v in EFECTOS.items() if H.op(n) is not None]
    for nom in hay:
        tog('Capa' + nom.lower(), 'Incluir ' + NOMBRES.get(nom, nom.capitalize()), True)
    tog('Capaambos', 'Incluir combinaciones de dos', True)
    H.par.Capaambos.label = 'Incluir combinaciones de dos'
    tog('Capanada', 'Incluir solo el visual (sin efecto)', False)
    tog('Capavariar', 'Variar patron / forma al entrar', True)
    tog('Capacolor', 'Cambiar color al entrar (A / B / blanco)', True)           # v1.1 (2026-11-20)
    if hasattr(H.par, 'Salemezcla') and hasattr(H.par, 'Eqon'):
        tog('Capaeqsolido', 'EQ sobre color solido (A o B; EQ en la otra)', True)   # v1.2
        if not hasattr(H.par, 'Capaeqsolidoprob'):                                  # v1.3
            p = pg.appendFloat('Capaeqsolidoprob', label='EQ sobre color: que tan seguido (0-1; resto sobre visual)')[0]
            p.default, p.val = 0.5, 0.5
        H.par.Capaeqsolidoprob.normMin, H.par.Capaeqsolidoprob.normMax = 0.0, 1.0
    if hasattr(H.par, 'Barridoforma'):
        tog('Capabarridolineal', 'Barrido solo barras: abajo-arriba y de lado', True)
    extra_que = []
    if hasattr(H.par, 'Salemezcla'):                 # led_slices con QUE SALE
        tog('Capasoloefectos', 'Incluir solo efectos (sin visual, sobre color)', True)
        if not hasattr(H.par, 'Capasoloprob'):
            p = pg.appendFloat('Capasoloprob', label='Solo efectos: que tan seguido (0-1)')[0]
            p.default, p.val = 0.3, 0.3
        H.par.Capasoloprob.normMin, H.par.Capasoloprob.normMax = 0.0, 1.0
        extra_que = ['Capasoloefectos', 'Capasoloprob']
    # v1.4 (2026-11-21): cuanto efecto + rampa por hora (pocos efectos al abrir, mas al anochecer)
    def flo(n, label, v, lo, hi):
        if not hasattr(H.par, n):
            p = pg.appendFloat(n, label=label)[0]
            p.default = v
            p.val = v
        p = getattr(H.par, n)
        p.normMin, p.normMax, p.clampMin, p.min, p.clampMax, p.max = lo, hi, True, lo, True, hi
        return p
    flo('Capacantidad', 'Cuanto efecto (0-1; 1 = siempre algun efecto)', 1.0, 0.0, 1.0)
    tog('Caparampa', 'Subir efectos con la hora', False)
    flo('Caparampadesde', 'Desde (hora, 24 h)', 15.0, 0.0, 24.0)
    flo('Caparampahasta', 'Hasta (hora, 24 h)', 19.0, 0.0, 24.0)
    flo('Caparampamin', 'Cuanto efecto al empezar', 0.3, 0.0, 1.0)
    flo('Caparampamax', 'Cuanto efecto al final', 1.0, 0.0, 1.0)
    if not hasattr(H.par, 'Capaestado'):
        pg.appendStr('Capaestado', label='Ahora')
    H.par.Capaestado.readOnly = True
    secciones(H, 'Capa', [
        ('Hcapa', 'ALTERNAR EFECTOS (SEGUNDA CAPA)', ['Capaauto', 'Capasiguiente']),
        ('Hcaritmo', 'RITMO', ['Capamodo', 'Capacompases', 'Capacada', 'Capakick']),
        ('Hcaque', 'QUE ALTERNA', ['Capa' + n.lower() for n in hay]
                                  + ['Capaambos', 'Capanada', 'Capavariar', 'Capacolor', 'Capabarridolineal', 'Capaeqsolido'] + (['Capaeqsolidoprob'] if hasattr(H.par, 'Capaeqsolidoprob') else []) + extra_que),
        ('Hcacant', 'CUANTO EFECTO', ['Capacantidad', 'Caparampa', 'Caparampadesde', 'Caparampahasta', 'Caparampamin', 'Caparampamax']),
        ('Hcalectura', 'LECTURA', ['Capaestado']),
    ])
    orden_paginas(H, ['Salida', 'Efectos', 'Capa', 'Chaser', 'Barrido', 'EQ', 'Onda', 'Cascada', 'Giro', 'Respira', 'Slices', 'LED', 'Banner'])

    lib = H.op('capa_lib') or H.create(textDAT, 'capa_lib')
    lib.text = LIB.replace('__EFECTOS__', repr(EFECTOS))
    lib.nodeX, lib.nodeY = 1200, 350
    H.unstore('capa')
    ex = H.op('capa_exec') or H.create(executeDAT, 'capa_exec')
    ex.nodeX, ex.nodeY = 1400, 350
    ex.par.framestart = True
    ex.par.active = True
    ex.text = '\n'.join(['# alterna los efectos de la segunda capa (capa_lib)', 'def onFrameStart(frame):',
                         '    if frame % 6 == 0:', "        op('capa_lib').module.tick()", '    return', ''])
    pp = H.op('capa_pulso') or H.create(parameterexecuteDAT, 'capa_pulso')
    pp.nodeX, pp.nodeY = 1600, 350
    pp.par.op = H.path
    pp.par.pars = 'Capasiguiente'
    pp.par.onpulse = True
    pp.text = '\n'.join(['def onPulse(par):', "    op('capa_lib').module.siguiente()", '    return', ''])
    print('[ok] auto_capa en %s · efectos: %s · %s' % (H.path, [e[0] for e in lib.module.efectos()],
                                                      'PRENDIDA' if H.par.Capaauto.eval() else 'apagada (Capaauto)'))
