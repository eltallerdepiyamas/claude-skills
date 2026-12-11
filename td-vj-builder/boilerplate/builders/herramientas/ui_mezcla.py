# ui_mezcla.py — pestana MEZCLA de la columna SHOW: como se mezclan el VISUAL (fondo) y el CCTV (arriba), de un toque.
#   De ACHAL (2026-11-26, como las columnas de Resolume), rehecha 2026-12-01 en UI_LAB con el estilo nuevo
#   (recto, tactil; la corre setup_ui.py antes de ui_orden_show.py y usa sus helpers):
#     COMO ESTA     lectura (VISUAL 100 % + CCTV 80 % · SCREEN · LUMA KEY)
#     MODO          2 filas de 4, el activo en color: SOLO VISUAL · ALPHA · ADD · SCREEN /
#                   SOLO CCTV · LIGHTEN · MULTIPLY · DIFFERENCE  (blending modes en ingles, como en Resolume)
#     CAPA B        por categoria: ESCENA (camaras) · VISUAL · SINTE, con flechas para escoger dentro de la categoria
#     LUMA          LUMA KEY (quita lo oscuro del CCTV) · LUMA INVERTIDO (quita lo claro); otro toque lo apaga
#     NIVELES       barras tactiles = los faders del MIDI Mix: Visual (1) · CCTV (2) · FX globales (3);
#                   AL GOLPE a la derecha de cada una (la capa entra con cada kick)
#     LUMA (ajuste) Luma desde · hasta · Suavidad (solo hacen algo con LUMA prendido)
#   Necesita builders/herramientas/setup_mezcla.py (mezcla_lib en /project1/blend_vis_esc). Idempotente.
C = op('/project1/blend_vis_esc')
ML = "op('/project1/blend_vis_esc/mezcla_lib').module"
MZ = "op('/project2/ui_perform/uimod_mezcla').module"

MOD = r'''# uimod_mezcla — pestana MEZCLA (lo escribe builders/herramientas/ui_mezcla.py; no editar aqui)
C = '/project1/blend_vis_esc'


def _p(n):
    c = op(C)
    return getattr(c.par, n, None) if c is not None else None


def norm(n):
    p = _p(n)
    if p is None or p.normMax == p.normMin:
        return 0.0
    return max(0.0, min(1.0, (float(p.eval()) - p.normMin) / (p.normMax - p.normMin)))


def poner(n, u):
    p = _p(n)
    if p is not None and p.mode == ParMode.CONSTANT:
        p.val = p.normMin + max(0.0, min(1.0, u)) * (p.normMax - p.normMin)
        c = op(C)
        # MEZCLA APAGADA (On = No): salia la capa B sola por un atajo y los faders "se movian pero no hacian nada"
        # (visto por el usuario, 2026-12-10). Al tocar un fader la mezcla se prende en SOLO CCTV: se ve lo mismo,
        # pero ya responden los tres niveles.
        if n in GOLPE and not c.par.On.eval():
            c.par.On, c.par.Solocctv, c.par.Solovisual = True, True, False


GOLPE = {'Nivelvisual': 'Golpevisual', 'Opacidad': 'Golpecctv', 'Fxglobales': 'Golpefx'}


def al_golpe(n):
    g = _p(GOLPE.get(n, ''))
    return bool(g is not None and g.eval())


def norm_vivo(n):
    """Lo que se ve en la barra: el fader; con AL GOLPE, el nivel que de verdad sale (fader x golpe del kick)."""
    v = norm(n)
    if al_golpe(n):
        e = op(C + '/golpe_env')
        c = e['env'] if e is not None else None
        v *= float(c.eval()) if c is not None else 1.0
    return v


def txt_vivo(n, etiqueta, nota=''):
    if n == 'Opacidad':                         # el fader 2 es la capa B: CCTV o el visual B elegido
        etiqueta = op(C + '/mezcla_lib').module.nombre_b()
    return txt(n, etiqueta, 'AL GOLPE' if al_golpe(n) else nota)


def txt(n, etiqueta, nota=''):
    return '%s  %d %%%s' % (etiqueta, round(norm(n) * 100), ('   ·   ' + nota) if nota else '')


def elegir(tipo, dato):
    d = op(C + '/mezcla_lib')
    if d is None or tipo not in ('MEZCLA', 'MEZCLAORDEN', 'MEZCLALUMA', 'MEZCLALUMARESET', 'MEZCLAGOLPE', 'MEZCLAB'):
        return False
    if tipo == 'MEZCLAGOLPE':                  # AL GOLPE de una capa: prende / apaga (2026-12-01)
        p = _p(dato)
        if p is not None:
            p.val = not p.eval()
    elif tipo == 'MEZCLALUMARESET':              # AJUSTE DEL LUMA a como nace (2026-12-01)
        for n in ('Lumamin', 'Lumamax', 'Soft'):
            p = _p(n)
            if p is not None and p.mode == ParMode.CONSTANT:
                p.val = p.default
    elif tipo == 'MEZCLAB':                      # CAPA B: la escena u otro visual / sinte
        d.module.poner_b(dato)
    elif tipo == 'MEZCLA':
        d.module.poner(dato)
    elif tipo == 'MEZCLAORDEN':
        d.module.orden(dato)
    else:
        d.module.luma(dato == 'inv')
    return True
'''

