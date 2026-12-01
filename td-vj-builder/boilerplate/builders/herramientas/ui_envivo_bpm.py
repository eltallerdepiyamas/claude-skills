# ui_envivo_bpm.py — EN VIVO: abajo de Nivel, fila TEMPO (BPM grande + si es detectado o manual) con dos luces KICK y
# SNARE que prenden en cada golpe, y debajo los umbrales de golpe (hub -> Audio -> GOLPES) para ajustarlos con la musica.
# setup_ui.py lo corre al final (antes de ui_orden_show.py). Idempotente.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
S = "op('/project2/show')"
MA = "op('/project2/audio/master_audio')"
ACENTO, CTRL, TXT, TXT2, BG = (0.25, 0.78, 0.85), (0.17, 0.17, 0.18), (0.93, 0.93, 0.95), (0.60, 0.61, 0.64), (0.07, 0.07, 0.08)
LUZ = {'kick': (1.0, 0.20, 0.35), 'snare': (0.80, 0.40, 1.0)}      # mismos colores que las barras

TAP_MOD = r'''# uimod_tempo — TAP TEMPO en EN VIVO (lo escribe builders/herramientas/ui_envivo_bpm.py)
# Picar el BPM al ritmo: 4 toques = un compas (TAP 1 · 2 · 3 · 4, pedido del usuario 2026-12-01); al 4o, Tempomanual =
# promedio y Tempoauto = OFF; mas toques lo afinan (ultimos 8). Una pausa de 2 s empieza de nuevo.
S = '/project2/show'
COMPAS = 4


def _taps():
    return parent().fetch('tap_tiempos', [], search=False)


def tap():
    t = absTime.seconds
    prev = _taps()
    ts = (prev + [t])[-8:] if prev and t - prev[-1] < 2.0 else [t]
    parent().store('tap_tiempos', ts)
    if len(ts) >= COMPAS:
        dif = [b - a for a, b in zip(ts, ts[1:])]
        bpm = 60.0 / max(0.05, sum(dif) / len(dif))
        while bpm < 60:
            bpm *= 2
        while bpm > 200:
            bpm /= 2
        s = op(S)
        s.par.Tempomanual = round(bpm, 1)
        s.par.Tempoauto = False


def tap_txt():
    """Mientras se marca el compas: 'TAP  ● ● ○ ○' (cada toque prende un punto; al 4o ya es el BPM)."""
    ts = _taps()
    if ts and absTime.seconds - ts[-1] < 2.0 and len(ts) < COMPAS:
        return 'TAP   ' + ' '.join('●' if i < len(ts) else '○' for i in range(COMPAS))
    return ''


def elegir(tipo, dato):
    if tipo == 'TAP':
        tap()
    elif tipo == 'TAPAUTO':
        op(S).par.Tempoauto = True
        parent().store('tap_tiempos', [])
    else:
        return False
    return True
'''


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    o.unstore('tipo')
    return o


def color(o, pre, rgb):
    for k, c in enumerate('rgb'):
        p = getattr(o.par, pre + c)
        p.expr = ''
        p.mode = ParMode.CONSTANT
        p.val = rgb[k]


def letra(o, tam):
    for fs in ('fontsizex', 'fontsize'):
        if hasattr(o.par, fs):
            setattr(o.par, fs, tam)
            return


niv = U.op('par_show_audio_nivel') if U is not None else None
if niv is None or not hasattr(op('/project2/show').par, 'Tempobpm'):
    print('[--] ui_envivo_bpm: falta EN VIVO o el modulo audio_tempo')
