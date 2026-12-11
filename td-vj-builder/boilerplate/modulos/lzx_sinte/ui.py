# lzx_sinte/ui.py — vista MIDI MIX en la columna VISUAL de la UI de perform (2026-12-02, pedido del usuario: "verlo
# visualmente en la UI, ligado al MIDI, de referencia"). Idempotente; la corre modulos.py (ui) al final de setup_ui.py.
# Sirve para TODOS los instrumentos (bases con sinte_ctl: MAINBOW, RUTT/ETRA): muestra el que este al aire.
#   - Tercera vista de la columna VISUAL junto a PARAMETROS / EN VIVO: MIDI MIX. Sale solo con un instrumento AL AIRE.
#   - Al salir al aire la columna se pasa sola a MIDI MIX; al salir del aire regresa a PARAMETROS.
#   - Arriba: el MAPA DEL MIDI MIX en vivo (base/mapa_midimix, lo dibuja mapa.py: que hace cada perilla, su valor,
#     lo que se movio se ilumina y si el MIDI Mix esta mandando). Abajo: preset anterior / nombre / siguiente · ALEATORIO
#     (los mismos que BANK < > y SOLO del aparato) · INFO · MAPA GRANDE.
#   - MAPA GRANDE (2026-12-10): abre el mapa del instrumento al aire en una ventana aparte (1312 x 704), que tambien
#     se toca. Otra vez = la cierra. Al cambiar de instrumento la ventana abierta lo sigue.
#   - INFO (2026-12-10, pedido del usuario: "una pestana de instrucciones, leer el md directo en Touch"): abre un panel
#     con el INFO.md del instrumento al aire (que es, para empezar, que mover, ojo). Se lee del archivo cada vez que
#     se abre: editar el .md y volver a abrir. Tocar el panel o INFO lo cierra; cambiar de visual o de vista tambien.
U = op('/project2/ui_perform')
INST = [b for b in op('/project2').findChildren(name='base*', depth=1)
        if b.op('sinte_ctl') is not None and b.op('mapa_midimix') is not None]
SB = INST[0] if INST else None
SW = op('/project2/switch2')


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    for k in ('vista_de', 'tipo', 'dato', 'vista_toca'):
        o.unstore(k)
    return o


def constante(o, **vals):
    for n, v in vals.items():
        p = getattr(o.par, n)
        p.expr = ''
        p.mode = ParMode.CONSTANT
        p.val = v


ok = (U is not None and SB is not None and SW is not None and U.op('btn_vista_visual_param') is not None
      and U.op('uimod_sliders') is not None and SB.op('mapa_midimix') is not None)
if not ok:
    print('[--] lzx_sinte/ui: falta la UI de perform, el SINTE o su mapa; nada que hacer')