if ui.op('btn_tab_show_hub') is None or C is None or C.op('mezcla_lib') is None:
    print('[--] ui_mezcla: falta la UI o la mezcla (setup_blend_visesc.py + setup_mezcla.py)')
else:
    for c in [c for c in ui.children if c.name.startswith(('btn_mez_', 'par_show_mezcla', 'mez_', 'mezbar_'))]:
        if c.valid:
            c.destroy()
    d = ui.op('uimod_mezcla') or ui.create(textDAT, 'uimod_mezcla')
    d.text = MOD
    d.nodeX, d.nodeY = -600, -750
    # la pestana vieja (escondida: ui_orden_show.py pone las nuevas y lee cuales existen)
    hub = ui.op('btn_tab_show_hub')
    t = ui.op('btn_tab_show_mezcla')
    if t is not None:
        t.destroy()
    t = ui.copy(hub, name='btn_tab_show_mezcla')
    for tg in list(t.tags):
        t.tags.remove(tg)
    t.par.text = 'MEZCLA'
    t.store('tipo', 'TAB')
    t.store('dato', 'show:mezcla')
    acento = COL['SHOW']
    ax, ay, aw, ah = ui.fetch('show_area')
    y = ay + ah
    hecho = []

    def marca(b, activo, col):
        """Lo elegido: gris claro (SEL) + una linea fina de color abajo (como el titulo de columna). Menos color,
        pero se distingue de un vistazo. Apagado, la linea es del color del boton (no se ve)."""
        for k, ch in enumerate('rgb'):
            v = col[k] if isinstance(col[k], str) else '%g' % col[k]
            setp(b, ['bordera' + ch], '(%s) if %s else %g' % (v, activo, CTRL[k]), expr=True)
        setp(b, ['bottomborder'], 'bordera')
        setp(b, ['bottomborderi'], 'bordera')

    def seccion(nombre, titulo):
        global y
        y -= 22
        t = texto(ui, nombre, ax + 4, y, aw - 4, 20, titulo, BG, 11, tinta=TXT2)
        setp(t, ['alignx'], 'left')          # titulos de seccion a la izquierda, como en los paneles
        hecho.append(t)

    # COMO ESTA
    y -= 36
    hecho.append(texto(ui, 'mez_estado', ax, y, aw, 34, ML + '.texto()', SUP, 13, expr=True, negrita=True))
    # MODO: 2 filas de 4 (tactil: 52 px)
    seccion('mez_tit_modo', 'MODO')
    modos = C.op('mezcla_lib').module.MODOS
    n, hb = 4, 42      # 42 px (con la seccion CAPA B ya no cabian a 52)
    bw = (aw - (n - 1) * 6) // n
    for i, (clave, etiqueta) in enumerate(modos):
        fila, col = i // n, i % n
        b = texto(ui, 'btn_mez_' + clave, ax + col * (bw + 6), y - (fila + 1) * (hb + 6), bw, hb, etiqueta, CTRL, 13, negrita=True)
        pintar(b, "%s.actual() == %r" % (ML, clave), SEL, tinta_on=(1.0, 1.0, 1.0))
        marca(b, "%s.actual() == %r" % (ML, clave), acento)
        b.store('tipo', 'MEZCLA'); b.store('dato', clave)
        hecho.append(b)
    y -= 2 * (hb + 6)
    # ORDEN de las capas (2026-12-01): lo normal es el CCTV arriba; se puede invertir
    seccion('mez_tit_orden', 'ORDEN  ·  quien va arriba')
    ow = (aw - 6) // 2
    y -= 38
    for nombre, lab, clave, x0 in (('btn_mez_ordencctv', 'CCTV ARRIBA  ·  normal', 'escena', ax),
                                   ('btn_mez_ordenvis', 'VISUAL ARRIBA  ·  invertido', 'visual', ax + ow + 6)):
        b = texto(ui, nombre, x0, y, ow, 38, lab, CTRL, 12, negrita=True)
        pintar(b, "%s.visual_arriba() == %s" % (ML, clave == 'visual'), SEL, tinta_on=(1.0, 1.0, 1.0))
        marca(b, "%s.visual_arriba() == %s" % (ML, clave == 'visual'), COL['VISUAL'] if clave == 'visual' else COL['ESCENA'])
        b.store('tipo', 'MEZCLAORDEN'); b.store('dato', clave)
        hecho.append(b)
    # CAPA B (2026-12-10): con que se mezcla el visual, POR CATEGORIA (pedido del usuario): ESCENA (camaras) ·
    # VISUAL (red de nodos o shader) · SINTE (sinte de video); las flechas cambian dentro de la categoria elegida.
    _v = [(it[2], it[1], 'sinte' if es_sinte(R.op(it[0])) else 'visual') for it in banco('VISUAL')]
    if C.fetch('visualb_opciones', None, search=False) != _v:   # solo si cambia: store() avisa a expresiones de paneles ya destruidos y tumbaba a TD (setup_ui.guarda, 2026-12-11)
        C.store('visualb_opciones', _v)
    seccion('mez_tit_b', 'CAPA B  ·  con que se mezcla el visual')
    y -= 38
    cwb, fw = 96, 40
    hay = set(o[2] for o in C.fetch('visualb_opciones'))
    for i, (clave, lab, col) in enumerate((('escena', 'ESCENA', COL['ESCENA']), ('visual', 'VISUAL', COL['VISUAL']),
                                           ('sinte', 'SINTE', COL['VISUAL']))):
        b = texto(ui, 'btn_mez_b_' + clave, ax + i * (cwb + 6), y, cwb, 38, lab, CTRL, 12, negrita=True,
                  tinta=TXT if (clave == 'escena' or clave in hay) else TXT2)
        pintar(b, "%s.clase_b() == %r" % (ML, clave), SEL, tinta_on=(1.0, 1.0, 1.0))
        marca(b, "%s.clase_b() == %r" % (ML, clave), col)
        b.store('tipo', 'MEZCLAB'); b.store('dato', clave)
        hecho.append(b)
    x1 = ax + 3 * (cwb + 6)
    for nombre, lab, dato, x0 in (('btn_mez_b_prev', '◀', '-', x1), ('btn_mez_b_next', '▶', '+', ax + aw - fw)):
        b = texto(ui, nombre, x0, y, fw, 38, lab, CTRL, 14)
        b.store('tipo', 'MEZCLAB'); b.store('dato', dato)
        hecho.append(b)
    b = texto(ui, 'btn_mez_b_vis', x1 + fw + 4, y, aw - (x1 - ax) - 2 * (fw + 4), 38, "%s.nombre_visual_b()" % ML, CTRL, 12,
              expr=True, negrita=True)
    pintar(b, "%s.capa_b() == 'visualb'" % ML, SEL, tinta_on=(1.0, 1.0, 1.0))
    b.store('tipo', 'MEZCLAB'); b.store('dato', 'visualb')
    hecho.append(b)
    # LUMA
    seccion('mez_tit_luma', 'LUMA')
    lw = (aw - 6) // 2
    y -= 38
    for nombre, lab, inv, x0 in (('btn_mez_luma', 'LUMA KEY  ·  quita lo oscuro del de arriba', False, ax),
                                 ('btn_mez_lumainv', 'LUMA INV.  ·  quita lo claro del de arriba', True, ax + lw + 6)):
        b = texto(ui, nombre, x0, y, lw, 38, lab, CTRL, 12, negrita=True)
        pintar(b, "%s.luma_es(%s)" % (ML, inv), SEL, tinta_on=(1.0, 1.0, 1.0))
        marca(b, "%s.luma_es(%s)" % (ML, inv), acento)
        b.store('tipo', 'MEZCLALUMA'); b.store('dato', 'inv' if inv else '')
        hecho.append(b)
    # NIVELES = faders del MIDI Mix
    seccion('mez_tit_niveles', 'NIVELES  ·  los faders 1 · 2 · 3 del MIDI Mix')
    # cada fader con el color de su capa (VISUAL morado, CCTV azul de ESCENA, FX GLOBALES el de SHOW): menos azul
    # AL GOLPE (2026-12-01): a la derecha de cada fader; prendido = la capa entra con cada kick (setup_mezcla.py)
    wg = 118
    for par, lab, nota, col, golpe in (('Nivelvisual', 'VISUAL', 'fader 1', COL['VISUAL'], 'Golpevisual'),
                                       ('Opacidad', 'CCTV', 'fader 2', COL['ESCENA'], 'Golpecctv'),
                                       ('Fxglobales', 'FX GLOBALES', 'fader 3', acento, 'Golpefx')):
        y -= 36 + 6
        if hasattr(C.par, golpe):
            g = texto(ui, 'btn_mez_golpe_' + golpe.lower(), ax + aw - wg, y, wg, 36, 'AL GOLPE', CTRL, 12, negrita=True)
            on = "op('/project1/blend_vis_esc').par.%s" % golpe
            pintar(g, on, tuple(v * 0.7 for v in col), tinta_on=(1.0, 1.0, 1.0))
            g.store('tipo', 'MEZCLAGOLPE'); g.store('dato', golpe)
            hecho.append(g)
        hecho += barra_tactil(ui, 'mezbar_' + par.lower(), ax, y, aw - (wg + 6 if hasattr(C.par, golpe) else 0), 36, "%s.norm_vivo(%r) if absTime.frame >= 0 else 0" % (MZ, par),
                              "%s.txt_vivo(%r, %r, %r) if absTime.frame >= 0 else ''" % (MZ, par, lab, nota), tuple(v * 0.55 for v in col), TXT,
                              "%s.poner(%r, u)" % (MZ, par))
    # LUMA (ajuste fino)
    seccion('mez_tit_lumaaj', 'AJUSTE DEL LUMA  ·  solo con LUMA prendido')
    y -= 34 + 6                          # las tres en una fila (no cabian una debajo de otra)
    wr = 92                              # Reset del luma al final de la fila
    lw3 = (aw - wr - 3 * 6) // 3
    for i, (par, lab) in enumerate((('Lumamin', 'DESDE'), ('Lumamax', 'HASTA'), ('Soft', 'SUAVIDAD'))):
        hecho += barra_tactil(ui, 'mezbar_' + par.lower(), ax + i * (lw3 + 6), y, lw3, 34, "%s.norm(%r)" % (MZ, par),
                              "%s.txt(%r, %r)" % (MZ, par, lab), (0.30, 0.30, 0.32), TXT2,
                              "%s.poner(%r, u)" % (MZ, par), size=12)
    r = texto(ui, 'btn_mez_lumareset', ax + aw - wr, y, wr, 34, 'Reset', CTRL, 12, tinta=ROJO)
    r.store('tipo', 'MEZCLALUMARESET'); r.store('dato', '')
    hecho.append(r)
    tagear('tab_show_mezcla', hecho)
    # los botones nuevos nacen visibles: volver a aplicar la pestana de SHOW que esta abierta (si no, corrido suelto,
    # MEZCLA queda encimada en AJUSTES / EN VIVO; visto en el POSE_LAB 2026-12-01)
    try:
        ui.op('ui_lib').module.tab('show', ui.fetch('tab_show', 'hub', search=False))
    except Exception:
        pass
    print('[ok] pestana MEZCLA (estilo nuevo): %d modos + luma + 3 niveles + ajuste del luma' % len(modos))