else:
    x, w = int(niv.par.x.eval()), int(niv.par.w.eval())
    tope = int(niv.par.y.eval()) - 6
    plantilla = U.op('btn_thumbs')
    hecho = []
    # titulo de seccion
    t = copia(plantilla, 'lab_envivo_tempo')
    t.par.x, t.par.y, t.par.w, t.par.h = x, tope - 20, w, 20
    t.par.text = 'TEMPO Y GOLPES'
    color(t, 'bgcolor', BG)
    color(t, 'fontcolor', TXT2)
    letra(t, 10)
    if hasattr(t.par, 'alignx'):
        t.par.alignx = 'left'
    hecho.append(t)
    fila = tope - 20 - 50
    # BPM grande = TAP TEMPO (2026-12-01): picarlo al ritmo; desde el 3er toque pasa a manual con el promedio.
    # AUTO (a su lado) = regresa al BPM detectado. El toque pasa por th_click (btn_*) -> uimod_tempo.
    if U.op('lab_envivo_bpm') is not None:
        U.op('lab_envivo_bpm').destroy()
    m = U.op('uimod_tempo') or U.create(textDAT, 'uimod_tempo')
    m.text = TAP_MOD
    wa = 74
    b = copia(plantilla, 'btn_envivo_bpm')
    b.par.x, b.par.y, b.par.w, b.par.h = x, fila, w // 2 - 8 - wa, 48
    bpm = "(%s.par.Tempobpm.eval() if %s.par.Tempoauto.eval() else %s.par.Tempomanual.eval())" % (S, S, S)
    # corto (cabe junto a AUTO): '123 BPM  ·  61 %' detectado (con su confianza) · '124 BPM  ·  TAP' marcado a mano
    b.par.text.expr = ("op('uimod_tempo').module.tap_txt() or ('%%d BPM  ·  %%s' %% (round(%s), '%%d %%%%' %% "
                       "round(100 * %s.par.Tempoconf.eval()) if %s.par.Tempoauto.eval() else 'TAP'))") % (bpm, S, S)
    b.par.text.mode = ParMode.EXPRESSION
    color(b, 'bgcolor', CTRL)
    color(b, 'fontcolor', TXT)
    letra(b, 20)
    b.store('tipo', 'TAP'); b.store('dato', '')
    hecho.append(b)
    a = copia(plantilla, 'btn_envivo_auto')
    a.par.x, a.par.y, a.par.w, a.par.h = x + w // 2 - 4 - wa, fila, wa, 48
    a.par.text = 'AUTO'
    on = "%s.par.Tempoauto.eval()" % S
    for k, c in enumerate('rgb'):
        p = getattr(a.par, 'bgcolor' + c)
        p.expr = '%g if %s else %g' % (ACENTO[k] * 0.55, on, CTRL[k])
        p.mode = ParMode.EXPRESSION
        p = getattr(a.par, 'fontcolor' + c)
        p.expr = '%g if %s else %g' % (TXT[k], on, TXT2[k])
        p.mode = ParMode.EXPRESSION
    letra(a, 13)
    a.store('tipo', 'TAPAUTO'); a.store('dato', '')
    hecho.append(a)
    # luces KICK / SNARE
    lw = (w - (w // 2) - 4) // 2
    for i, nom in enumerate(('kick', 'snare')):
        l = copia(plantilla, 'lab_envivo_' + nom)
        l.par.x, l.par.y, l.par.w, l.par.h = x + w // 2 + i * (lw + 4), fila, lw, 48
        l.par.text = nom.upper()
        on = "(%s[%r].eval() >= 0.5 if %s is not None and %s.chan(%r) is not None else False)" % (MA, nom, MA, MA, nom)
        for k, c in enumerate('rgb'):
            p = getattr(l.par, 'bgcolor' + c)
            p.expr = '%g if %s else %g' % (LUZ[nom][k], on, CTRL[k])
            p.mode = ParMode.EXPRESSION
            p = getattr(l.par, 'fontcolor' + c)
            p.expr = '%g if %s else %g' % (BG[k], on, TXT2[k])
            p.mode = ParMode.EXPRESSION
        letra(l, 14)
        hecho.append(l)
    # umbrales (hub -> Audio -> GOLPES)
    pc = U.op('par_show_audio_golpes')
    if pc is not None:
        pc.destroy()
    pc = U.copy(niv, name='par_show_audio_golpes')
    pc.par.parscope = 'Hgolpes Kickumbral Snareumbral' if hasattr(op('/project2/show').par, 'Snareumbral') else 'Tempoauto Tempomanual'
    pc.par.x, pc.par.w = x, w
    pc.par.h = 84
    pc.par.y = max(4, fila - 4 - 84)
    for o in hecho:
        o.tags.add('tab_show_audio')
    U.op('ui_lib').module.tab('show', U.fetch('tab_show', 'audio', search=False))
    print('[ok] EN VIVO: BPM + luces KICK/SNARE + umbrales de golpe')
