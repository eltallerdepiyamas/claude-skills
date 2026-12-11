# ui.py de test_previz — pestana PREVIZ en la columna SHOW de la UI de perform.
#   Arriba: el previz EN VIVO (lo que esta al aire, en el escenario 3D). Debajo, en secciones:
#   VISTA (orbita · frente · publico · FOH · iso · dron · lado) · ESCENA (cada carpeta de PLANOS con escena.json
#   + FABRICA) · PARA EL CLIENTE (ventana · fotos · video · reel) y el estado.
# Solo cocina con la pestana a la vista (o la ventana abierta / grabando): oculta no gasta.
# Idempotente. setup_ui.py la corre (modulos.py ACCION='ui') antes de ui_orden_show.py.
import os
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
P = op('/project1/previz')
ACENTO = (0.25, 0.78, 0.85)            # SHOW
SEL = (0.36, 0.36, 0.38)               # lo elegido dentro de la pestana: gris claro (regla de la UI)
CTRL, BG, TXT, TXT2 = (0.17, 0.17, 0.18), (0.07, 0.07, 0.08), (0.93, 0.93, 0.95), (0.60, 0.61, 0.64)
VISTAS = [('orbita', 'ORBITA'), ('frente', 'FRENTE'), ('publico', 'PUBLICO'), ('foh', 'FOH'),
          ('iso', 'ISO'), ('dron', 'DRON'), ('lado', 'LADO')]
PV = "op('/project1/previz')"

ELEGIR = '''# uimod_previz — clics de la pestana PREVIZ (lo escribe modulos/test_previz/ui.py; no editar aqui)


def elegir(tipo, dato):
    P = op('/project1/previz')
    if P is None or tipo not in ('PVVISTA', 'PVESCENA', 'PVACCION'):
        return False
    if tipo == 'PVVISTA':
        P.par.Vista = dato
    elif tipo == 'PVESCENA':
        if dato == '':
            P.op('previz_lib').module.quitar_planos()
        else:
            P.par.Planos = dato
            P.op('previz_lib').module.cargar_planos()
    else:
        getattr(P.par, dato).pulse()
    return True


def estado():
    """linea corta para la pestana: escena · vista · lo que este haciendo (sin los mensajes largos de carga)"""
    P = op('/project1/previz')
    if P is None:
        return ''
    esc = P.par.Planos.eval().split('/')[-1].replace('_', ' ').upper() if P.par.Escena.eval() else 'FABRICA'
    txt = 'ESCENA %s  ·  VISTA %s' % (esc, P.par.Vista.eval().upper())
    e = P.par.Estado.eval()
    if e and 'escena' not in e.lower() and len(e) < 38:
        txt += '  ·  ' + e.upper()
    return txt
'''


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    return o


def colores(o, bg, tinta=TXT):
    for k, c in enumerate('rgb'):
        for pre, v in (('bgcolor', bg), ('fontcolor', tinta)):
            p = getattr(o.par, pre + c, None)
            if p is not None:
                p.expr = ''
                p.mode = ParMode.CONSTANT
                p.val = v[k]


def elegido(o, cond):
    """fondo gris claro cuando cond (expresion) es verdad"""
    for k, c in enumerate('rgb'):
        p = getattr(o.par, 'bgcolor' + c)
        p.expr = '(%g if %s else %g) if absTime.frame >= 0 else %g' % (SEL[k], cond, CTRL[k], CTRL[k])
        p.mode = ParMode.EXPRESSION
        f = getattr(o.par, 'fontcolor' + c)
        f.expr = '(%g if %s else %g) if absTime.frame >= 0 else %g' % (TXT[k], cond, TXT2[k], TXT2[k])
        f.mode = ParMode.EXPRESSION


def escenas():
    """carpetas de PLANOS/ con escena.json: (ruta relativa, etiqueta)"""
    raiz = os.path.join(project.folder, 'PLANOS')
    out = []
    if os.path.isfile(os.path.join(raiz, 'escena.json')):
        out.append(('PLANOS', 'PLANOS'))
    if os.path.isdir(raiz):
        for n in sorted(os.listdir(raiz)):
            if os.path.isfile(os.path.join(raiz, n, 'escena.json')):
                out.append(('PLANOS/' + n, n.replace('_', ' ').upper()))
    return out


def fila(nombre_pre, items, x, y, w, h, tipo, cond_fn, hecho, gap=4):
    """botones parejos en una fila: items = [(dato, texto)]"""
    n = max(1, len(items))
    bw = (w - gap * (n - 1)) // n
    for i, (dato, texto) in enumerate(items):
        b = copia(PLANTILLA, '%s%d' % (nombre_pre, i))
        b.par.x, b.par.y, b.par.w, b.par.h = x + i * (bw + gap), y, bw, h
        b.par.text = texto
        colores(b, CTRL, TXT2)
        if cond_fn is not None:
            elegido(b, cond_fn(dato))
        b.store('tipo', tipo)
        b.store('dato', dato)
        hecho.append(b)