else:
    def entrada(b):
        k = b.fetch('entrada_switch2', -1, search=False)
        if k < 0:                               # por si no lo guardo: la entrada del switch que lleva a la base
            for i, src in enumerate(SW.inputs):
                if src.path.startswith(b.path + '/') or src.parent() == b:
                    return i
        return k
    KS = {entrada(b): b.path for b in INST}
    KS.pop(-1, None)
    k = list(KS)[0] if KS else -1
    AIRE = "(int(op('/project2/switch2').par.index) in %r)" % ((tuple(KS) or (-1,)),)
    # el instrumento al aire (o el primero): expresion que da su ruta
    DE = "%r.get(int(op('/project2/switch2').par.index), %r)" % (KS, SB.path)

    # 1 · tres pestanas: PARAMETROS · EN VIVO · SINTE (la tercera solo al aire)
    pa, vi = U.op('btn_vista_visual_param'), U.op('btn_vista_visual_vivo')
    tit = U.op('tit_visual')                              # el ancho de la columna sale del titulo (no de las
    x0, W = int(tit.par.x.eval()), int(tit.par.w.eval())  # pestanas, que esta misma funcion cambia: idempotente)
    t2 = (W - 4) // 2                                     # dos pestanas como las deja setup_ui (311 · 313)
    t3 = (W - 4) // 3
    pa.par.x.expr = ''
    pa.par.x = x0
    pa.par.w.expr = '%d if %s else %d' % (t3, AIRE, t2)
    vi.par.x.expr = '%d if %s else %d' % (x0 + t3 + 2, AIRE, x0 + t2 + 2)
    vi.par.w.expr = '%d if %s else %d' % (t3, AIRE, W - t2 - 2)
    st = copia(pa, 'btn_vista_visual_sinte')
    st.par.text = 'MIDI MIX'                    # no SINTE: hay mas de un instrumento (MAINBOW, RUTT/ETRA)
    st.store('tipo', 'VISTA')
    st.store('dato', 'VISUAL:sinte')
    for p in st.pars():
        if p.mode == ParMode.EXPRESSION and "== 'param'" in p.expr:
            p.expr = p.expr.replace("== 'param'", "== 'sinte'")
    constante(st, x=x0 + 2 * (t3 + 2), w=W - 2 * (t3 + 2))
    st.par.display.expr = AIRE

    # 2 · el mapa del MIDI Mix (misma proporcion que el dibujo 1640 x 880)
    zona_top = pa.par.y.eval() - 6                        # debajo de las pestanas
    fila_h = 56
    mh = min(int(W * 880 / 1640), zona_top - 10 - fila_h - 8)
    mw = int(mh * 1640 / 880)
    mp = copia(U.op('prev_visual'), 'sinte_mapa')
    constante(mp, x=x0 + (W - mw) // 2, y=zona_top - mh, w=mw, h=mh)
    mp.par.top.expr = DE + " + '/mapa_midimix'"
    mp.store('vista_de', ('VISUAL', 'sinte'))
    mp.store('vista_toca', False)
    # 2b · el mapa SE TOCA (2026-12-10, pedido del usuario: "si le doy clic a algo, que jale"): zona de toque vacia
    # encima del dibujo (como las barras EN VIVO). Perilla = arrastrar arriba / derecha sube; fader = donde se toca;
    # MUTE / REC ARM = un toque. Hace lo mismo que el aparato (mismas curvas), mande o no el MIDI Mix.
    for viejo in ('sinte_mapa_toque', 'sinte_mapa_drag'):
        if U.op(viejo) is not None:
            U.op(viejo).destroy()
    hit = U.create(containerCOMP, 'sinte_mapa_toque')
    for n, v in (('x', x0 + (W - mw) // 2), ('y', zona_top - mh), ('w', mw), ('h', mh), ('bgalpha', 0.0)):
        setattr(hit.par, n, v)
    hit.par.layer = mp.par.layer.eval() + 1
    hit.nodeX, hit.nodeY = mp.nodeX, mp.nodeY - 130
    for t in mp.tags:
        hit.tags.add(t)
    hit.store('vista_de', ('VISUAL', 'sinte'))
    hit.store('vista_toca', True)
    px = U.create(panelexecuteDAT, 'sinte_mapa_drag')
    px.nodeX, px.nodeY = hit.nodeX + 150, hit.nodeY
    px.par.panels = hit.name
    px.par.panelvalue = 'lselect u v'
    px.par.offtoon = True
    px.par.ontooff = True
    px.par.valuechange = True
    px.text = ("# mapa del MIDI Mix tactil (modulos/lzx_sinte/ui.py): tocar / arrastrar = mover ese control\n"
               "def onOffToOn(panelValue):\n"
               "    if panelValue.name == 'lselect':\n"
               "        p = panelValue.owner.panel\n"
               "        op('uimod_sinte').module.tocar(p.u.val, p.v.val, True)\n"
               "    return\n\n"
               "def onOnToOff(panelValue):\n"
               "    if panelValue.name == 'lselect':\n"
               "        op('uimod_sinte').module.soltar_toque()\n"
               "    return\n\n"
               "def onValueChange(panelValue, prev):\n"
               "    if panelValue.name in ('u', 'v') and panelValue.owner.panel.lselect.val:\n"
               "        p = panelValue.owner.panel\n"
               "        op('uimod_sinte').module.tocar(p.u.val, p.v.val, False)\n"
               "    return\n")

    # 3 · fila de abajo: ◀ · preset · ▶ · ALEATORIO
    base = U.op('btn_reset_visual')
    y = 10
    # los que se tocan se llaman btn_*: th_click solo escucha btn_* (2026-12-10: como sinte_ant / sinte_sig / sinte_alea
    # no hacian nada al picarles)
    for viejo in ('sinte_ant', 'sinte_sig', 'sinte_alea'):
        if U.op(viejo) is not None:
            U.op(viejo).destroy()
    # GUARDAR (2026-12-10, pedido del usuario: "si hago un parchecillo que me late, poderlo guardar"): guarda el patch
    # como preset propio "Mi preset N" (control/<instrumento>_presets.json), sin teclado; queda en la lista de ◀ ▶.
    AN = (52, 52, 104, 86, 54, 110)          # ◀ ▶ ALEATORIO GUARDAR INFO MAPA GRANDE
    cols = [('btn_sinte_ant', '◀', 'ant', AN[0]), ('sinte_preset', '', None, W - sum(AN) - 18),
            ('btn_sinte_sig', '▶', 'sig', AN[1]), ('btn_sinte_alea', 'ALEATORIO', 'alea', AN[2]),
            ('btn_sinte_guardar', 'GUARDAR', 'guardar', AN[3]),
            ('btn_sinte_info', 'INFO', 'info', AN[4]), ('btn_sinte_ventana', 'MAPA GRANDE', 'ventana', AN[5])]
    x = x0
    for nombre, txt, dato, w in cols:
        b = copia(base, nombre)
        constante(b, x=x, y=y, w=w, h=fila_h)
        for i, c in enumerate('rgb'):
            getattr(b.par, 'fontcolor' + c).val = (0.92, 0.92, 0.94)[i]
        if dato:
            b.par.text = txt
            b.store('tipo', 'SINTE')
            b.store('dato', dato)
        else:
            b.par.text.expr = ("(lambda p: p.menuLabels[p.menuIndex].upper() if p.menuIndex > 0 "
                               "else 'SIN PRESET')(op(%s).par.Preset)" % DE)
            b.store('vista_toca', False)
            for i, c in enumerate('rgb'):
                getattr(b.par, 'bgcolor' + c).val = (0.11, 0.11, 0.12)[i]
        b.store('vista_de', ('VISUAL', 'sinte'))
        x += w + 3

    # 3b · panel INFO: el INFO.md del instrumento al aire, encima de la columna (debajo del preview). Es un btn_*:
    # tocarlo lo cierra.
    inf = copia(base, 'btn_sinte_infopanel')
    y_inf = y + fila_h + 8
    constante(inf, x=x0, y=y_inf, w=W, h=int(U.op('prev_visual').par.y.eval()) - 10 - y_inf, fontsize=15,
              wordwrap=True, alignx='left', aligny='top', bgalpha=1.0,
              textpaddingl=20, textpaddingr=20, textpaddingt=16, textpaddingb=12)
    for i, c in enumerate('rgb'):
        getattr(inf.par, 'bgcolor' + c).val = (0.09, 0.09, 0.10)[i]
        getattr(inf.par, 'fontcolor' + c).val = (0.92, 0.92, 0.94)[i]
    inf.par.layer = mp.par.layer.eval() + 5
    inf.store('tipo', 'SINTE')
    inf.store('dato', 'info')
    inf.appendCustomPage('Info').appendToggle('Abierto', label='Abierto')
    inf.par.display.expr = 'me.par.Abierto'
    inf.par.enable = True
    inf.par.text.expr = "op('uimod_sinte').module.info_texto(int(op('/project2/switch2').par.index), me.par.Abierto.eval())"
    inf.nodeX, inf.nodeY = mp.nodeX, mp.nodeY - 260

    # 4 · uimod_sinte: los botones (ui_lib.elegir los pasa a cada uimod_*) y el cambio solo de vista
    MOD = '''# uimod_sinte — vista MIDI MIX de la columna VISUAL (lo escribe modulos/lzx_sinte/ui.py)
KS = %r          # entrada de switch2 -> instrumento


def instrumento():
    return op(KS.get(int(op('/project2/switch2').par.index), list(KS.values())[0]))


def ventana(abrir=None):
    """La ventana aparte del mapa: la del instrumento al aire. abrir=None alterna; las de los demas se cierran."""
    b = instrumento()
    w = b.op('mapa_ventana')
    habia = False
    for p in KS.values():
        o = op(p).op('mapa_ventana') if op(p) is not None else None
        if o is not None and o.isOpen:
            habia = True
            if o is not w or abrir is None:
                o.par.winclose.pulse()
    if abrir is None:
        abrir = not habia
    elif abrir == 'seguir':
        abrir = habia
    if abrir and w is not None and not w.isOpen:
        w.par.winopen.pulse()


def cerrar_info():
    o = op('btn_sinte_infopanel')
    if o is not None and o.par.Abierto.eval():
        o.par.Abierto = False


def info_texto(idx, abierto):
    """El INFO.md del instrumento al aire, como texto simple (titulos en MAYUSCULAS, vinetas)."""
    if not abierto:
        return ''
    nl = chr(10)
    b = instrumento()
    ruta = b.fetch('info_md', '', search=False)
    try:
        lineas = open(project.folder + '/' + ruta, encoding='utf-8').read().splitlines()
    except Exception:
        return b.fetch('nombre_fijo', b.name, search=False).upper() + nl * 2 + 'Este instrumento todavia no tiene INFO.md' + nl + ruta
    out = []
    for l in lineas:
        l = l.rstrip().replace('**', '').replace('`', '')
        if l.startswith('#'):
            l = l.lstrip('# ').upper()
        elif l.startswith('- '):
            l = '·  ' + l[2:]
        out.append(l)
    return nl.join(out)


def elegir(tipo, dato):
    if tipo != 'SINTE':
        if tipo == 'VISTA':
            cerrar_info()
        return False
    if dato == 'ventana':
        ventana()
        return True
    if dato == 'guardar':
        b = instrumento()
        if b is not None:
            b.par.Nombre = ''             # sin nombre escrito = "Mi preset N" (sinte_ctl.guardar)
            b.par.Guardar.pulse()
        return True
    if dato == 'info':
        p = op('btn_sinte_infopanel').par.Abierto
        p.val = not p.eval()
        return True
    p = getattr(instrumento().par, {'ant': 'Presetant', 'sig': 'Presetsig', 'alea': 'Aleatorio'}.get(dato, ''), None)
    if p is not None:
        p.pulse()
    return True


# ---- el mapa se toca: medidas del dibujo (modulos/lzx_sinte/midimix.frag, 1640 x 880) ----
MAPA_W, MAPA_H = 1640.0, 880.0
RECORRIDO = 330.0        # pixeles del dibujo que hay que arrastrar para dar toda la vuelta a una perilla
_toque = {}


def _que(px, py):
    """Que control del dibujo hay en (px, py): (tipo, columna, fila) o None. fila: 0-2 perilla, 3 fader, 4 MUTE, 5 REC."""
    c = int((px - 20) // 180)
    if c < 0 or c > 8 or not (40 <= py <= 760):
        return None
    if c == 8:
        return ('master', 8, 3) if py < 230 else None
    if py >= 330:
        return ('cc', c, min(2, max(0, int((762.0 - py) // 145))))
    if py >= 268:
        return ('mute', c, 4)
    if py >= 222:
        return ('rec', c, 5)
    return ('cc', c, 3)


def _par_de(nombre):
    p = getattr(instrumento().par, nombre, None) if nombre else None      # None = control sin uso
    if p is None or p.readOnly or p.mode not in (ParMode.CONSTANT, ParMode.BIND):
        return None
    return p


def _leer(nombre):
    """Donde esta la perilla (0..1), con las mismas curvas del aparato."""
    p = _par_de(nombre)
    if p is None:
        return None
    if p.isMenu:
        return p.menuIndex / float(max(len(p.menuNames) - 1, 1))
    if p.isToggle:
        return float(bool(p.eval()))
    return instrumento().op('sinte_ctl').module.perilla(nombre, p)


def _escribir(nombre, v01):
    p = _par_de(nombre)
    if p is None:
        return
    v01 = max(0.0, min(1.0, v01))
    if p.isMenu:
        p.menuIndex = int(round(v01 * (len(p.menuNames) - 1)))
    elif p.isToggle:
        p.val = v01 >= 0.5
    else:
        v = instrumento().op('sinte_ctl').module.curva(nombre, v01, p)
        p.val = int(round(v)) if p.isInt else v


def _marca(c, f):
    b = instrumento()
    b.store('ult', (c, f))               # el dibujo ilumina lo que se movio (igual que con el aparato)
    b.store('ult_t', absTime.seconds)


def tocar(u, v, inicio):
    """Toque / arrastre sobre el mapa (u, v en 0..1 de la zona de toque)."""
    px, py = u * MAPA_W, v * MAPA_H
    if inicio:
        _toque.clear()
        q = _que(px, py)
        if q is None:
            return
        tipo, c, f = q
        ctl = instrumento().op('sinte_ctl').module
        _marca(c, f)
        if tipo in ('mute', 'rec'):
            n = (ctl.MUTE if tipo == 'mute' else ctl.REC)[c]
            if n:
                ctl._ciclar(n)
            return
        nombre = 'Intensity' if tipo == 'master' else ctl.COLUMNAS[c][f]
        v0 = _leer(nombre)
        if v0 is None:
            return
        _toque.update(nombre=nombre, c=c, f=f, v0=v0, px0=px, py0=py)
    if not _toque:
        return
    if _toque['f'] == 3:                                  # fader: va a donde se toca
        _escribir(_toque['nombre'], (py - 70.0) / 130.0)
    elif not inicio:                                      # perilla: arrastrar arriba / derecha sube
        _escribir(_toque['nombre'], _toque['v0'] + ((py - _toque['py0']) + (px - _toque['px0'])) / RECORRIDO)
    _marca(_toque['c'], _toque['f'])


def soltar_toque():
    _toque.clear()


def al_cambiar_visual(idx):
    cerrar_info()
    if int(idx) in KS:
        ventana('seguir')                 # la ventana abierta pasa al instrumento nuevo
    s = op('uimod_sliders').module
    if int(idx) in KS:
        parent().store('vista_VISUAL', 'sinte')
    elif s.vista('VISUAL') == 'sinte':
        parent().store('vista_VISUAL', 'param')
    s.aplicar('VISUAL')
''' % (KS or {-1: SB.path},)
    m = U.op('uimod_sinte') or U.create(textDAT, 'uimod_sinte')
    m.text = MOD
    v = U.op('sinte_vigia') or U.create(parameterexecuteDAT, 'sinte_vigia')
    v.par.op = SW
    v.par.pars = 'index'
    v.par.valuechange = True
    v.par.onpulse = False
    v.text = ("def onValueChange(par, prev):\n"
              "    op('uimod_sinte').module.al_cambiar_visual(par.eval())\n")
    m.nodeX, m.nodeY = U.op('uimod_sliders').nodeX, U.op('uimod_sliders').nodeY - 120
    v.nodeX, v.nodeY = m.nodeX + 150, m.nodeY
    m.module.al_cambiar_visual(SW.par.index.eval())
    try:                                        # el banco VISUALES | SINTES abre en la pestana de lo que esta al aire
        U.op('ui_lib').module.seguir_canal('visual')
    except Exception:
        pass
    print('[ok] lzx_sinte/ui: vista MIDI MIX en la columna VISUAL (mapa + presets) para %s, sale con uno al aire'
          % ', '.join(b.fetch('nombre_fijo', b.name, search=False).upper() for b in INST))
