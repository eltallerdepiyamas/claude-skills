# setup_fxg_audio.py — FX GLOBALES con AUDIO (CIRCUIT B. = glitch, FEEDBACK, VVEB). Idempotente.
#   Cada FX: pagina Audio con AUDIO on/off (apagado por default) y Cantidad. Lo que mueve:
#     CIRCUIT B.  snare -> Amount · kick -> Vstep · agudos -> Amount2      (golpe de glitch en el snare)
#     FEEDBACK    bajos -> Valuemult · medios -> Hueoffset                   (la estela crece con el bajo)
#     VVEB        kick -> Zoom · bajos -> Delay · agudos -> Hue · snare -> Rotacion
#   El audio SUMA encima de donde este el parametro: perillas, MIDI Mix y Stream Deck siguen mandando (si alguien mueve
#   el parametro, esa es la nueva base). Apagar el audio lo regresa a su base. Tambien sigue a show.Reaccion.
#   Motor: /project2/show/fxg_audio (Execute DAT, cada cuadro; sin AUDIO prendido no hace nada).
#   La UI (pestana FX GLOBALES) muestra la pagina Audio de cada FX; el Stream Deck XL: tecla AUDIO + perilla 6 = Cantidad.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
S = op('/project2/show')

MAPA = {   # clave: (comp con los pars, comp donde va la pagina Audio, prefijo de pars de audio, [(canal, par, peso)], titulo)
    'cb': ('/project1/curcuitBending1', '/project1/curcuitBending1', 'Audio',
           [('snare', 'Amount', 0.5), ('kick', 'Vstep', 0.3), ('high', 'Amount2', 0.3)],
           'SNARE > AMOUNT  ·  KICK > VSTEP  ·  HIGH > AMOUNT2'),
    'fb': ('/project1/feedback_HSV1', '/project1/feedback_HSV1', 'Audio',
           [('low', 'Valuemult', 0.15), ('mid', 'Hueoffset', 0.2)],
           'LOW > VALUEMULT  ·  MID > HUEOFFSET'),
    'vveb': ('/project2/show', '/project2/show', 'Vvebaudio',
             [('kick', 'Vvebzoom', 0.15), ('low', 'Vvebdelaytime', 0.2), ('high', 'Vvebhue', 0.15), ('snare', 'Vvebrotation', 0.05)],
             'KICK > ZOOM  ·  LOW > DELAY  ·  HIGH > HUE  ·  SNARE > ROTACION'),
}


def pagina(comp, nombre_pag, pref, titulo):
    pg = next((p for p in comp.customPages if p.name == nombre_pag), None) or comp.appendCustomPage(nombre_pag)
    if not hasattr(comp.par, pref + 'h'):
        pg.appendHeader(pref + 'h', label='AUDIO')
    getattr(comp.par, pref + 'h').label = 'AUDIO  ·  ' + titulo
    if not hasattr(comp.par, pref + 'on'):
        p = pg.appendToggle(pref + 'on', label='AUDIO (con la musica)')[0]
        p.default, p.val = False, False
    if not hasattr(comp.par, pref + 'cant'):
        p = pg.appendFloat(pref + 'cant', label='Cantidad')[0]
        p.normMin, p.normMax, p.min, p.max, p.clampMin, p.clampMax = 0, 1, 0, 1, True, True
        p.default, p.val = 0.5, 0.5


hechos = []
for k, (pars_op, pag_op, pref, mapa, titulo) in MAPA.items():
    c = op(pag_op)
    if c is None or op(pars_op) is None:
        print('[--] fxg_audio: no esta', k)
        continue
    pagina(c, 'VVebaudio' if k == 'vveb' else 'Audio', pref, titulo)
    hechos.append(k)

MOTOR = '''# fxg_audio — FX GLOBALES con audio (lo escribe builders/herramientas/setup_fxg_audio.py; no editar aqui)
MA = '/project2/audio/master_audio'
MAPA = %r
SUBE, BAJA = 0.6, 0.15            # suavizado por cuadro: entra rapido, sale despacio
EST = {}                          # (clave, par) -> [base, ultimo escrito, offset suavizado]


def _ch(m, n):
    c = m[n] if m is not None else None
    return float(c.eval()) if c is not None else 0.0


def cuadro():
    s = op('/project2/show')
    m = op(MA)
    r = float(s.par.Reaccion.eval()) if hasattr(s.par, 'Reaccion') else 1.0
    for k, (pars_op, pag_op, pref, mapa, _t) in MAPA.items():
        c, cp = op(pars_op), op(pag_op)
        if c is None or cp is None or not hasattr(cp.par, pref + 'on'):
            continue
        on = bool(getattr(cp.par, pref + 'on').eval())
        amt = float(getattr(cp.par, pref + 'cant').eval())
        for ch, pn, w in mapa:
            p = getattr(c.par, pn, None)
            for _ in range(4):                                # ligado a otro par (CIRCUIT B.): se escribe el maestro
                m2 = p.bindMaster if p is not None and p.mode == ParMode.BIND else None
                if m2 is None or not hasattr(m2, 'owner'):
                    break
                p = m2
            if p is None or p.mode != ParMode.CONSTANT:
                continue
            key = (k, pn)
            cur = float(p.eval())
            e = EST.get(key)
            if e is None:
                e = [cur, cur, 0.0]
            elif abs(cur - e[1]) > 1e-6:                      # alguien movio el parametro: esa es la nueva base
                e = [cur, cur, e[2]]
            meta = (w * amt * r * _ch(m, ch) * ((p.normMax - p.normMin) or 1.0)) if on else 0.0
            e[2] += (meta - e[2]) * (SUBE if meta > e[2] else BAJA)
            if not on and abs(e[2]) < 1e-4:
                e[2] = 0.0
            v = e[0] + e[2]
            if p.clampMin: v = max(v, p.min)
            if p.clampMax: v = min(v, p.max)
            if abs(v - cur) > 1e-7:
                p.val = v
            e[1] = float(p.eval())
            EST[key] = e
''' % (MAPA,)

TICK = '''def onFrameStart(frame):
    op('fxg_audio_lib').module.cuadro()
    return
'''
lib = S.op('fxg_audio_lib') or S.create(textDAT, 'fxg_audio_lib')
lib.text = MOTOR
lib.nodeX, lib.nodeY = -400, -1600
ex = S.op('fxg_audio') or S.create(executeDAT, 'fxg_audio')
ex.text = TICK
ex.par.framestart = True
ex.par.active = True
ex.nodeX, ex.nodeY = -200, -1600
print('[ok] FX GLOBALES con audio:', hechos, '(apagado; AUDIO en cada FX)')
