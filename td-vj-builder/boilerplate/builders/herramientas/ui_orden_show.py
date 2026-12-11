# ui_orden_show.py — columna SHOW en 5 pestanas (usabilidad: lo que se usa en vivo a la vista, lo de preparar junto).
#   EN VIVO (audio en vivo) · CIELO · VIDEOS · FX GLOBALES · AJUSTES; dentro de AJUSTES un selector CONTROLES · SALIDA
#   debajo de BLACKOUT (el contenido de esas dos baja 34 px para dejarle lugar). Las pestanas viejas quedan ocultas:
#   todo sigue funcionando igual por dentro (tab('show', clave)). Quita los botones UFO / AVION repetidos de CIELO
#   (estan junto a BLACKOUT). setup_ui.py lo corre al final. Corre una vez por UI armada.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
ACENTO, CTRL, TXT2 = (0.25, 0.78, 0.85), (0.17, 0.17, 0.18), (0.60, 0.61, 0.64)
AJ = ('hub', 'led')
# orden (pedido del usuario 2026-12-01): lo que se toca en show primero -> EN VIVO · MEZCLA · FX GLOBALES · VIDEOS ·
# PILOTO · [CIELO] · AJUSTES. Solo salen las que el show tiene.
TOP = [('audio', 'EN VIVO'), ('mezcla', 'MEZCLA'), ('fxg', 'FX GLOBALES'), ('videos', 'VIDEOS'), ('piloto', 'PILOTO'),
       ('cielo', 'CIELO'), ('previz', 'PREVIZ'), ('ajustes', 'AJUSTES')]
# PILOTO solo si el show tiene auto_piloto (la pastilla AUTO de la barra lleva aqui); MEZCLA si hay setup_mezcla.py
SUB = [('hub', 'CONTROLES'), ('led', 'SALIDA')]

MOD = '''# uimod_orden — pestanas de SHOW en 4 + selector de AJUSTES (lo escribe builders/herramientas/ui_orden_show.py)
AJ = %r


def elegir(tipo, dato):
    u = parent()
    if tipo == 'SHOW4':
        clave = dato
        if dato == 'ajustes':
            clave = u.fetch('ajustes_ult', 'hub', search=False)
        u.op('ui_lib').module.tab('show', clave)
        return True
    if tipo == 'AJUSTE':
        u.store('ajustes_ult', dato)
        u.op('ui_lib').module.tab('show', dato)
        return True
    return False
''' % (AJ,)
TS = "op('/project2/ui_perform').fetch('tab_show', 'hub', search=False)"


def pinta(b, activo, color_on=ACENTO):
    for k, c in enumerate('rgb'):
        for pre, on, off in (('bgcolor', color_on[k], CTRL[k]), ('fontcolor', 1.0, TXT2[k])):
            p = getattr(b.par, pre + c)
            p.expr = '(%g if %s else %g) if absTime.frame >= 0 else %g' % (on, activo, off, off)
            p.mode = ParMode.EXPRESSION


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    return o


hub = U.op('btn_tab_show_hub') if U is not None else None
bo = U.op('btn_blackout') if U is not None else None
if hub is None or bo is None:
    print('[--] ui_orden_show: falta la UI')
elif U.op('btn_show4_audio') is not None:
    print('[--] ui_orden_show: ya aplicado en esta UI')
else:
    # solo las pestanas que este show tiene (CIELO / VIDEOS / SALIDA son de algunos shows)
    TOP = [(k, l) for k, l in TOP if k == 'ajustes' or U.op('btn_tab_show_' + k) is not None]
    SUB = [(k, l) for k, l in SUB if U.op('btn_tab_show_' + k) is not None]
    AJ = tuple(k for k, _ in SUB)
    d = U.op('uimod_orden') or U.create(textDAT, 'uimod_orden')
    d.text = MOD.replace('AJ = %r' % (('hub', 'led'),), 'AJ = %r' % (AJ,))
    d.nodeX, d.nodeY = -600, -1050
    x3, y, h = hub.par.x.eval(), hub.par.y.eval(), hub.par.h.eval()
    cw = int(U.op('tit_show').par.w.eval())
    # 1 · pestanas viejas fuera de la vista (siguen existiendo: tab() las sigue pintando, nadie las ve)
    for c in [c for c in U.children if c.isPanel and c.name.startswith('btn_tab_show_') and not c.name.endswith('callbacks')]:
        c.par.display = False
        c.par.enable = False
    # 2 · las 4 nuevas
    w = cw // len(TOP)
    for i, (k, lab) in enumerate(TOP):
        b = copia(hub, 'btn_show4_' + k)
        b.par.display, b.par.enable = True, True
        b.par.x, b.par.y, b.par.w, b.par.h = x3 + i * w, y, w - 2, h
        b.par.text = lab
        act = ("%s in %r" % (TS, AJ)) if k == 'ajustes' else ("%s == %r" % (TS, k))
        pinta(b, act)
        b.store('tipo', 'SHOW4')
        b.store('dato', k)
    # 3 · selector de AJUSTES debajo de BLACKOUT; su contenido baja 34 px
    lim = bo.par.y.eval() - 4
    ys = lim - 32
    ws = cw // max(1, len(SUB))
    for i, (k, lab) in enumerate(SUB if len(SUB) > 1 else []):     # con una sola (CONTROLES) no hace falta selector
        b = copia(hub, 'btn_ajuste_' + k)
        b.par.x, b.par.y, b.par.w, b.par.h = x3 + i * ws, ys, ws - 2, 30
        b.par.text = lab
        pinta(b, "%s == %r" % (TS, k), (0.36, 0.36, 0.38))     # opcion elegida = gris claro (SEL), no cian
        b.par.display.expr = "%s in %r" % (TS, AJ)
        b.par.enable.expr = b.par.display.expr
        b.store('tipo', 'AJUSTE')
        b.store('dato', k)
    baja = 34 if len(SUB) > 1 else 0
    for c in U.children:
        if not c.isPanel or not any(t in ('tab_show_' + k for k in AJ) for t in c.tags):
            continue
        if c.par.y.mode != ParMode.CONSTANT or c.par.h.mode != ParMode.CONSTANT:
            continue                                   # los que van con expresion siguen a su panel
        if c.par.h.eval() <= 150:                      # botones, filas, cuadros: bajan todos parejo
            c.par.y = c.par.y.eval() - baja
        else:                                          # paneles grandes: se acortan por arriba (el pie no se mueve)
            c.par.h = c.par.h.eval() - baja
    hp = U.op('par_show_hub')
    if hp is not None:
        for clave in ('h_con', 'h_sin'):
            v = hp.fetch(clave, None, search=False)
            if v is not None:
                hp.store(clave, v - baja)
    # 4 · CIELO (si el show lo tiene): los botones del cielo ya estan junto a BLACKOUT; ahi solo queda HUMO, a todo lo ancho
    for n in ('btn_cielo_ufo', 'btn_cielo_avion'):
        if U.op(n) is not None:
            U.op(n).destroy()
    hm = U.op('btn_cielo_humo')
    if hm is not None:
        hm.par.x, hm.par.w = x3, cw
    # 5 · la onda y las bandas ya estan en EN VIVO: en CONTROLES fuera (el panel de parametros usa ese espacio)
    S = op('/project2/show')
    if hasattr(S.par, 'Vermonitor'):
        S.par.Vermonitor = False
        U.op('ui_lib').module.ondas()
    print('[ok] SHOW en %d: %s · AJUSTES (%s)' % (len(TOP), ' · '.join(l for k, l in TOP if k != 'ajustes'),
                                                  ' · '.join(l for _, l in SUB)))