def titulo(nombre, texto, x, y, w, hecho):
    t = copia(PLANTILLA, nombre)
    t.par.x, t.par.y, t.par.w, t.par.h = x, y, w, 20
    t.par.text = texto
    colores(t, BG, TXT2)
    for p in ('alignx',):
        if hasattr(t.par, p):
            try:
                t.par.alignx = 'left'
            except Exception:
                pass
    t.unstore('tipo')
    hecho.append(t)


PLANTILLA = U.op('btn_thumbs') if U is not None else None
if U is None or P is None or U.op('btn_tab_show_hub') is None or PLANTILLA is None:
    print('[--] test_previz/ui: falta la UI o /project1/previz (instalar el modulo test_previz)')
else:
    for c in [c for c in U.children if c.name.startswith(('pv_', 'btn_pv_', 'tit_pv_', 'txt_pv_'))]:
        c.destroy()
    d = U.op('uimod_previz') or U.create(textDAT, 'uimod_previz')
    d.text = ELEGIR
    d.nodeX, d.nodeY = -600, -400
    hub = U.op('btn_tab_show_hub')
    hecho = []

    # pestana PREVIZ (ui_orden_show.py la acomoda junto a las demas)
    t = copia(hub, 'btn_tab_show_previz')
    t.par.text = 'PREVIZ'
    t.store('tipo', 'TAB')
    t.store('dato', 'show:previz')
    t.store('rgb', ACENTO)

    x3 = hub.par.x.eval()
    cw = int(U.op('tit_show').par.w.eval()) if U.op('tit_show') is not None else 626
    ax, ay, aw, ah = U.fetch('show_area', [x3, 10, cw, 560], search=False)
    top = ay + ah
    bh, th, g = 34, 20, 6

    # el previz en vivo, 16:9 arriba
    vh = min(aw * 9 // 16, ah - (th + g) - 3 * (th + bh + g) - 4)     # lo mas grande que quepa arriba de los botones
    vw = vh * 16 // 9
    v = U.create(containerCOMP, 'pv_vista')
    v.par.x, v.par.y, v.par.w, v.par.h = ax + (aw - vw) // 2, top - vh, vw, vh
    v.par.top = P.path + '/out1'
    v.par.bgalpha = 1
    for k, c in enumerate('rgb'):
        setattr(v.par, 'bgcolor' + c, BG[k])
    hecho.append(v)
    y = top - vh - g

    # estado (lo que dice el previz: escena cargada, fotos, grabando...)
    st = copia(PLANTILLA, 'txt_pv_estado')
    st.par.x, st.par.y, st.par.w, st.par.h = ax, y - th, aw, th
    st.par.text.expr = "op('/project2/ui_perform/uimod_previz').module.estado() if absTime.frame >= 0 else ''"
    colores(st, BG, TXT2)
    st.unstore('tipo')
    hecho.append(st)
    y -= th + g

    titulo('tit_pv_vista', 'VISTA', ax, y - th, aw, hecho)
    y -= th
    fila('btn_pv_vista_', VISTAS, ax, y - bh, aw, bh, 'PVVISTA',
         lambda dato: "%s.par.Vista.eval() == %r" % (PV, dato), hecho)
    y -= bh + g

    esc = escenas() + [('', 'FABRICA')]
    titulo('tit_pv_escena', 'ESCENA', ax, y - th, aw, hecho)
    y -= th
    fila('btn_pv_esc_', esc, ax, y - bh, aw, bh, 'PVESCENA',
         lambda dato: ("(%s.par.Escena.eval() != '' and %s.par.Planos.eval() == %r)" % (PV, PV, dato)) if dato
         else "%s.par.Escena.eval() == ''" % PV, hecho)
    y -= bh + g

    titulo('tit_pv_cliente', 'PARA EL CLIENTE', ax, y - th, aw, hecho)
    y -= th
    acciones = [('Ver', 'VENTANA'), ('Fotos', 'FOTOS DE LAS VISTAS'), ('Grabar', 'GRABAR VIDEO'), ('Reel', 'REEL DE VISUALES')]
    fila('btn_pv_acc_', acciones, ax, y - bh, aw, bh, 'PVACCION', None, hecho)
    gb = U.op('btn_pv_acc_2')
    if gb is not None and hasattr(P.par, 'Grabando'):       # GRABAR en ambar mientras graba
        for k, c in enumerate('rgb'):
            p = getattr(gb.par, 'bgcolor' + c)
            p.expr = '(%g if %s.par.Grabando.eval() else %g) if absTime.frame >= 0 else %g' % ((1.0, 0.62, 0.04)[k], PV, CTRL[k], CTRL[k])
            p.mode = ParMode.EXPRESSION

    for o in hecho:
        o.tags.add('tab_show_previz')
    ul = U.op('ui_lib').module
    ts = U.fetch('tab_show', 'hub', search=False)
    ul.tab('show', ts)
    print('[ok] pestana PREVIZ · vista en vivo %dx%d · %d vistas · escenas: %s' % (vw, vh, len(VISTAS), ', '.join(e[1] for e in esc)))
