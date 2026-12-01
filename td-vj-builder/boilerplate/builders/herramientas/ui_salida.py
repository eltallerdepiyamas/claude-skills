# ui_salida.py — pestana SALIDA de la columna SHOW (AJUSTES > SALIDA), para UNA pantalla:
#   - Boton grande OUTPUT (on / off): prendido = el show sale en pantalla completa al OTRO monitor (automatico: el mas
#     grande que no es el de la UI; no se elige numero), y apaga PIXEL MAP y TEST PATTERN (lo que se manda es el show). El vigia la mantiene ahi; si se
#     va el HDMI la cierra y la regresa al volver.
#   - Debajo PANTALLA · TEST PATTERN (el pixel map del venue = TEST PATTERN en modo imagen) (dicen "AL AIRE" si su patron esta prendido):
#       PANTALLA     = resolucion de la pantalla (= la del show, ligada) + salida al procesador y posicion
#       PIXEL MAP    = patron del pixel map en la pantalla (Prueba / archivo)
#       TEST PATTERN = pagina Pantallas del hub (patrones de prueba antes de la salida)
#   - Las vistas del banner LED (filas / en linea) se ocultan: en una pantalla no aplican.
# setup_ui.py la corre al final (despues de led_salida/ui.py).
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
ACENTO, CTRL, TXT, TXT2, BG = (0.25, 0.78, 0.85), (0.17, 0.17, 0.18), (0.93, 0.93, 0.95), (0.60, 0.61, 0.64), (0.07, 0.07, 0.08)
AIRE = (0.85, 0.55, 0.15)          # ambar: hay un patron de prueba al aire

