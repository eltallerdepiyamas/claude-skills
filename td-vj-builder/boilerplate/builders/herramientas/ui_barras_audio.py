# ui_barras_audio.py — AUDIO EN VIVO: boton BARRAS que cambia la onda + bandas por BARRAS VERTICALES grandes, una por canal de
# /project2/audio/master_audio (low, mid, high, kick, snare...). setup_ui.py lo corre al final. Idempotente.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
MA = '/project2/audio/master_audio'
ACENTO, CTRL, TXT2, BG = (0.25, 0.78, 0.85), (0.17, 0.17, 0.18), (0.60, 0.61, 0.64), (0.07, 0.07, 0.08)
COLS = {'low': (1.0, 0.45, 0.10), 'mid': (1.0, 0.75, 0.10), 'high': (0.30, 0.80, 1.0), 'kick': (1.0, 0.20, 0.35),
        'snare': (0.80, 0.40, 1.0)}
FUERA = ('smsd', 'fmsd', 'spectralCentroid')      # analisis tecnico: no dice nada en show
NOMBRES = {'low': 'LOW', 'mid': 'MID', 'high': 'HIGH', 'kick': 'KICK', 'snare': 'SNARE',
           'rythm': 'RHYTHM'}                   # en ingles, como se dicen en cabina (pedido del usuario 2026-12-01)
ON = "op('/project2/ui_perform').fetch('barras_vert', False, search=False)"

MOD = '''# uimod_barras — boton BARRAS de AUDIO EN VIVO (lo escribe builders/herramientas/ui_barras_audio.py)
def elegir(tipo, dato):
    if tipo != 'BARRASVERT':
        return False
    u = op('/project2/ui_perform')
    u.store('barras_vert', not u.fetch('barras_vert', False, search=False))
    return True
'''

o1, o2 = (U.op('onda_vivo'), U.op('bandas_vivo')) if U is not None else (None, None)
if o1 is None or o2 is None or op(MA) is None:
    print('[--] ui_barras_audio: falta AUDIO EN VIVO o master_audio')
else:
    if U.fetch('barras_vert', None, search=False) is None:
        U.store('barras_vert', True)     # abre en BARRAS (la vista limpia); ONDA es el visor crudo de TD
    d = U.op('uimod_barras') or U.create(textDAT, 'uimod_barras')
    d.text = MOD
    d.nodeX, d.nodeY = -600, -900
    for n in ('barras_vivo', 'btn_barras_vert'):
        if U.op(n) is not None:
            U.op(n).destroy()
    x, w = o2.par.x.eval(), o2.par.w.eval()
    y0 = o2.par.y.eval()
    h = o1.par.y.eval() + o1.par.h.eval() - y0
    c = U.create(containerCOMP, 'barras_vivo')
    c.par.x, c.par.y, c.par.w, c.par.h = x, y0, w, h
    for k, ch in enumerate('rgb'):
        getattr(c.par, 'bgcolor' + ch).val = BG[k]
    c.par.bgalpha = 1
    c.par.opacity.expr = '1.0 if %s else 0.0' % ON
    c.par.layer = 5        # encima de ONDA (0), debajo de los paneles de Titulos / Setlist (10): antes 20 los tapaba
    chans = [ch.name for ch in op(MA).chans() if ch.name not in FUERA]
    n = len(chans)
    bw = (w - 8 - (n - 1) * 6) // n
    alto = h - 30 - 30                   # arriba queda libre para el boton ONDA (antes tapaba la ultima barra)
    for i, nom in enumerate(chans):
        bx = 4 + i * (bw + 6)
        fondo = c.create(containerCOMP, 'riel_%s' % nom)
        fondo.par.x, fondo.par.y, fondo.par.w, fondo.par.h = bx, 22, bw, alto
        for k, ch in enumerate('rgb'):
            getattr(fondo.par, 'bgcolor' + ch).val = CTRL[k]
        fondo.par.bgalpha = 1
        b = c.create(containerCOMP, 'barra_%s' % nom)
        b.par.x, b.par.y, b.par.w = bx, 22, bw
        b.par.h.expr = "max(1, int(min(1.0, max(0.0, op(%r)[%r].eval())) * %d))" % (MA, nom, alto)
        col = COLS.get(nom, ACENTO)
        for k, ch in enumerate('rgb'):
            getattr(b.par, 'bgcolor' + ch).val = col[k]
        b.par.bgalpha = 1
        b.par.layer = 5                  # encima del riel
        t = c.create(textCOMP, 'lab_%s' % nom)
        t.par.x, t.par.y, t.par.w, t.par.h = bx - 3, 2, bw + 6, 18
        t.par.text = NOMBRES.get(nom, nom.upper()[:7])
        for fs in ('fontsizex', 'fontsize'):
            if hasattr(t.par, fs):
                setattr(t.par, fs, 10)
                break
        for k, ch in enumerate('rgb'):
            getattr(t.par, 'bgcolor' + ch).val = BG[k]
            getattr(t.par, 'fontcolor' + ch).val = TXT2[k]
        t.par.bgalpha = 1
    bt = U.copy(U.op('btn_thumbs'), name='btn_barras_vert')
    for tg in list(bt.tags):
        bt.tags.remove(tg)
    bt.par.x, bt.par.y, bt.par.w, bt.par.h = x + w - 96, o1.par.y.eval() + o1.par.h.eval() - 26, 92, 24
    bt.par.layer = 6
    bt.par.text.expr = "('ONDA' if %s else 'BARRAS') if absTime.frame >= 0 else ''" % ON
    bt.par.text.mode = ParMode.EXPRESSION
    bt.store('tipo', 'BARRASVERT')
    bt.store('dato', '')
    for o in (c, bt):
        o.tags.add('tab_show_audio')
    U.op('ui_lib').module.tab('show', U.fetch('tab_show', 'hub', search=False))
    print('[ok] AUDIO EN VIVO: boton BARRAS (verticales, %d canales)' % n)
