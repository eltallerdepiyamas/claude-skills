# ui_pista.py — EN VIVO: LA PISTA (2026-12-01, UI_LAB). Abajo de TEMPO Y GOLPES:
#   [PAUSA / PLAY] [-10 s] [+10 s] [MARCAR 03 / MOVER MARCA 03 (12:40)] [SETLIST SIGUE  ON]
#   [════════ linea de tiempo de toda la pista: tocar / arrastrar = brincar · rayitas = donde empieza cada cancion ════]
# Solo sirve con Fuente = Archivo (ensayar sobre el set grabado); con audio en vivo la barra lo dice.
# Motor: builders/herramientas/setup_audio_pista.py (show/audio_pista). setup_ui.py lo corre despues de ui_envivo_bpm.py
# con sus globales (texto, pintar, barra_tactil, colores). Idempotente.
U = op('/project2/ui_perform')
SH = op('/project2/show')
PL = "op('/project2/show/audio_pista').module"
PIEZAS = ['lab_pista', 'btn_pista_play', 'btn_pista_atras', 'btn_pista_adelante', 'btn_pista_marcar', 'btn_pista_sigue',
          'pista_tl', 'pista_tl_fondo', 'pista_tl_txt', 'pista_tl_drag', 'uimod_pista']

MOD = r'''# uimod_pista — botones de LA PISTA en EN VIVO (lo escribe builders/herramientas/ui_pista.py)
def elegir(tipo, dato):
    if tipo != 'PISTA':
        return False
    s = op('/project2/show')
    m = s.op('audio_pista').module
    if dato == 'play':
        s.par.Audioplay = not s.par.Audioplay.eval()
    elif dato == 'atras':
        m.mover(-10)
    elif dato == 'adelante':
        m.mover(10)
    elif dato == 'marcar':
        m.marcar()
    elif dato == 'sigue':
        s.par.Pistasetlist = not s.par.Pistasetlist.eval()
    return True
'''

for n in PIEZAS:
    if U.op(n) is not None:
        U.op(n).destroy()

ancla = U.op('par_show_audio_golpes') or U.op('par_show_audio_nivel')
try:
    import json as _json
    with open(project.folder + '/proyecto.json', encoding='utf-8') as _f:
        PEDIDA = bool(_json.load(_f).get('pista', False))
except Exception:
    PEDIDA = False
if not PEDIDA:
    # escondida por default (2026-12-01): se pide por show con proyecto.json -> "pista": true. El motor (hub -> Audio ->
    # LA PISTA) sigue instalado.
    print('[--] ui_pista: escondida (proyecto.json -> "pista": true para verla en EN VIVO)')
elif SH.op('audio_pista') is None or ancla is None:
    print('[--] ui_pista: falta show/audio_pista (setup_audio_pista.py) o EN VIVO')
else:
    hay_setlist = SH.op('setlist_lib') is not None
    x, w = int(ancla.par.x.eval()), int(ancla.par.w.eval())
    tope = int(ancla.par.y.eval()) - 8
    hh, hb, ht = 18, 40, 44
    yh = tope - hh
    yb = yh - 4 - hb
    yt = max(4, yb - 6 - ht)
    hecho = []

    t = texto(U, 'lab_pista', x, yh, w, hh,
              "'LA PISTA' + ('' if absTime.frame < 0 or %s.es_archivo() else '   ·   solo con Fuente = Archivo (hub -> Audio)')" % PL,
              BG, 10, expr=True, tinta=TXT2)
    setp(t, ['alignx'], 'left')
    hecho.append(t)

    # botones: transporte a la izquierda; con setlist, MARCAR y SETLIST SIGUE
    anchos = [('play', 104), ('atras', 72), ('adelante', 72)]
    if hay_setlist:
        anchos += [('marcar', 0), ('sigue', 168)]
    fijo = sum(a for _n, a in anchos) + 4 * (len(anchos) - 1)
    bx = x
    for nom, a in anchos:
        a = a or max(80, w - fijo)
        if nom == 'play':
            b = texto(U, 'btn_pista_play', bx, yb, a, hb, "'PAUSA' if op('/project2/show').par.Audioplay else 'PLAY'", CTRL, 14, expr=True)
            pintar(b, "op('/project2/show').par.Audioplay", COL['SHOW'], tinta_on=BG)
        elif nom == 'atras':
            b = texto(U, 'btn_pista_atras', bx, yb, a, hb, '-10 s', CTRL, 14)
        elif nom == 'adelante':
            b = texto(U, 'btn_pista_adelante', bx, yb, a, hb, '+10 s', CTRL, 14)
        elif nom == 'marcar':
            b = texto(U, 'btn_pista_marcar', bx, yb, a, hb, PL + '.marcar_txt() if absTime.frame >= 0 else ""', CTRL, 13, expr=True)
        else:
            b = texto(U, 'btn_pista_sigue', bx, yb, a, hb,
                      "'SETLIST SIGUE  ' + ('ON' if op('/project2/show').par.Pistasetlist else 'OFF')", CTRL, 13, expr=True)
            pintar(b, "op('/project2/show').par.Pistasetlist", COL['SHOW'], tinta_on=BG)
        b.store('tipo', 'PISTA')
        b.store('dato', nom)
        hecho.append(b)
        bx += a + 4

    # linea de tiempo: tocar / arrastrar = brincar; las marcas las dibuja audio_pista.dibujar()
    hecho += barra_tactil(U, 'pista_tl', x, yt, w, ht, PL + '.norm() if absTime.frame >= 0 else 0', PL + '.tiempo() if absTime.frame >= 0 else ""',
                          [c * 0.45 for c in COL['SHOW']], TXT,
                          "m = op('/project2/show/audio_pista').module" + chr(10) + "    m.ir(u * m.largo())", size=14)

    d = U.create(textDAT, 'uimod_pista')
    d.text = MOD
    for o in hecho:
        o.tags.add('tab_show_audio')
    SH.op('audio_pista').module.dibujar()
    U.op('ui_lib').module.tab('show', U.fetch('tab_show', 'audio', search=False))
    print('[ok] EN VIVO: LA PISTA (%s) · %d marcas' % ('con setlist' if hay_setlist else 'sin setlist',
                                                        len(SH.op('audio_pista').module.marcas())))