MOD = r'''# uimod_salida — MANDAR A LED + OUTPUT / PIXEL MAP / TEST PATTERN (lo escribe builders/herramientas/ui_salida.py)
PAGS = {'output': ('/project1/led', 'LED', 'Hledpantalla Pantallaw Pantallah Hledlienzo Lienzow Lienzoh Posx Posy'),
        'test': ('/project2/show', 'Pantallas', 'Septest Pantallas Patron Grosorcontorno Imagenarchivo Sepglow Glowon Glowforma Glowvel')}


def _L():
    return op('/project1/led')


def orden():
    return sorted(range(len(monitors)), key=lambda i: monitors[i].left)


def mon_nombre(i):
    if i < 0 or i >= len(monitors):
        return 'OTRO MONITOR'
    m = monitors[i]
    return 'OTRO MONITOR %dx%d' % (m.width, m.height)


MODOS = (('pantalla', 'UNA PANTALLA'), ('tableros', 'TABLEROS'), ('slices', 'SLICES (XML)'))
ETIQUETA = {'pantalla': 'PANTALLA', 'tableros': 'TABLEROS DEL BANNER', 'slices': 'SLICES  ·  XML'}


def _S():
    return op('/project1/slices')


def modos():
    """Los que salen en el selector. TABLEROS (banner de Casa Bacardi) va escondido: solo con proyecto.json ->
    led.tableros = true o si el show ya esta en tableros (2026-12-01, pedido del usuario)."""
    import json
    try:
        tab = bool(json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('led', {}).get('tableros'))
    except Exception:
        tab = False
    return [(k, l) for k, l in MODOS if k != 'tableros' or tab or modo() == 'tableros']


def modo():
    """MODO DE SALIDA (2026-12-01): pantalla (una pantalla, ACHAL) · tableros (banner de led_mapeo, Casa Bacardi) ·
    slices (XML de Advanced Output de Resolume, modulo led_slices). Uno a la vez."""
    p = getattr(_L().par, 'Modosalida', None)
    if p is not None:
        return p.eval()
    return 'pantalla' if una_pantalla() else 'tableros'


def _json(cambio):
    import json
    f = project.folder + '/proyecto.json'
    try:
        with open(f, encoding='utf-8') as h:
            d = json.load(h)
        cambio(d)
        with open(f, 'w', encoding='utf-8') as h:
            json.dump(d, h, indent=2, ensure_ascii=False)
    except Exception as e:
        debug('ui_salida: no pude escribir proyecto.json: %s' % e)


def _instalar_slices():
    g = dict(globals())
    exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), g)
    g['instalar'](['led_slices'])
    g['ui'](['led_slices'])
    pag('output')


def poner_modo(m):
    L, S = _L(), _S()
    ent = L.op('fuente_led')
    # una sola salida al aire: al cambiar se apaga la del modo anterior
    if m != 'slices' and S is not None and getattr(S.par, 'Slicesarmada', None) is not None and S.par.Slicesarmada.eval():
        S.par.Cerrarslices.pulse()
    if m == 'slices' and L.par.Ledarmada.eval():
        led(False)
    if m == 'pantalla':
        if L.op('pantalla') is None:          # primera vez: una pantalla del tamano del show (no cambia la resolucion)
            sh = op('/project2/show')

            def _pw(d):
                led_ = d.setdefault('led', {})
                led_.setdefault('pantalla_w', int(sh.par.W.eval()))
                led_.setdefault('pantalla_h', int(sh.par.H.eval()))
            _json(_pw)
            f = project.folder + '/builders/herramientas/setup_pantalla_unica.py'
            exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), dict(globals(), __file__=f))
        elif ent is not None:
            ent.inputConnectors[0].connect(L.op('pantalla'))
    elif m == 'tableros' and ent is not None and L.op('master_banner') is not None:
        ent.inputConnectors[0].connect(L.op('master_banner'))

    def _m(d):
        d.setdefault('led', {})['modo'] = m
        if m == 'slices':
            d.setdefault('modulos', {})['led_slices'] = True
    _json(_m)
    if getattr(L.par, 'Modosalida', None) is not None:
        L.par.Modosalida = m
    if m == 'slices' and S is None:
        run("op('/project2/ui_perform/uimod_salida').module._instalar_slices()", delayFrames=2)
    pag('output')


def n_slices():
    """Cuantos slices hay de verdad (tabla 'slices' de /project1/slices, sin el encabezado)."""
    S = _S()
    t = S.op('slices') if S is not None else None
    return max(0, t.numRows - 1) if t is not None else 0


def sin_xml():
    """SLICES sin slices leidos: la salida seria NEGRO (2026-12-01: paso en el lab con un XML puesto pero sin leer).
    OUTPUT no abre. Cuenta los slices de la tabla, no el texto ni la ruta del XML."""
    return n_slices() == 0


def al_aire():
    if modo() == 'slices':
        S, w = _S(), op('/salida_slices')
        return bool(S is not None and S.par.Slicesarmada.eval() and w is not None and w.isOpen)
    w = op('/salida_led')
    return bool(_L().par.Ledarmada.eval()) and w is not None and w.isOpen


def texto_led():
    L = _L()
    if modo() == 'slices':
        S = _S()
        if S is None:
            return 'SLICES  ·  instalando...'
        if al_aire():
            return 'OUTPUT AL AIRE  ·  SLICES'
        if sin_xml():
            return 'SLICES  ·  SIN SLICES: lee el XML (no se manda negro)'
        return 'OUTPUT  ·  ESPERANDO PANTALLA' if S.par.Slicesarmada.eval() else 'MANDAR OUTPUT  ·  SLICES'
    if al_aire():
        if op('/salida_led').par.borders.eval():
            return 'OUTPUT  ·  SIN OTRO MONITOR (ventana de prueba)'
        return 'OUTPUT AL AIRE  ·  %s' % mon_nombre(int(L.par.Monitor.eval()))
    if L.par.Ledarmada.eval():
        return 'OUTPUT  ·  ESPERANDO PANTALLA'
    return 'MANDAR OUTPUT'


def prueba(k):
    if k == 'pixel':
        return bool(_L().par.Prueba.eval())
    if k == 'test':
        return bool(op('/project2/show').par.Pantallas.eval())
    return False


def led(on=None):
    L = _L()
    if modo() == 'slices' and _S() is not None:        # SLICES: su propia ventana (/salida_slices)
        S = _S()
        if on is None:
            on = not S.par.Slicesarmada.eval()
        if on and sin_xml():
            return                                       # sin slices = negro: no se abre
        if on:
            op('/project2/show').par.Pantallas = False
            S.par.Abrirslices.pulse()
        else:
            S.par.Cerrarslices.pulse()
        return
    if on is None:
        on = not L.par.Ledarmada.eval()
    if on:
        L.par.Prueba = False                       # lo que se manda es el show, no un patron
        op('/project2/show').par.Pantallas = False
        L.par.Ledarmada = True
        L.op('led_ventana').module.colocar(True)
    else:
        L.par.Ledarmada = False
        w = op('/salida_led')
        if w is not None and w.isOpen:
            w.par.winclose.pulse()


def _pon(w, n, v):
    p = getattr(w.par, n, None)
    if p is not None:
        try:
            p.expr = ''
            p.mode = ParMode.CONSTANT
            p.val = v
        except Exception:
            pass


def una_pantalla():
    """True = modo UNA PANTALLA (setup_pantalla_unica: la salida completa va al lienzo en X/Y). False = TABLEROS
    del banner (led_mapeo reparte el visual en Columnas x Filas de Tablero px, p. ej. Casa Bacardi / Pal Norte)."""
    L = _L()
    f = L.op('fuente_led') if L is not None else None
    return bool(f is not None and f.inputs and f.inputs[0].name == 'pantalla')


SLICES = ('/project1/slices', 'Slices',
          'Hxml Xml Leerxml Entrada Guia Hlectura Lectura Avisosxml Hsalida Salidaw Salidah Hprueba Prueba')
BANNER = ('/project1/led', 'LED Banner',
          'Hcuadricula Columnas Filas Tablero Hmapeo Modo Zoom Hledlienzo Lienzow Lienzoh Posx Posy')


def pag(k):
    pc = op('/project2/ui_perform/par_show_led')
    if pc is None or k not in PAGS:
        return
    # 2026-12-01: en modo TABLEROS el panel ensena la cuadricula del banner (antes ensenaba "pantalla = resolucion del
    # show", que en ese modo no se usa: el preview salia en tableros y el panel decia otra cosa)
    o, s, alc = PAGS[k]
    if k == 'output' and modo() == 'tableros':
        o, s, alc = BANNER
    elif k == 'output' and modo() == 'slices' and _S() is not None:
        o, s, alc = SLICES
    _pon(pc, 'op', o)
    _pon(pc, 'pagescope', s)
    _pon(pc, 'parscope', alc)
    _pon(pc, 'pagenames', False)
    op('/project2/ui_perform').store('salida_pag', k)


def cerrar_todo():
    """Cierra y DESARMA cualquier salida (pantalla y slices). Ctrl+Shift+X desde cualquier ventana de TD: para cuando la
    salida tapa la UI y no se alcanza el boton (2026-12-01). Tambien control/cerrar_output.py."""
    S, L = _S(), _L()
    if S is not None and getattr(S.par, 'Slicesarmada', None) is not None:
        S.par.Slicesarmada = False                 # desarmada YA: el vigia no la vuelve a abrir
        S.par.Cerrarslices.pulse()
    if L is not None:
        L.par.Ledarmada = False
    for n in ('/salida_led', '/salida_slices'):
        w = op(n)
        if w is not None and w.isOpen:
            w.par.winclose.pulse()


def elegir(tipo, dato):
    if tipo == 'SALMODO':
        poner_modo(str(dato))
        return True
    if tipo == 'SALPAG':
        pag(str(dato))
        return True
    if tipo == 'LEDONOFF':
        led()
        return True
    return False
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


def pinta(b, activo_expr, on=ACENTO, aire_expr=None):
    for k, c in enumerate('rgb'):
        for pre, v_on, off in (('bgcolor', on[k], CTRL[k]), ('fontcolor', 1.0, TXT2[k])):
            p = getattr(b.par, pre + c)
            base = '(%g if %s else %g)' % (v_on, activo_expr, off)
            if aire_expr and pre == 'bgcolor':
                base = '(%g if %s else %s)' % (AIRE[k], aire_expr, base)
            p.expr = '%s if absTime.frame >= 0 else %g' % (base, off)
            p.mode = ParMode.EXPRESSION


def letra(o, tam):
    for fs in ('fontsizex', 'fontsize'):
        if hasattr(o.par, fs):
            setattr(o.par, fs, tam)
            return


def pars_led():
    """En /project1/led: Pantalla ancho / alto LIGADOS a la resolucion del show (cambiar uno cambia el otro) y etiquetas
    que se entienden."""
    L = op('/project1/led')
    S = op('/project2/show')
    pg = next(p for p in L.customPages if p.name == 'LED')
    if not hasattr(L.par, 'Hledpantalla'):
        pg.appendHeader('Hledpantalla', label='PANTALLA = RESOLUCION DEL SHOW')
    for n, src in (('Pantallaw', 'W'), ('Pantallah', 'H')):
        if not hasattr(L.par, n):
            pg.appendInt(n)
        p = getattr(L.par, n)
        p.bindExpr = "op('/project2/show').par.%s" % src
        p.mode = ParMode.BIND
    if not hasattr(L.par, 'Modosalida'):            # MODO DE SALIDA (2026-12-01): pantalla · tableros · slices
        m = pg.appendMenu('Modosalida', label='Modo de salida')[0]
        m.menuNames = ['pantalla', 'tableros', 'slices']
        m.menuLabels = ['Una pantalla', 'Tableros del banner', 'Slices (XML de Resolume)']
        import json
        try:
            _m = json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('led', {}).get('modo')
        except Exception:
            _m = None
        f = L.op('fuente_led')
        _auto = 'pantalla' if (f is not None and f.inputs and f.inputs[0].name == 'pantalla') else 'tableros'
        m.val = _m if _m in m.menuNames else _auto
    L.par.Pantallaw.label, L.par.Pantallah.label = 'Pantalla ancho (px)', 'Pantalla alto (px)'
    L.par.Lienzow.label, L.par.Lienzoh.label = 'Salida ancho (px)', 'Salida alto (px)'
    L.par.Posx.label, L.par.Posy.label = 'Pantalla X en la salida (px)', 'Pantalla Y en la salida (px)'
    L.par.Monitor.label = 'Monitor (automatico: el otro, no el de la UI)'
    L.par.Ledarmada.label = 'OUTPUT al aire'
    if hasattr(L.par, 'Hledlienzo'):
        L.par.Hledlienzo.label = 'SALIDA AL PROCESADOR (pixel map) Y DONDE VA LA PANTALLA'
    # orden en la pagina: monitor, pantalla (resolucion del show), salida al procesador; lo demas despues
    primero = ['Hledsalida', 'Monitor', 'Ledarmada', 'Abrirled', 'Cerrarled', 'Hledpantalla', 'Pantallaw', 'Pantallah',
               'Hledlienzo', 'Lienzow', 'Lienzoh', 'Posx', 'Posy']
    todos = [p.name for p in pg.pars]
    try:
        pg.sort(*([n for n in primero if n in todos] + [n for n in todos if n not in primero]))
    except Exception as e:
        print('[aviso] orden pagina LED:', e)
    if hasattr(L.par, 'Hledsalida'):
        L.par.Hledsalida.label = 'MONITOR'
    # ventana: el monitor lo manda el par Monitor (ver en monitor viejo lo dejaba fijo)
    w = op('/salida_led')
    if w is not None:
        w.par.monitor.expr = "op('/project1/led').par.Monitor"
    S.par.Pantallas.label = 'TEST PATTERN al aire (sale por la pantalla)'


if U is None or U.op('btn_tab_show_led') is None or U.op('btn_ledvista_filas') is None:
    print('[--] ui_salida: falta la pestana SALIDA LED (modulos/led_salida/ui.py)')
else:
    pars_led()
    for c in [c for c in U.children if c.name.startswith(('btn_vermon_', 'lab_vermon_', 'btn_salpag_', 'btn_led_onoff', 'btn_salmodo_'))]:
        c.destroy()
    d = U.op('uimod_salida') or U.create(textDAT, 'uimod_salida')
    d.text = MOD
    # Ctrl+Shift+X = cerrar cualquier salida (funciona aunque la salida tape la UI)
    kb = U.op('salida_teclas') or U.create(keyboardinDAT, 'salida_teclas')
    kc = U.op('salida_teclas_cb') or U.create(textDAT, 'salida_teclas_cb')
    kc.text = chr(10).join([
        '# Ctrl+Shift+X = cerrar y desarmar cualquier salida (lo escribe ui_salida.py)',
        'def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time, cmd, lCmd, rCmd):',
        "    if state and (ctrl or cmd) and shift and str(key).lower() == 'x':",
        "        op('uimod_salida').module.cerrar_todo()",
        '    return', '',
        'def onShortcut(dat, shortcutName, time):',
        '    return', ''])
    kb.par.callbacks = kc
    kb.nodeX, kb.nodeY = -600, -900
    kc.nodeX, kc.nodeY = -400, -900
    d.nodeX, d.nodeY = -600, -750
    M = "op('uimod_salida').module"
    U.op('btn_tab_show_led').par.text = 'SALIDA'
    v1, v2 = U.op('btn_ledvista_filas'), U.op('btn_ledvista_linea')
    x3, cw = U.op('btn_tab_show_hub').par.x.eval(), int(U.op('tit_show').par.w.eval())
    y = v1.par.y.eval() + v1.par.h.eval()
    for v in (v1, v2):
        v.par.display = False
        v.par.enable = False
        v.tags.discard('tab_show_led')            # tab() ya no las vuelve a mostrar
    plantilla = U.op('btn_thumbs')
    hecho = []
    # MANDAR A LED (on / off)
    y -= 46
    b = copia(plantilla, 'btn_led_onoff')
    b.par.x, b.par.y, b.par.w, b.par.h = x3, y, cw, 44
    b.par.text.expr = "%s.texto_led() if absTime.frame >= 0 else ''" % M
    b.par.text.mode = ParMode.EXPRESSION
    pinta(b, "%s.al_aire()" % M)
    letra(b, 16)
    b.store('tipo', 'LEDONOFF')
    b.store('dato', '')
    hecho.append(b)
    # MODO DE SALIDA: UNA PANTALLA · TABLEROS · SLICES (uno a la vez; lo elegido en gris claro + linea fina)
    y -= 38
    _ms = d.module.modos()
    wm = cw // len(_ms)
    for i, (k, lab) in enumerate(_ms):
        b = copia(plantilla, 'btn_salmodo_' + k)
        b.par.x, b.par.y, b.par.w, b.par.h = x3 + i * wm, y, wm - (2 if i < len(_ms) - 1 else 0), 34
        b.par.text = lab
        act = "%s.modo() == %r" % (M, k)
        for j, c in enumerate('rgb'):
            for pre, v_on, off in (('bgcolor', 0.36, CTRL[j]), ('fontcolor', 1.0, TXT2[j])):
                q = getattr(b.par, pre + c)
                q.expr = '(%g if %s else %g) if absTime.frame >= 0 else %g' % (v_on, act, off, off)
                q.mode = ParMode.EXPRESSION
            q = getattr(b.par, 'bordera' + c, None)
            if q is not None:
                q.expr = '(%g if %s else %g)' % (ACENTO[j], act, CTRL[j])
                q.mode = ParMode.EXPRESSION
        for nb in ('bottomborder', 'bottomborderi'):
            if hasattr(b.par, nb):
                setattr(b.par, nb, 'bordera')
        letra(b, 12)
        b.store('tipo', 'SALMODO')
        b.store('dato', k)
        hecho.append(b)
    # PANTALLA / TABLEROS / SLICES · TEST PATTERN
    y -= 36
    ws = cw // 2
    for i, (k, lab) in enumerate((('output', 'PANTALLA'), ('test', 'TEST PATTERN'))):
        b = copia(plantilla, 'btn_salpag_' + k)
        b.par.x, b.par.y, b.par.w, b.par.h = x3 + i * ws, y, ws - 2, 32
        if k == 'output':                 # PANTALLA (una pantalla) o TABLEROS (banner de led_mapeo)
            b.par.text.expr = "%s.ETIQUETA.get(%s.modo(), 'PANTALLA') if absTime.frame >= 0 else ''" % (M, M)
            b.par.text.mode = ParMode.EXPRESSION
        else:
            b.par.text.expr = "(%r + ('  ·  AL AIRE' if %s.prueba(%r) else '')) if absTime.frame >= 0 else ''" % (lab, M, k)
            b.par.text.mode = ParMode.EXPRESSION
        pinta(b, "op('/project2/ui_perform').fetch('salida_pag', 'output', search=False) == %r" % k,
              aire_expr=None if k == 'output' else "%s.prueba(%r)" % (M, k))
        b.store('tipo', 'SALPAG')
        b.store('dato', k)
        hecho.append(b)
    y -= 4
    pp = U.op('par_show_led')
    if pp is not None:
        pp.par.h = max(80, y - 6 - pp.par.y.eval())
    _L = op('/project1/led')
    if _L.par.Prueba.eval():
        _L.par.Prueba = False        # PIXEL MAP ya no es pestana: el pixel map va en TEST PATTERN (imagen)
    # el modo guardado manda: si lo que entra a la salida no coincide (show nuevo, proyecto.json cambiado), se alinea
    _m = d.module.modo()
    if (_m == 'pantalla') != d.module.una_pantalla() and _m in ('pantalla', 'tableros'):
        d.module.poner_modo(_m)
    k0 = U.fetch('salida_pag', 'output', search=False)
    d.module.pag(k0 if k0 in d.module.PAGS else 'output')
    for o in hecho:
        o.tags.add('tab_show_led')
    U.op('ui_lib').module.tab('show', U.fetch('tab_show', 'hub', search=False))
    print('[ok] pestana SALIDA: OUTPUT + PANTALLA / TEST PATTERN')
