import json
# ─────────────────────────────────────────────────────────────
# setup_ui.py — UI de PERFORM (/project2/ui_perform, 1920x1080). Idempotente.
# Una columna por lo que el proyecto TENGA (si no hay FX, no hay columna FX):
#   ESCENA  -> el layout activo de escena_modular (su pagina Layout: 5 sliders + extras)
#   VISUAL  -> el visual activo (lo que sale por switch2; pagina Visual)
#   FX      -> el FX activo (lo que sale por switch23; pagina Filter)
#   SHOW    -> hub /project2/show: Color · Audio · Resolucion, con la salida final
# Cada columna: titulo con el nombre de lo activo · preview · parametros (se editan ahi mismo).
# Todo sigue solo a lo activo (expresiones): no hay que reconstruir al cambiar de escena / visual / FX;
# SI hay que correrlo otra vez cuando el proyecto gana o pierde visuales / FX (aparece la columna).
# La ventana de perform (/perform) apunta aqui. La UI anterior (container1, opviewer1-4,
# parameter1-4, button2 "Mode Switch" y su cadena) se va a /project2/_respaldo/ui_vieja.
# ─────────────────────────────────────────────────────────────
import os, glob, re

# CAJA NEGRA (2026-12-11): si TD truena de verdad (violacion de acceso), Python deja escrito en
# control/crash_log.txt en que linea de que script iba cada hilo. Se prende una vez por sesion de TD.
import sys, faulthandler
if getattr(sys, '_tdvj_caja_negra', None) is None:
    try:
        sys._tdvj_caja_negra = open(project.folder + '/control/crash_log.txt', 'a', encoding='utf-8')
        sys._tdvj_caja_negra.write('==== %s · pid %d' % (project.name, os.getpid()) + chr(10))
        sys._tdvj_caja_negra.flush()
        faulthandler.enable(sys._tdvj_caja_negra, all_threads=True)
    except Exception:
        pass
R = op('/project2')
ESC = '/project2/base17/escena_modular'
W, H = 1920, 1080
TOP_H, TITLE_H, PREV_H, GAP = 56, 44, 300, 10
TH_COLS = 4      # 4x2 por pagina: dos filas iguales
TH_PAG = 8       # con mas de 8, ESCENA (1-8 / 9-16) y VISUAL (CH10 / CH11) se dividen en paginas (pads de arriba del Beatstep)
TH_TXT = 16
# FX GLOBALES de /project1, en el orden de la cadena: una sola pestana FX GLOBALES (ui_fx_globales.py,
# con la cadena, ON y A/B de cada uno; VVEB entra ahi si esta instalado)
FX_GLOBALES = [('fb', 'FEEDBACK', '/project1/feedback_HSV1'), ('cb', 'CIRCUIT B.', '/project1/curcuitBending1')]
TAB_H = 30
# paginas del hub que NO van en el selector de CONTROLES (tienen pestana o panel propio)
HUB_FUERA = ('VVeb', 'Piloto', 'Repertorio', 'Vigia', 'Setlist', 'Titulos', 'UFO', 'AVION', 'HUMO', 'Pantallas')   # UFO/AVION/HUMO: pestana CIELO · Pantallas: SALIDA > TEST PATTERN
# CONTROLES en dos grupos, en orden de uso (lo que no este en ninguno va al final de DURANTE)
HUB_GRUPOS = (('ANTES DEL SHOW', ('Dispositivos', 'Resolucion', 'Salida', 'MIDI', 'Aprender MIDI', 'Candado', 'Switcher')),
              ('DURANTE EL SHOW', ('Audio', 'Tempo', 'Paleta de color', 'Correccion de color', 'Ensayo', 'Logo')))
# pagina Logo: solo si el show la pide (proyecto.json -> "logo": true)
HUB_ETIQUETA = {'Correccion de color': 'Correccion de color', 'Paleta de color': 'Paleta de color',
                'Salida': 'NDI / Spout'}     # la pagina se sigue llamando Salida; "Salida" en la UI es la pantalla (pestana SALIDA)
# solo estas paginas del hub en CONTROLES (por prefijo), p. ej. ('Paleta', 'Audio'). Vacio = todas menos HUB_FUERA.
HUB_SOLO = ()
# ── TEMA (regla del usuario: la UI se piensa como una app de Apple, modo oscuro) ──────────────────
# Fondos neutros en tres niveles, texto blanco / gris, un acento por columna (colores de sistema de Apple).
# El color fuerte solo marca lo ACTIVO; el rojo, solo lo destructivo (BLACKOUT, RESET) o un fallo real.
BG = (0.07, 0.07, 0.08)            # fondo de la app
SUP = (0.11, 0.11, 0.12)           # superficies: titulos de columna, barras de estado
CTRL = (0.17, 0.17, 0.18)          # controles en reposo: botones, pestanas inactivas, thumbs sin elegir
TXT = (0.93, 0.93, 0.95)           # texto principal
TXT2 = (0.60, 0.61, 0.64)          # texto secundario (etiquetas, lecturas)
SEL = (0.36, 0.36, 0.38)           # opcion ELEGIDA dentro de una pestana (gris claro, como Apple): el color se queda para lo AL AIRE
ROJO = (1.0, 0.27, 0.23)
AMBAR = (1.0, 0.62, 0.04)
COL = {'ESCENA': (0.04, 0.52, 1.0), 'VISUAL': (0.75, 0.35, 0.95), 'FX': (1.0, 0.62, 0.04),
       'SHOW': (0.25, 0.78, 0.85), 'CAMARAS': (0.19, 0.82, 0.35)}
FUENTE = 'Inter'                   # la mas cercana a SF; si no esta instalada, Segoe UI (siempre en Windows)
UI_VIEJA = ['container1', 'opviewer1', 'opviewer2', 'opviewer3', 'opviewer4',
            'parameter1', 'parameter2', 'parameter3', 'parameter4',
            'button2', 'null2']
# OJO: logic67 / logic68 / chopexec36 / chopexec37 NO van aqui: en shows con mas pads son cadenas de pads
# (p. ej. logic67 = pad de la fila 49 de table1 en Casa Bacardi). Mandarlas al respaldo rompe esos pads.


def tiene_pagina(rango, pagina):
    for n in rango:
        b = R.op('base%d' % n)
        if b is not None and any(p.name == pagina for p in b.customPages):
            return True
    return False


def secciones():
    s = []
    if op(ESC) is not None:
        e = "op('%s').op(op('%s').par.Modoescena.eval())" % (ESC, ESC)
        s.append(('ESCENA', e, 'Layout', "op('%s/master_video')" % ESC))
    if tiene_pagina(range(1, 17), 'Visual'):
        s.append(('VISUAL', "op('/project2/vis_knobs_lib').module.active_base()", 'Visual', "op('/project2/master_visuales')"))
    if tiene_pagina(list(range(18, 33)) + list(range(38, 46)), 'Filter'):
        s.append(('FX', "op('/project2/fx_knobs_lib').module.active_base()", 'Filter', "op('/project2/master_fx')"))
    if R.op('show') is not None:
        s.append(('SHOW', "op('/project2/show')", 'Correccion* Audio Resolucion', "op('/project1/color_final') or op('/project2/master_fx')"))
    return s


def setp(o, names, value, expr=False):
    """Pone el primer parametro que exista de `names` (los nombres cambian entre versiones de TD)."""
    for n in names:
        p = getattr(o.par, n, None)
        if p is not None:
            if expr:
                p.expr = value
            else:
                p.val = value
            return n
    return None


_TZ = [None]


def traza(x):
    """Rastro en control/ui_log.txt (se abre en build()): el ultimo renglon = lo ultimo que se hizo si TD se cuelga."""
    f = _TZ[0]
    if f is not None:
        try:
            f.write(x + chr(10))
            f.flush()
            os.fsync(f.fileno())
        except Exception:
            pass


def panel(parent, tipo, name, x, y, w, h):
    traza('+ ' + name)
    o = parent.op(name) or parent.create(tipo, name)
    o.par.x, o.par.y, o.par.w, o.par.h = x, y, w, h
    return o


def color(o, rgb, alpha=1.0):
    for k, c in enumerate('rgb'):
        setp(o, ['bgcolor' + c], rgb[k])
    setp(o, ['bgalpha'], alpha)


UI_LIB = '''# ui_lib — funciones de la UI de perform (lo escribe setup_ui.py; no editar aqui)
def cinco(o, pagina):
    """Nombres de los 5 sliders de rol (los primeros 5 numeros de la pagina, sin colores)."""
    if o is None:
        return ''
    pg = next((g for g in o.customPages if g.name == pagina), None)
    if pg is None:
        return ''
    names = [p.name for p in pg.pars if (p.isFloat or p.isInt) and p.style not in ('RGB', 'RGBA', 'XY', 'XYZ', 'UV', 'UVW', 'WH')]
    return ' '.join(names[:5]) or 'NADA'


def paginas(o, pagina):
    """Pestanas del panel: la pagina de rol + las extra de la base (ui_paginas, menos ui_quitar) + Audio. (de ACHAL)"""
    quita = set(o.storage.get('ui_quitar', ())) if o is not None else set()
    mas = [g for g in (o.storage.get('ui_paginas', ()) if o is not None else ()) if g not in quita]
    return ' '.join([pagina] + mas + ['Audio'])


def todos(o, pagina):
    """Los parametros que el panel ensena: rol + pestanas extra + Audio, menos la paleta del album (Color1-5)
    y lo que la base oculta (store 'ui_ocultar' = controles que en ESE pad no hacen nada; una seccion sin nada
    visible se oculta con su titulo). (de ACHAL)"""
    if o is None:
        return ''
    out = []
    quita = set(o.storage.get('ui_quitar', ()))
    mas = tuple(g for g in o.storage.get('ui_paginas', ()) if g not in quita)
    oculta = set(o.storage.get('ui_ocultar', ())) | set(o.storage.get('ui_ocultar_paleta', ())) | {'Color1', 'Color2', 'Color3', 'Color4', 'Color5'}
    for g in o.customPages:
        if g.name not in (pagina, 'Audio') + mas:
            continue
        hdr, sec = None, []
        for p in list(g.pars) + [None]:
            if p is None or p.style == 'Header':
                if sec:
                    out.extend(([hdr] if hdr else []) + sec)
                if p is None:
                    break
                hdr, sec = p.tupletName, []
                continue
            n = p.tupletName
            if n not in oculta and n not in out and n not in sec:
                sec.append(n)
    return ' '.join(out) or 'NADA'


FUNDIDO = 0.8        # segundos del fundido del boton BLACKOUT (a negro y de regreso)


def fundir_master(destino, seg=None):
    """Lleva show.Master a destino con una rampa suave, cuadro por cuadro."""
    p = op('/project2/show').par.Master
    a = float(p.eval())
    n = max(2, int((FUNDIDO if seg is None else seg) * project.cookRate))
    serie = parent().fetch('fundido_n', 0, search=False) + 1      # un fundido nuevo cancela al anterior
    parent().store('fundido_n', serie)
    for i in range(1, n + 1):
        t = i / float(n)
        t = t * t * (3.0 - 2.0 * t)
        run("if op('/project2/ui_perform').fetch('fundido_n', 0, search=False) == args[1]: op('/project2/show').par.Master = args[0]",
            a + (destino - a) * t, serie, delayFrames=i)


def sin_senal(i):
    """Camara i mostrando VIVO, con el dispositivo activo, pero sin cuadros entrando.
    En SOL / VID / VIS no avisa aunque la capturadora este abierta (Vivo prendido / En vivo del hub)."""
    v = op('/project2/base17/escena_modular/cam' + str(i) + '_vivo')
    f = op('/project2/base17/escena_modular/cam' + str(i) + '_fuente')
    c = op('info_cam' + str(i))
    if v is None or c is None or not v.par.active.eval():
        return False
    if f is not None and int(f.par.index.eval()) != 2:      # 2 = vivo (entradas.MODOS)
        return False
    return c['capture_fps'] < 1


def salida_estado():
    """(texto, nivel) de la salida: 0 bien · 1 aviso (sale pero nadie recibe) · 2 apagada.
    Spout no sabe cuantos lo reciben: nunca pasa a aviso. Lo pinta el chip de la barra."""
    S = op('/project2/show')
    n = op('/project1/ndiout1')
    s = op('/project1/spoutout1')
    c = op('info_ndi')
    tipo = S.par.Salidatipo.eval() if hasattr(S.par, 'Salidatipo') else 'ndi'
    if tipo == 'apagada':
        return ('NDI / Spout · apagado', 0)   # apagado a proposito: gris, no es un fallo
    partes, nivel = [], 0
    if tipo in ('ndi', 'ambos') and n is not None:
        if not n.par.active.eval():
            partes.append('NDI apagado')
            nivel = 2
        else:
            k = int(c['num_connected']) if c is not None and c['num_connected'] is not None else 0
            if k < 1:
                partes.append('NDI · sin receptor')
                nivel = max(nivel, 1)
            else:
                partes.append('NDI · ' + str(k) + (' receptor' if k == 1 else ' receptores'))
    if tipo in ('spout', 'ambos'):
        if s is None or not s.par.active.eval():
            partes.append('Spout apagado')
            nivel = 2
        else:
            partes.append('Spout' if tipo == 'ambos' else 'Spout · enviando')
    return ('  ·  '.join(partes) or 'Sin salida', nivel)


CHIP_TINTA = ((0.78, 0.80, 0.83), (0.98, 0.70, 0.22), (0.96, 0.33, 0.30))    # bien · aviso · apagado


def chip_tinta(k):
    return CHIP_TINTA[salida_estado()[1]][k]


def candado():
    """MODO SHOW puesto (show.Modoshow, builders/herramientas/setup_modo_show.py)."""
    p = getattr(op('/project2/show').par, 'Modoshow', None)
    return bool(p.eval()) if p is not None else False


def elegir(tipo, dato):
    # botones de modulos (show_setlist, show_titulos...): cada uno deja un Text DAT uimod_<nombre> en la UI
    # con elegir(tipo, dato) -> True si el boton era suyo
    for d in parent().findChildren(name='uimod_*', depth=1):
        try:
            if d.module.elegir(tipo, dato):
                return
        except Exception as e:
            debug('ui: ' + d.name + ': ' + str(e))
    if tipo == 'HUBPAG':
        # selector de paginas de CONTROLES: el panel del hub ensena solo esa
        parent().op('par_show_hub').par.pagescope = dato
        parent().store('hub_pag', dato)
        return
    if tipo == 'PILOTO':
        # chip AUTO de la barra de arriba: prende / apaga el piloto automatico (setup_piloto.py)
        p = getattr(op('/project2/show').par, 'Pilotoauto', None)
        if p is not None:
            p.val = not p.eval()
        return
    if tipo == 'PILOTOSIG':
        p = getattr(op('/project2/show').par, 'Pilotosiguiente', None)
        if p is not None:
            p.pulse()
        return
    if tipo in ('MODOSHOW', 'CANDADOAJ'):
        p = getattr(op('/project2/show').par, 'Modoshow' if tipo == 'MODOSHOW' else 'Candadoajustes', None)
        if p is not None:
            p.val = not p.eval()
            lib = op('/project2/show/modoshow_lib')
            if lib is not None:
                lib.module.aplicar()        # de inmediato (el parameterexecute lo repite, es idempotente)
        return
    if tipo == 'BLACKOUT':
        # fundido a negro; otro toque regresa al nivel que tenia (el candado nunca lo bloquea)
        p = op('/project2/show').par.Master
        if parent().fetch('en_negro', False, search=False) and p.eval() < 0.5:
            parent().store('en_negro', False)
            fundir_master(parent().fetch('master_antes', 1.0, search=False) or 1.0)
        else:
            if p.eval() > 0.02:
                parent().store('master_antes', p.eval())
            parent().store('en_negro', True)
            fundir_master(0.0)
        return
    if candado() and tipo in ('THUMBS', 'FUENTE', 'CAMFUENTE'):
        return      # con candado: ni recapturar thumbs (congela) ni cambiar fuentes
    if tipo == 'ESCENA':
        op('%s').par.Modoescena = dato
    elif tipo == 'VISUAL':
        op('/project2/switch2').par.index = int(dato)
    elif tipo == 'FX':
        op('/project2/switch23').par.index = int(dato)
    elif tipo == 'FUENTE':
        e = op('%s')
        e.par.Fuente = dato
        for i in range(1, 7):
            getattr(e.par, 'Fuente%%d' %% i).val = 'global'
    elif tipo == 'CAMFUENTE':
        i, m = dato.split(':')
        getattr(op('%s').par, 'Fuente' + i).val = m
    elif tipo == 'CAM':
        op('%s').par.Menu2 = dato
    elif tipo == 'LEDVISTA':
        op('led_ui_lib').module.vista(dato)
    elif tipo == 'TAB':
        # 'grupo:clave' abre una pestana; 'show:hub:Pagina' ademas abre esa pagina de CONTROLES
        # (p. ej. la pastilla NDI de la barra lleva directo a NDI / Spout)
        partes = dato.split(':')
        tab(partes[0], partes[1])
        if partes[0] == 'show' and partes[1] in ('hub', 'led'):
            parent().store('ajustes_ult', partes[1])      # el selector CONTROLES / SALIDA de AJUSTES lo sigue
        if len(partes) > 2 and parent().op('par_show_hub') is not None:
            parent().op('par_show_hub').par.pagescope = partes[2]
            parent().store('hub_pag', partes[2])
    elif tipo == 'RESET':
        resetear(activo(dato))
    elif tipo == 'THUMBS':
        return actualizar_thumbs()
    elif tipo == 'RESETFB':
        return resetear_feedbacks()
    elif tipo in PAG_TIPO:
        parent().store(PAGINAS[PAG_TIPO[tipo]][0], int(dato))
        paginar()


def activo(tipo):
    if tipo == 'ESCENA':
        e = op('%s')
        return e.op(e.par.Modoescena.eval())
    lib = 'vis_knobs_lib' if tipo == 'VISUAL' else 'fx_knobs_lib'
    return op('/project2/' + lib).module.active_base()


def resetear(c):
    """Sliders del activo a su default + reloj y feedback a cero."""
    if c is None:
        return
    for pg in c.customPages:
        if pg.name in ('Layout', 'Visual', 'Filter'):
            for p in pg.pars:
                if (p.isFloat or p.isInt) and p.style not in ('RGB', 'RGBA') and p.mode == ParMode.CONSTANT:
                    p.val = p.default
    f = c.op('tdvj_fase')
    if f is not None:
        f.par.resetpulse.pulse()
    for t in c.findChildren(type=feedbackTOP):
        t.par.resetpulse.pulse()


def tab(grupo, clave):
    parent().store('tab_' + grupo, clave)      # pestana abierta (p. ej. el modo VVEB del MIDI Mix la lee)
    pre = 'tab_%%s_' %% grupo
    for c in parent().children:
        for t in c.tags:
            if t.startswith(pre):
                c.par.display = t == pre + clave
                c.par.enable = t == pre + clave     # oculto = no recibe clicks
    # segmented control: la activa con el acento de su columna y texto blanco; las demas grises (tema de setup_ui.py)
    acento = {'media': (0.04, 0.52, 1.0), 'show': (0.25, 0.78, 0.85)}[grupo]
    for c in parent().children:
        if c.isCOMP and c.name.startswith('btn_tab_%%s_' %% grupo) and not c.name.endswith('callbacks'):
            on = c.name == 'btn_tab_%%s_%%s' %% (grupo, clave)
            c.par.bgcolorr, c.par.bgcolorg, c.par.bgcolorb = acento if on else (0.17, 0.17, 0.18)
            if hasattr(c.par, 'fontcolorr'):
                c.par.fontcolorr, c.par.fontcolorg, c.par.fontcolorb = (1.0, 1.0, 1.0) if on else (0.60, 0.61, 0.64)
    ondas()
    paginar()
    # vistas dentro de una pestana (p. ej. FX GLOBALES: tarjetas / ajustes): cada uimod_* puede traer al_tab(grupo, clave)
    for d in parent().findChildren(name='uimod_*', depth=1):
        f = getattr(d.module, 'al_tab', None)
        if f is not None:
            try:
                f(grupo, clave)
            except Exception as e:
                debug('ui al_tab: ' + d.name + ': ' + str(e))


def actualizar_thumbs():
    # Vuelve a capturar cada thumb como se ve ahorita, sin reconstruir nada.
    n = 0
    for c in parent().children:
        if c.isCOMP and c.name.startswith('th_') and c.fetch('fuente', None, search=False):
            o = op(c.fetch('fuente'))
            if o is not None and o.parent().fetch('thumb_fijo', False, search=False):
                continue                        # thumb FIJO (store thumb_fijo en la base, de ACHAL): no se pisa
            if o is not None:
                o.cook(force=True)
                o.save(project.folder + '/' + c.fetch('ruta'))
                c.op('img_p/img').par.reloadpulse.pulse()
                n += 1
    return n


def resetear_feedbacks():
    # Busca todos los Feedback TOP cada vez: los que se creen despues entran solos.
    n = 0
    for r in (op('/project1'), op('/project2')):
        for o in r.findChildren(type=feedbackTOP):
            if '/_respaldo' not in o.path:
                o.par.resetpulse.pulse()
                n += 1
    return n


# Pestanas de canal (como el Beatstep): ESCENA = CH9 1-8 / 9-16 · VISUAL = CH10 / CH11 pads de arriba ·
# FX = CH10 / CH11 pads de abajo. (llave de pagina, prefijo de botones, acento, preview de su pestana)
PAGINAS = {'escena': ('pag_escena', 'btn_pag_', (0.04, 0.52, 1.0), 'prev_escena'),
           'visual': ('pag_visual', 'btn_pagv_', (0.75, 0.35, 0.95), None),
           'fx': ('pag_fx', 'btn_pagf_', (1.0, 0.62, 0.04), 'prev_fx')}
PAG_TIPO = {'PAG': 'escena', 'PAGV': 'visual', 'PAGF': 'fx'}


def paginar():
    # Solo se ven los thumbs de la pagina elegida, y solo con la pestana de su columna abierta.
    u = parent()
    for g, (llave, bp, acento, prev) in PAGINAS.items():
        if u.op(bp + '1') is None:
            continue
        p = u.fetch(llave, 1, search=False)
        pv = u.op(prev) if prev else None
        vis = True if pv is None else bool(pv.par.display.eval())
        for c in u.children:
            if c.isCOMP and c.name.startswith(('th_%%s_' %% g, 'lab_%%s_' %% g)) and c.name.rsplit('_', 1)[1].isdigit():
                on = vis and min(int(c.name.rsplit('_', 1)[1]) // 8 + 1, 2) == p     # pagina 2 = del 8 en adelante
                c.par.display = on
                c.par.enable = on
        for n in (1, 2):
            b = u.op(bp + str(n))
            if b is not None:
                b.par.bgcolorr, b.par.bgcolorg, b.par.bgcolorb = acento if n == p else (0.17, 0.17, 0.18)
                b.par.fontcolorr, b.par.fontcolorg, b.par.fontcolorb = (1.0, 1.0, 1.0) if n == p else (0.60, 0.61, 0.64)


def al_aire(g):
    if g == 'visual':
        return int(op('/project2/switch2').par.index.eval())
    if g == 'fx':
        return int(op('/project2/switch23').par.index.eval())
    return op('/project2/base17/escena_modular').par.Modoescena.eval()


def seguir_canal(g='visual'):
    # La pestana salta a la pagina de lo que acaba de salir al aire (solo al cambiar: navegar a mano no se pelea
    # hasta el siguiente cambio).
    u = parent()
    llave, bp = PAGINAS[g][0], PAGINAS[g][1]
    if u.op(bp + '1') is None:
        return
    a = al_aire(g)
    for c in u.children:
        if c.isCOMP and c.name.startswith('th_%%s_' %% g) and c.name.rsplit('_', 1)[1].isdigit() and c.fetch('dato', None, search=False) == a:
            p = min(int(c.name.rsplit('_', 1)[1]) // 8 + 1, 2)
            if p != u.fetch(llave, 1, search=False):
                u.store(llave, p)
                paginar()
            return


def ondas():
    # Interruptor del hub (Audio > Ver onda y analisis): oculta las vistas y da su lugar a los parametros.
    u = parent()
    pc = u.op('par_show_hub')
    if pc is None or u.op('onda') is None:
        return
    prendido = bool(op('/project2/show').par.Vermonitor.eval())
    ver = prendido and bool(pc.par.display.eval())
    for n in ('onda', 'bandas'):
        u.op(n).par.display = ver
        u.op(n).par.enable = ver
    pc.par.h = pc.fetch('h_con' if prendido else 'h_sin')


def tipo_escena(o):
    if o is None:
        return '-'
    return 'SINGLE CAM' if 'tdvj_fam_singlecam' in o.tags else 'MULTIVIEW'


def nombre(o):
    """Como se llama lo activo: la escena por su etiqueta del menu; lo demas por su nombre."""
    if o is None:
        return '-'
    esc = op('%s')
    if o.parent() == esc and hasattr(esc.par, 'Modoescena'):
        m = esc.par.Modoescena
        if o.name in m.menuNames:
            return m.menuLabels[list(m.menuNames).index(o.name)].upper()
    return o.fetch('nombre', o.name, search=False).upper()


def fxcam():
    """FX de camara al aire (columna FX: switch23); None si no hay ninguno (base17 = escena limpia, Sin FX)."""
    try:
        o = activo('FX')
    except Exception:
        return None
    return None if o is None or o.name == 'base17' else o


def fxcam_txt():
    """Pastilla FX CAMARA de la barra (2026-12-01): que nunca haya un FX de camara al aire sin que se sepa."""
    o = fxcam()
    return 'FX CAMARA  ·  ' + (nombre(o) if o is not None else 'ninguno')
''' % ((ESC,)*6)


_NADA = object()


def guarda(o, clave, valor):
    """store SOLO si el valor cambio. CAUSA DE LOS CUELGUES AL ARMAR (2026-12-11, cazado con control/crash_log.txt):
    store() avisa a todas las expresiones que leen esa clave con fetch(), y al rehacer la UI varias de esas
    expresiones vivian en paneles recien destruidos -> violacion de acceso dentro de TD (se quedaba "No responde"
    con un CrashAutoSave vacio; la linea era b.store('nombre', n) de nombre_de_base). Guardar lo mismo que ya
    estaba no avisa a nadie, asi que al rehacer no se toca ninguna expresion vieja."""
    if o.fetch(clave, _NADA, search=False) != valor:
        o.store(clave, valor)


def nombre_de_base(b):
    """Nombre legible del visual / FX: sale del archivo de su builder (setup_base2_destellos.py -> Destellos),
    salvo que la base traiga un nombre puesto a mano (store 'nombre_fijo', de ACHAL)."""
    fijo = b.fetch('nombre_fijo', '', search=False)
    if fijo:
        guarda(b, 'nombre', fijo)
        return fijo
    for g in glob.glob(project.folder + '/builders/*/setup_%s_*.py' % b.name):
        n = os.path.basename(g)[:-3].split('_', 2)[2].replace('_', ' ').title()
        guarda(b, 'nombre', n)
        return n
    return b.name


def es_ia(b):
    """La base corre un modelo de IA (pose, manos, cara, recorte, profundidad, pintura): gasta GPU aparte del
    visual. Lo dicen sus tags (usa_ia_*, fx_pose / ia_escena los ponen) o un Select que lee de un modulo ia_*."""
    if any(t.startswith('usa_ia') for t in b.tags):
        return True
    for s in b.findChildren(type=selectTOP, maxDepth=2):
        if '/project2/ia_' in str(s.par.top.eval() or ''):
            return True
    return False


RE_SINTE = re.compile(r'\blzx\b|lzx_sinte|sinte\.py|sandin|videomancer|rutt|\betra\b|wavefold|colorizer|mainbow|video synth',
                      re.I)


def es_sinte(b):
    """Visual de SINTESIS DE VIDEO (el modulo lzx_sinte, Sandin, howler, Rutt/Etra...): va en la pestana SINTES de la
    columna VISUAL (pedido del usuario 2026-12-02). Mismo criterio que la categoria SINTES del catalogo
    (tools/catalogo/indexar.py, etiqueta LZX): el texto de su builder y, si viene del catalogo, el de su paquete."""
    if b is None:
        return False
    if b.op('sinte_ctl') is not None or 'sinte' in b.tags:
        return True
    if b.fetch('es_sinte', None, search=False) is not None:
        return b.fetch('es_sinte')
    txt = ''
    for g in glob.glob(project.folder + '/builders/*/setup_%s_*.py' % b.name):
        t = open(g, encoding='utf-8', errors='replace').read()
        txt += t
        m = re.search(r"\[catalogo\] colocado desde visuales/(\w+)", t.split(chr(10), 1)[0])
        if m:
            for f in ('setup.py', 'visual.json'):
                q = project.folder + '/visuales/%s/%s' % (m.group(1), f)
                if os.path.isfile(q):
                    txt += open(q, encoding='utf-8', errors='replace').read()
    r = bool(RE_SINTE.search(txt))
    guarda(b, 'es_sinte', r)
    return r


def pad_de(tabla_fila):
    t = R.op('table1')
    if t is None or tabla_fila >= t.numRows:
        return ''
    m = re.match(r'ch(\d+)n(\d+)', t[tabla_fila, 0].val)
    return 'ch%s n%s' % m.groups() if m else ''


def canal_pad(nombre, k):
    """Entrada k del switch -> 'canal-pad' real del Beatstep (segun table1; pads 1-8 arriba, 9-16 abajo)."""
    if nombre == 'VISUAL':
        return '10-%d' % (k + 1) if k < 8 else ('11-%d' % (k - 7) if k < 16 else '')
    if k < 8:
        return '10-%d' % (k + 9)
    return '11-%d' % (k + 4) if k < 13 else ('11-%d' % (k - 4) if k < 16 else '')


def banco(nombre):
    """[(id, etiqueta, dato, TOP, expresion de activo, pad)] de lo que se puede elegir."""
    out = []
    if nombre == 'ESCENA':
        e = op(ESC)
        for i, (n, l) in enumerate(zip(e.par.Modoescena.menuNames, e.par.Modoescena.menuLabels)):
            if e.op(n) is not None:
                pad = '9-%d' % (i + 1) if i < 16 else ''      # canal-pad del Beatstep (1-8 arriba, 9-16 abajo)
                out.append((n, l, n, e.op(n).op('out1'), "op('%s').par.Modoescena == '%s'" % (ESC, n), pad))
    else:
        vis = nombre == 'VISUAL'
        sw, pag = (R.op('switch2'), 'Visual') if vis else (R.op('switch23'), 'Filter')
        if not vis:                     # entrada 0 de switch23 = escena limpia: apagar el FX
            out.append(('fx_off', 'SIN FX', 0, op(ESC).op('master_video'), "op('%s').par.index == 0" % sw.path, canal_pad('FX', 0)))
        for k in range(len(sw.inputs)):
            b = R.op('vis_knobs_lib' if vis else 'fx_knobs_lib').module.resolve(sw.inputs[k])
            if b is not None and any(p.name == pag for p in b.customPages):
                pad = canal_pad(nombre, k)
                if es_ia(b):            # IA: corre un modelo (gasta GPU aparte); se ve en el pad, antes del canal-pad
                    pad = ('IA  ' + pad).strip()
                out.append((b.name, nombre_de_base(b), k, b.op('out1'), "op('%s').par.index == %d" % (sw.path, k), pad))
    return out


def marco(ui, name, x, y, w, h, top_expr, activo, rgb):
    """Thumb con marco: gris en reposo, del color de su grupo cuando esta activo. Click en el marco."""
    c = panel(ui, containerCOMP, name, x, y, w, h)
    for k, ch in enumerate('rgb'):
        getattr(c.par, 'bgcolor' + ch).expr = '%g if %s else %g' % (rgb[k], activo, CTRL[k])
    c.par.bgalpha = 1
    d = c.create(containerCOMP, 'img_p')
    d.par.x, d.par.y, d.par.w, d.par.h = 3, 3, w - 6, h - 6
    return c, d


def thumbs(ui, nombre, x, ytop, cw):
    """Banco de imagenes capturadas (no en vivo: asi no cocinan las escenas apagadas). Click = elegir."""
    items = banco(nombre)
    if not items:
        return ytop
    os.makedirs(project.folder + '/control/thumbs', exist_ok=True)
    # Pestanas de canal siempre (aunque la segunda este vacia), de 8 en 8 como los pads del Beatstep
    PEST = {'ESCENA': ('btn_pag_%d', 'PAG', ('CH9   ·   ESCENAS 1 - 8', 'CH9   ·   ESCENAS 9 - 16')),
            'VISUAL': ('btn_pagv_%d', 'PAGV', ('CH10   ·   VISUALES 1 - 8', 'CH11   ·   VISUALES 9 - 16')),
            'FX': ('btn_pagf_%d', 'PAGF', ('CH10   ·   FX  (pads de abajo)', 'CH11   ·   FX  (pads de abajo)'))}
    pag = TH_PAG if nombre in PEST else 10 ** 6
    off = 30 if nombre in PEST else 0
    if off:
        wb = (cw - 4) // 2
        nb, tp, txts = PEST[nombre]
        for n, txt in enumerate(txts, start=1):
            b = texto(ui, nb % n, x + (n - 1) * (wb + 4), ytop - 26, wb, 26, txt, CTRL, 12, tinta=TXT2)
            b.store('tipo', tp)
            b.store('dato', n)
    # VISUAL con SINTES: pagina 1 = VISUALES, pagina 2 = SINTES (en orden), en vez de CH10 / CH11 del Beatstep
    slot = {}
    chips = False
    sin = vis = []
    if nombre == 'VISUAL':
        sin = [it for it in items if es_sinte(R.op(it[0]))]
        vis = [it for it in items if it not in sin]
        guarda(ui, 'sintes_vis', [it[2] for it in sin])        # entradas de switch2 que son sintes (botones del MIDI Mix)
        if sin and solo_sintes():           # lab de sintes: solo ellos, sin pestanas (los demas visuales no salen)
            for n in (1, 2):
                b = ui.op(PEST['VISUAL'][0] % n)
                if b is not None:
                    b.destroy()
            off = 0
            items, vis = sin, []
            slot = {it[0]: pag + k for k, it in enumerate(sin)}
            guarda(ui, 'pag_visual', 2)
        elif sin and len(vis) <= pag and len(sin) <= 2 * pag:
            slot = {it[0]: k for k, it in enumerate(vis)}
            slot.update({it[0]: pag + k for k, it in enumerate(sin)})
            for n, txt in ((1, 'VISUALES'), (2, 'SINTES')):
                b = ui.op(PEST['VISUAL'][0] % n)
                if b is not None:
                    b.par.text = txt
        elif sin:
            print('[--] setup_ui: %d visuales y %d sintes no caben en 8 + 8; quedan por canal del Beatstep' % (len(vis), len(sin)))
    # VISUALES | SINTES: hasta 6 por fila en vez de pasar a una segunda fila. Cada fila de thumbs le quita alto al
    # mapa del MIDI Mix (modulos/lzx_sinte/ui.py), que se tiene que ver lo mas grande posible (pedido 2026-12-02)
    # Con mas de 6 sintes (2026-12-10: con 13 el mapa se hizo chico y "asi no vale la pena que se vea") los sintes
    # van como FICHAS con su nombre (sin miniatura), en 2 filas: ocupan lo mismo que una fila de miniaturas y el
    # mapa conserva su tamano completo. La pestana SINTES acepta hasta 16.
    cols = TH_COLS
    if slot:
        cols = max(TH_COLS, min(6, max(len(vis), min(len(sin), 6))))
        chips = len(sin) > 6
    CH = 46                                 # alto de una ficha
    ccols = 7 if len(sin) <= 14 else 8
    ctw = (cw - (ccols - 1) * 4) // ccols
    # Fichas por CLASE (2026-12-10, pedido del usuario: separar los que generan de los que alteran una senal de video):
    # una fila GENERAN y otra PROCESAN VIDEO, cada una con su letrero a la izquierda. La clase la guarda cada
    # instrumento al construirse (sinte_clase: modulos/lzx_sinte/sinte.py). Con una sola clase, o mas de 8 en una, como antes.
    # Un renglon por clase (hasta 8; mas siguen en otro renglon). Tres renglones encogian el mapa del MIDI MIX, que debe
    # quedar en 624 x 335: por eso con mas de 5 fichas el letrero se angosta y el nombre baja a 9 pt (cabe VIDEOMANCER).
    clases, CLW, CPER, cfilas = {}, 104, 8, 0
    if chips:
        grupos = [[it[0] for it in sin if (R.op(it[0]).fetch('sinte_clase', 'generador', search=False) == 'procesador') == pr]
                  for pr in (False, True)]
        if all(grupos) and max(len(g) for g in grupos) <= 2 * CPER:
            nmax = min(CPER, max(len(g) for g in grupos))
            CLW = 104 if nmax <= 5 else 64
            ctw = (cw - CLW - nmax * 4) // nmax
            for f, (g, txt) in enumerate(zip(grupos, ('GENERAN', 'PROCESAN VIDEO' if CLW > 64 else 'PROCESAN'))):
                texto(ui, 'lab_visual_%d' % (90 + f), x, ytop - off - (cfilas + 1) * (CH + 4), CLW, CH, txt, BG, 10, tinta=TXT2)
                for k, fid in enumerate(g):
                    clases[fid] = (x + CLW + 4 + (k % CPER) * (ctw + 4), ytop - off - (cfilas + k // CPER + 1) * (CH + 4))
                cfilas += (len(g) + CPER - 1) // CPER
    tw = (cw - (cols - 1) * 4) // cols
    th = tw * 9 // 16
    alto = th + TH_TXT + 4
    lugares = []
    for i, (fid, label, dato, top, activo, pad) in enumerate(items):
        ruta = 'control/thumbs/%s.jpg' % fid
        if top is not None and not (top.parent().fetch('thumb_fijo', False, search=False) and os.path.exists(project.folder + '/' + ruta)):
            top.cook(force=True)                # los thumbs FIJOS no se pisan al rehacer la UI (de ACHAL)
            top.save(project.folder + '/' + ruta)
        # VISUAL y FX: el lugar es la entrada del switch = el pad real (10-1..10-8 pagina 1, 11-x pagina 2);
        # los pads vacios quedan como hueco. ESCENA: en orden del menu.
        i = dato if nombre in ('VISUAL', 'FX') and isinstance(dato, int) else i
        if fid in slot:                     # VISUALES / SINTES: en orden dentro de su pestana (sin canal-pad)
            i = slot[fid]
            pad = 'IA' if pad.startswith('IA') else ''
        lugares.append(i)
        if chips and fid in slot and i >= pag:      # ficha de sinte: marco + nombre encima (el toque lo recibe img_p)
            k = i - pag
            px, py = x + (k % ccols) * (ctw + 4), ytop - off - (k // ccols + 1) * (CH + 4)
            if clases:
                px, py = clases[fid]
            c, d = marco(ui, 'th_%s_%d' % (nombre.lower(), i), px, py, ctw, CH, None, activo, COL[nombre])
            c.store('tipo', nombre)
            c.store('dato', dato)
            lab = texto(ui, 'lab_%s_%d' % (nombre.lower(), i), px + 2, py + 3, ctw - 4, CH - 6, label.upper(), BG, 11 if ctw >= 96 else 9)
            lab.par.clickthrough = True
            lab.par.layer = c.par.layer.eval() + 1      # encima del marco (misma capa = se perdia el nombre)
            for kk, ch in enumerate('rgb'):
                getattr(lab.par, 'fontcolor' + ch).expr = '%g if %s else %g' % (TXT[kk], activo, TXT2[kk])
            continue
        pi = i - pag if (fid in slot and i >= pag) else i % pag
        px, py = x + (pi % cols) * (tw + 4), ytop - off - (pi // cols + 1) * alto
        c, d = marco(ui, 'th_%s_%d' % (nombre.lower(), i), px, py + TH_TXT, tw, th, None, activo, COL[nombre])
        if top is not None:
            c.store('fuente', top.path)
            c.store('ruta', ruta)
        img = d.create(moviefileinTOP, 'img')
        img.par.file = ruta
        img.par.outputresolution = 'eighth'   # thumbs ligeros
        d.par.top = img.path
        c.store('tipo', nombre)
        c.store('dato', dato)
        lab = texto(ui, 'lab_%s_%d' % (nombre.lower(), i), px, py, tw, TH_TXT, (label.upper() + '   ' + pad).strip(), BG, 10)
        for k, ch in enumerate('rgb'):      # la etiqueta del elegido en blanco, las demas en gris
            getattr(lab.par, 'fontcolor' + ch).expr = '%g if %s else %g' % (TXT[k], activo, TXT2[k])
    if slot:                                # VISUALES | SINTES: el alto de la pestana mas alta
        h1 = ((len(vis) + cols - 1) // cols) * alto
        h2 = (cfilas if clases else (len(sin) + ccols - 1) // ccols) * (CH + 4) if chips else ((len(sin) + cols - 1) // cols) * alto
        return ytop - off - max(h1, h2) - 6
    filas = (max(l % pag for l in lugares) + 1 + cols - 1) // cols if lugares else 0
    if nombre in PEST and not slot:        # con pestanas: siempre el alto de una pagina llena (la otra puede tener mas)
                                           # (VISUALES | SINTES ya mide las dos paginas arriba: no reservar de mas)
        filas = max(filas, (min(max(lugares) + 1, pag) + cols - 1) // cols)
    return ytop - off - filas * alto - 6


def barra_tactil(ui, nombre, x, y, w, h, norm_expr, txt_expr, relleno, tinta, al_tocar, size=13):
    """Barra que se toca / arrastra con el dedo (pantalla tactil). Tres piezas HERMANAS, no hijas:
    <nombre>_fondo (riel + relleno = norm_expr) y <nombre>_txt debajo, y <nombre> = zona de toque vacia y
    transparente encima (con hijos dentro, el toque se lo comian los hijos y la barra no se movia, 2026-12-01).
    relleno / tinta: (r, g, b) fijos o 3 expresiones. al_tocar: codigo Python con la variable u (0-1)."""
    f = panel(ui, containerCOMP, nombre + '_fondo', x, y, w, h)
    color(f, CTRL)
    r = panel(f, containerCOMP, 'relleno', 0, 0, w, h)
    r.par.w.expr = 'max(0, int((%s) * %d))' % (norm_expr, w)
    for k, ch in enumerate('rgb'):
        v = relleno[k]
        setp(r, ['bgcolor' + ch], v, expr=isinstance(v, str))
    setp(r, ['bgalpha'], 1.0)
    t = texto(ui, nombre + '_txt', x, y, w, h, txt_expr, CTRL, size, expr=True, negrita=True)
    setp(t, ['bgalpha'], 0.0)
    for k, ch in enumerate('rgb'):
        v = tinta[k]
        setp(t, ['fontcolor' + ch], v, expr=isinstance(v, str))
    for o in (f, t):
        setp(o, ['enable'], False)
    f.par.layer, t.par.layer = 1, 2
    c = panel(ui, containerCOMP, nombre, x, y, w, h)          # zona de toque: vacia, transparente, encima
    setp(c, ['bgalpha'], 0.0)
    c.par.layer = 3
    px = ui.op(nombre + '_drag') or ui.create(panelexecuteDAT, nombre + '_drag')
    px.par.panels = c.name
    px.par.panelvalue = '*'
    px.par.offtoon = True
    px.par.valuechange = True
    px.text = chr(10).join(['# barra tactil %s (setup_ui.barra_tactil): tocar / arrastrar = valor' % nombre,
                            'def _poner(u):',
                            '    u = max(0.0, min(1.0, u))',
                            '    ' + al_tocar,
                            '',
                            'def _vivo(pv):', '    # al rehacer la UI el panel se destruye y TD avisa con un panelValue ya invalido: se ignora (llenaba el textport)', '    try:', '        return pv.name', '    except Exception:', '        return None', '',
                            'def onOffToOn(panelValue):',
                            "    if _vivo(panelValue) == 'lselect':",
                            '        _poner(panelValue.owner.panel.u.val)',
                            '    return',
                            '',
                            'def onValueChange(panelValue, prev):',
                            "    if _vivo(panelValue) == 'u' and panelValue.owner.panel.lselect.val:",
                            '        _poner(panelValue.val)',
                            '    return', ''])
    return [f, t, c]


def barra_master(ui, x, y, w, h):
    """MASTER (show.Master, todo el show a negro) como barra tactil junto a BLACKOUT.
    Lo que importa en vivo es VERLO: lleno = 100 %; ambar si no esta arriba (alguien bajo el fader del MIDI Mix)."""
    M = "op('/project2/show').par.Master"
    for n in ('master_drag',):              # version anterior (con hijos: no se movia)
        if ui.op(n) is not None:
            ui.op(n).destroy()
    viejo = ui.op('master_bar')
    if viejo is not None and viejo.op('relleno') is not None:
        viejo.destroy()
    return barra_tactil(ui, 'master_bar', x, y, w, h, M, "'MASTER  ' + str(int(round(%s * 100))) + ' %%'" % M,
                        ['%g if %s >= 0.98 else %g' % ((0.30, 0.31, 0.33)[k], M, AMBAR[k] * 0.55) for k in range(3)],
                        ['%g if %s >= 0.98 else %g' % (TXT[k], M, AMBAR[k]) for k in range(3)],
                        "op('/project2/show').par.Master = round(u, 2)", size=14)


def texto(ui, name, x, y, w, h, txt, rgb, size=16, expr=False, tinta=TXT, negrita=False):
    t = panel(ui, textCOMP, name, x, y, w, h)
    setp(t, ['text'], txt, expr=expr)
    fp = getattr(t.par, 'font', None)
    if fp is not None:
        fp.val = FUENTE if FUENTE in fp.menuNames else 'Segoe UI'
    for k, ch in enumerate('rgb'):
        setp(t, ['fontcolor' + ch], tinta[k])
    # REGLA DE LA UI (de LJ): un texto siempre se lee. Si no cabe en su ancho, baja la letra y se parte en
    # renglones, nunca se corta. El Text COMP solo parte renglones con Type = 'multiline'; scaletofit es la
    # ultima red: si aun asi no cabe en el panel, encoge la letra.
    setp(t, ['type'], 'multiline')
    setp(t, ['wordwrap'], True)
    setp(t, ['scaletofit'], 'onlyshrink')
    chico = max(9, int(round(size * 0.72)))
    for n in ('fontsizex', 'fontsize'):
        q = getattr(t.par, n, None)
        if q is not None:
            # baja poco a poco hasta que cabe (antes saltaba de golpe a 72 %%): 0.55 x tamano por letra = Inter / Segoe
            q.expr = ("max(%d, min(%d, (me.par.w - 12) / max(1, 0.55 * max([len(' '.join(r.split())) "
                      "for r in str(me.par.text.eval()).split(chr(10))] or [1]))))" % (min(9, chico), size))
            break
    setp(t, ['fontbold', 'bold'], negrita)
    color(t, rgb)
    return t


def titulo_col(ui, name, x, y, w, h, txt, acento, expr=False):
    """Titulo de columna: superficie neutra, texto blanco y una linea fina del color de la columna abajo."""
    t = texto(ui, name, x, y, w, h, txt, SUP, 18, expr=expr, negrita=True)
    for k, ch in enumerate('rgb'):
        setp(t, ['bordera' + ch], acento[k])
    setp(t, ['bottomborder'], 'bordera')
    setp(t, ['bottomborderi'], 'bordera')
    return t


def pintar(o, activo, on, off=CTRL, tinta_on=TXT, tinta_off=TXT2):
    """Control con dos estados (como un segmented control de Apple): relleno y tinta segun `activo` (expresion)."""
    for k, ch in enumerate('rgb'):
        getattr(o.par, 'bgcolor' + ch).expr = '%g if %s else %g' % (on[k], activo, off[k])
        p = getattr(o.par, 'fontcolor' + ch, None)
        if p is not None:
            p.expr = '%g if %s else %g' % (tinta_on[k], activo, tinta_off[k])


def imagen(ui, name, x, y, w, h, top_expr):
    """Preview sin marco de viewer: container con el TOP."""
    c = panel(ui, containerCOMP, name, x, y, w, h)
    c.par.top.expr = top_expr
    color(c, (0.0, 0.0, 0.0))
    return c


def tagear(tag, ops):
    for o in ops:
        o.tags.add(tag)


def _preview_expr(cw):
    """Devuelve expresiones (w_expr, h_expr, x_expr_fmt) para que el preview de la UI respete
    DINAMICAMENTE el aspect del canvas del show (W/H del hub). Al cambiar W/H desde la pestaña
    Resolucion, el preview se adapta solo sin necesidad de reconstruir la UI."""
    max_h = PREV_H - 8
    max_w = cw - 16
    asp = "(op('/project2/show').par.W / max(op('/project2/show').par.H, 1))"
    # ancho = min(max_w, max_h * aspect); alto = min(max_h, max_w / aspect).
    w_expr = "int(min(%d, %d * %s))" % (max_w, max_h, asp)
    h_expr = "int(min(%d, %d / max(%s, 0.1)))" % (max_h, max_w, asp)
    return w_expr, h_expr


def _bind_preview_dims(cont, base_x, ytop, cw, w_expr, h_expr):
    """Ata w, h, x (centrado horizontal) e y (fondeado abajo) del container a expresiones."""
    cont.par.w.expr = w_expr
    cont.par.h.expr = h_expr
    cont.par.x.expr = "%d + (%d - me.par.w) / 2" % (base_x, cw)
    cont.par.y.expr = "%d - me.par.h" % ytop


def contenido(ui, nombre, x, ytop, cw, opexpr, pagina, prev, tag, tipo_expr):
    """preview -> thumbs -> barra 'que es' + RESET -> parametros (todo lo de un tab)."""
    antes = set(ui.children)
    w_expr, h_expr = _preview_expr(cw)
    # placeholder; luego las expr las ajustan
    cont = imagen(ui, 'prev_' + nombre.lower(), x, ytop - (PREV_H - 8), cw, PREV_H - 8, prev)
    _bind_preview_dims(cont, x, ytop, cw, w_expr, h_expr)
    y = thumbs(ui, nombre, x, ytop - PREV_H - 6, cw)
    rgb = COL[nombre]
    texto(ui, 'tipo_' + nombre.lower(), x, y - 34, cw - 130, 34, tipo_expr, SUP, 14, expr=True, negrita=True)
    b =texto(ui, 'btn_reset_' + nombre.lower(), x + cw - 124, y - 34, 124, 34, 'Reset', CTRL, 13, tinta=ROJO)
    b.store('tipo', 'RESET')
    b.store('dato', nombre)
    pc = panel(ui, parameterCOMP, 'par_' + nombre.lower(), x, GAP, cw, y - 34 - GAP - 4)
    setp(pc, ['op'], opexpr, expr=True)
    setp(pc, ['pagescope'], "op('ui_lib').module.paginas(%s, '%s')" % (opexpr, pagina), expr=True)   # + pestanas extra (ui_paginas)
    setp(pc, ['pagenames'], True)      # pestanas nativas: sus parametros / Audio
    setp(pc, ['parscope'], "op('ui_lib').module.todos(%s, '%s')" % (opexpr, pagina), expr=True)
    setp(pc, ['builtin'], False)
    setp(pc, ['custom'], True)
    setp(pc, ['header'], False)
    if tag:
        tagear(tag, [o for o in ui.children if o not in antes and o.isCOMP])


def pestanas(ui, grupo, x, y, cw, tabs, rgb):
    w = cw // len(tabs)
    for i, (k, label) in enumerate(tabs):
        b = texto(ui, 'btn_tab_%s_%s' % (grupo, k), x + i * w, y, w - 2, TAB_H, label, CTRL, 13, tinta=TXT2, negrita=True)
        b.store('tipo', 'TAB')
        b.store('rgb', tuple(rgb))
        b.store('dato', '%s:%s' % (grupo, k))


def camaras(ui, x, ytop, cw, tag):
    """Monitores: click = pone esa camara en Camara Unica. Debajo, su fuente a la mano. Nombres editables abajo."""
    E = op(ESC)
    pg = next(p for p in E.customPages if p.name == 'Camaras')
    for i in range(1, 7):
        if not hasattr(E.par, 'Nombre%d' % i):
            pg.appendStr('Nombre%d' % i, label='Nombre Cam %d' % i)[0].val = 'Cam %d' % i
    lista = []
    v = COL['CAMARAS']
    # lo que sale al aire, siempre a la vista
    ph = 170
    pw = ph * 16 // 9
    pv = imagen(ui, 'prev_cams', x + (cw - pw) // 2, ytop - ph, pw, ph, "op('%s/master_video')" % ESC)
    asp = "(op('/project2/show').par.W / max(op('/project2/show').par.H, 1))"      # mismo aspecto que la salida
    _bind_preview_dims(pv, x, ytop, cw, "int(min(%d, %d * %s))" % (cw - 16, ph, asp),
                       "int(min(%d, %d / max(%s, 0.1)))" % (ph, cw - 16, asp))
    lista.append(pv)
    ytop -= ph + 6
    # toda la fuente a la vez
    w = cw // 4
    for k, (m, l) in enumerate((('solido', 'Todas sólido'), ('stock', 'Todas video'), ('vivo', 'Todas en vivo'),
                                ('visual', 'Todas visual'))):
        b = texto(ui, 'btn_fuente_%s' % m, x + k * w, ytop - 28, w - 2, 28, l, CTRL, 12)
        pintar(b, "op('%s').par.Fuente == '%s'" % (ESC, m), v, tinta_on=BG)
        b.store('tipo', 'FUENTE'); b.store('dato', m)
        lista.append(b)
    tw = (cw - 8) // 3
    th = tw * 9 // 16
    alto = th + 20 + 24 + 8
    y0 = ytop - 34
    # solo las camaras que existen en este show (show.Hay{N}, pestana Dispositivos; sin ella, las 6)
    SH = op('/project2/show')
    def _hay(i):
        p = getattr(SH.par, 'Hay%d' % i, None) if SH is not None else None
        return True if p is None else bool(p.eval())
    activas = [i for i in range(1, 7) if _hay(i)]
    filas = max(1, (len(activas) + 2) // 3)
    for n, i in enumerate(activas):
        px, py = x + (n % 3) * (tw + 4), y0 - (n // 3 + 1) * alto
        # borde encendido = la Camara unica elegida (la que ven las escenas de una camara), este la escena que este
        act = "(op('%s').par.Menu2 == 'CAM_%d')" % (ESC, i)
        c, d = marco(ui, 'th_cam_%d' % i, px, py + 44, tw, th, None, act, v)
        d.par.top.expr = "op('%s/CAM_%d')" % (ESC, i)
        c.store('tipo', 'CAM'); c.store('dato', 'CAM_%d' % i)
        lista.append(c)
        av = texto(ui, 'aviso_cam%d' % i, px + 8, py + 44 + th - 30, 110, 22, '●  Sin señal', BG, 11, tinta=ROJO)
        setp(av, ['bgalpha'], 0.85)
        # sin tag de pestana: tab() le pondria display = True a mano y taparia esta expresion.
        # Se ve solo si su camara esta a la vista (pestana CAMARAS abierta) y de verdad no entra senal.
        av.par.display.expr = "op('ui_lib').module.sin_senal(%d) and bool(me.parent().op('th_cam_%d').par.display)" % (i, i)
        setp(av, ['layer'], 5)
        mt = texto(ui, 'mon_txt%d' % i, px, py + 24, tw, 20, "op('%s').par.Nombre%d.eval().upper()" % (ESC, i), BG, 12, expr=True)
        for k, ch in enumerate('rgb'):
            getattr(mt.par, 'fontcolor' + ch).expr = '%g if %s else %g' % (TXT[k], act, TXT2[k])
        lista.append(mt)
        fw = tw // 4
        sw = "op('%s/cam%d_fuente')" % (ESC, i)
        # VIS = lo que esta al aire en VISUAL (master_visuales) como entrada de esta camara
        for k, (m, l) in enumerate((('solido', 'SOL'), ('stock', 'VID'), ('vivo', 'VIVO'), ('visual', 'VIS'))):
            b = texto(ui, 'btn_cam%d_%s' % (i, m), px + k * fw, py, fw - 1, 22, l, CTRL, 10)
            pintar(b, '%s.par.index == %d' % (sw, k), v, tinta_on=BG)
            b.store('tipo', 'CAMFUENTE'); b.store('dato', '%d:%s' % (i, m))
            lista.append(b)
    ybajo = y0 - filas * alto - 6
    pc = panel(ui, parameterCOMP, 'par_cams', x, GAP, cw, ybajo - GAP)      # un panel, pestanas nativas arriba
    setp(pc, ['op'], "op('%s')" % ESC, expr=True)
    setp(pc, ['pagescope'], 'Camaras Slots')
    setp(pc, ['pagenames'], True)
    # Nombre / Lugares solo de las camaras que existen (el MULTIVIEW lee SLOT_1..Int)
    _noms = ' '.join('Nombre%d' % i for i in activas) or 'Nombre1'
    _slots = ' '.join('Slot%d' % i for i in range(1, len(activas) + 1)) or 'Slot1'
    setp(pc, ['parscope'], _noms + ' Int Menu2 Camfit Vivoprendido ' + _slots + ' Rotar*')
    setp(pc, ['builtin'], False)
    setp(pc, ['custom'], True)
    setp(pc, ['header'], False)
    lista.append(pc)
    tagear(tag, lista)


def solo_sintes():
    """proyecto.json -> "ui_solo_sintes": true = la columna VISUAL solo ensena los sintes (labs de sintes)."""
    p = project.folder + '/proyecto.json'
    try:
        return bool(json.load(open(p, encoding='utf-8')).get('ui_solo_sintes', False))
    except Exception:
        return False


def solo_visuales():
    p = project.folder + '/proyecto.json'
    return os.path.exists(p) and not json.load(open(p, encoding='utf-8')).get('modulos', {}).get('escena_modular', True)


def build():
    global TH_COLS
    solo = solo_visuales()
    if solo:
        TH_COLS = 8      # VISUAL ocupa dos columnas: 2 filas de 8, como los pads
    ui = R.op('ui_perform') or R.create(containerCOMP, 'ui_perform')
    ui.par.w, ui.par.h = W, H
    ui.comment = 'UI de perform · builders/herramientas/setup_ui.py'
    color(ui, BG)
    # BLINDAJE AL REHACER (2026-12-11). TD se colgaba aqui de vez en cuando (BIBLIOTECA_LAB, PRUEBA_HUMO_FULL_LAB:
    # la ultima linea de armar_log.txt era "ui: build" y quedaba un CrashAutoSave vacio). Al destruir los paneles
    # TD seguia mandando eventos de paneles YA borrados (los "Invalid PanelValue object" del textport) y habia
    # scripts con retraso (thumbs, fundidos) apuntando a nodos que se iban. Ahora, en orden: 1) se cancelan los
    # run() pendientes que tocan la UI, 2) se apagan y se borran PRIMERO todos los Execute DAT, 3) se borran los
    # paneles. Y queda rastro en control/ui_log.txt (el ultimo renglon = el nodo en el que iba si TD se cuelga).
    import os as _os
    try:
        _tz = open(project.folder + '/control/ui_log.txt', 'w', encoding='utf-8')
    except Exception:
        _tz = None

    _TZ[0] = _tz
    _t = traza
    _t('== %s · rehacer la UI: %d nodos' % (project.name, len(ui.children)))
    # los nombres de las bases se guardan AQUI, con la UI vieja todavia viva (si un nombre cambio, el aviso de
    # store() llega a paneles que existen); mas abajo, ya destruidos, guarda() no vuelve a escribir nada
    for _b in R.findChildren(name='base*', depth=1):
        if _b.customPages:
            try:
                nombre_de_base(_b)
                es_sinte(_b)
            except Exception:
                pass
    _t('== nombres al dia')
    try:
        for r in list(runs):
            if r.active and 'ui_perform' in str(r.source) and 'setup_ui' not in str(r.source):
                r.kill()
    except Exception:
        pass
    _EXEC = ('panelexecuteDAT', 'parameterexecuteDAT', 'chopexecuteDAT', 'datexecuteDAT', 'executeDAT', 'opexecuteDAT')
    ejec = [c for c in ui.findChildren(maxDepth=4) if c.OPType in _EXEC]
    for c in ejec:
        if c.valid and hasattr(c.par, 'active'):
            c.par.active = False
    _t('== %d execute apagados' % len(ejec))
    for c in ejec:
        if c.valid:
            _t(c.path)
            c.destroy()
    _t('== paneles')
    for c in list(ui.children):
        if c.valid:
            _t(c.name)
            c.destroy()
    _t('== destruidos')
    lib = ui.create(textDAT, 'ui_lib')
    lib.text = UI_LIB
    lib.nodeX, lib.nodeY = -400, 0
    # estado de las camaras en vivo y de la salida NDI (los leen sin_senal / ndi_estado de ui_lib)
    if op(ESC) is not None:
        for i in range(1, 7):
            ic = ui.create(infoCHOP, 'info_cam%d' % i)
            ic.par.op = '%s/cam%d_vivo' % (ESC, i)
            ic.nodeX, ic.nodeY = -400, -150 * i
    ic = ui.create(infoCHOP, 'info_ndi')      # receptores de NDI: lo lee salida_estado() (chip de la barra)
    ic.par.op = '/project1/ndiout1'
    ic.nodeX, ic.nodeY = -400, -150 * 7
    # orden preferido al principio; lo que no esta en la lista (MIDI, Ensayo, futuras) queda al final en su orden
    # el mismo orden que setup_orden_pestanas.py (si no, cada vez que se rehace la UI se desordena el hub)
    _order_pref = ('Dispositivos', 'Resolucion', 'Salida', 'Audio', 'LUT', 'MIDI', 'Ensayo', 'Pantallas',
                   'Correccion de color', 'Paleta de color', 'Paleta')
    _show = R.op('show')
    _first = [n for n in _order_pref if any(g.name == n for g in _show.customPages)]
    _rest = [g.name for g in _show.customPages if g.name not in _first]
    _show.sortCustomPages(*(_first + _rest))
    # Correccion de color: Brillo / Contraste / Negros / Saturacion van SOLO a las camaras (CAM_N, _lib/entradas.py).
    # Master (a negro, TODO el show) se maneja con la barra MASTER junto a BLACKOUT (2026-11-30).
    _pg = next((g for g in _show.customPages if g.name == 'Correccion de color'), None)
    if _pg is not None:
        for _n, _t in (('Sepcorreccion', 'CORRECCION · SOLO CAMARAS'), ('Sepmidi', 'MONITOR MIDI')):
            if hasattr(_show.par, _n):
                getattr(_show.par, _n).label = _t
        if hasattr(_show.par, 'Sepmaster'):        # Master ya no se ensena aqui (barra MASTER junto a BLACKOUT)
            _show.par.Sepmaster.destroy()
    hay_fx = tiene_pagina(list(range(18, 33)), 'Filter')
    cw = (W - GAP * 4) // 3
    # sin el canal del Beatstep (2026-11-30): las pestanas de canal de cada columna ya dicen que esta al aire.
    # Aqui solo lo que es aviso: master abajo / en negro y grabando.
    estado = ("'%s'"
              " + (('   ·   EN NEGRO' if op('/project2/show').par.Master < 0.02 else '   ·   MASTER ' + str(int(round(op('/project2/show').par.Master * 100))) + ' %%') if op('/project2/show').par.Master < 0.98 else '')"
              " + ('   ·   GRABANDO' if ((op('%s') is not None and op('%s').par.Rec) or getattr(op('/project2/show').par, 'Rec', 0)) else '')"
              % (project.name.replace('.toe', ''), ESC, ESC))
    BW = 160      # botones de la barra: EXTRAS · MODO SHOW · ACTUALIZAR THUMBS · RESET FEEDBACK (angostos: los modulos ponen mas)
    hay_piloto = getattr(R.op('show').par, 'Pilotoauto', None) is not None
    yb, hb = H - TOP_H + 8, TOP_H - 16          # botones de la barra: un poco mas chicos que la barra (aire)
    xr = W - 4 * (BW + 8) - 4                   # borde izquierdo del grupo de botones
    x_fps = xr - 92
    x_sal = x_fps - 238
    x_pil = x_sal - 148
    tit = texto(ui, 'titulo', 16, H - TOP_H, (x_pil if hay_piloto else x_sal) - 28, TOP_H, estado, BG, 18, expr=True, negrita=True)
    setp(tit, ['alignx'], 'left')
    if hay_piloto:
        # AUTO: gris apagado · verde corriendo (cuenta regresiva) · ambar en pausa · rojo si el vigia esta actuando
        pl = "op('/project2/show/piloto/piloto_lib').module"
        # pastilla como la de la salida: fondo neutro, punto y texto del color del estado
        b = texto(ui, 'btn_piloto', x_pil, yb, 140, hb, "'●  ' + " + pl + '.estado_txt()', CTRL, 13, expr=True)
        _tinta = 'chip_tinta' if 'def chip_tinta' in op('/project2/show/piloto/piloto_lib').text else None
        for k, ch in enumerate('rgb'):
            if _tinta:
                getattr(b.par, 'fontcolor' + ch).expr = pl + '.chip_tinta(%d)' % k
            else:       # piloto_lib viejo: chip de fondo lleno como antes
                getattr(b.par, 'bgcolor' + ch).expr = pl + '.chip_rgb(%d)' % k
        # toca = abre la pestana PILOTO (ahi se prende / apaga). Antes lo prendia / apagaba de un toque: un dedazo
        # en show arrancaba o paraba el piloto (2026-11-30). El tipo 'PILOTO' sigue existiendo para otros botones.
        b.store('tipo', 'TAB')
        b.store('dato', 'show:piloto')
    # SALIDA: pastilla discreta (punto + texto). Gris = bien · ambar = sale pero nadie recibe · rojo = apagada.
    sal = texto(ui, 'btn_salida', x_sal, yb, 230, hb, "'●  ' + op('ui_lib').module.salida_estado()[0]", CTRL, 13, expr=True)
    for k, ch in enumerate('rgb'):
        getattr(sal.par, 'fontcolor' + ch).expr = "op('ui_lib').module.chip_tinta(%d)" % k
    sal.store('tipo', 'TAB')
    sal.store('dato', 'show:hub:Salida')   # toca = abre AJUSTES > CONTROLES > NDI / Spout (pagina Salida del hub)
    # FX CAMARA (2026-12-01): que FX de camara esta al aire (gris = ninguno · azul de ESCENA = hay uno). Antes un FX
    # podia quedarse al aire sin que se notara (la escena salia con estelas y no se sabia de donde). Toca = pestana FX.
    if hay_fx:
        fc = texto(ui, 'btn_fxcam', x_sal - 200, yb, 190, hb, "'●  ' + op('ui_lib').module.fxcam_txt()", CTRL, 13, expr=True)
        for k, ch in enumerate('rgb'):
            getattr(fc.par, 'fontcolor' + ch).expr = "%g if op('ui_lib').module.fxcam() is not None else %g" % (
                COL['ESCENA'][k], TXT2[k])
        fc.store('tipo', 'TAB')
        fc.store('dato', 'media:fx')
    elif ui.op('btn_fxcam') is not None:
        ui.op('btn_fxcam').destroy()
    # FPS: texto verde a la velocidad del proyecto, ambar y rojo conforme baja (60 % o menos = rojo)
    fps = "(1.0 / max(absTime.stepSeconds, 0.001))"
    # CARGA (2026-12-01): ms de trabajo por cuadro (Perform CHOP 'msec') junto a los FPS. El color se pone ambar
    # cuando el trabajo se acerca al presupuesto (1000 / cookRate) ANTES de que bajen los FPS.
    pf = ui.op('perf_carga') or ui.create(performCHOP, 'perf_carga')
    for n in ('fps', 'msec'):
        setp(pf, [n], True)
    pf.nodeX, pf.nodeY = -600, -900
    if ui.op('_perf_prueba') is not None:
        ui.op('_perf_prueba').destroy()
    ms = "(op('perf_carga')['msec'].eval() if op('perf_carga') is not None and op('perf_carga')['msec'] is not None else 0.0)"
    t3 = texto(ui, 'bar_fps', x_fps, yb, 136, hb, "str(int(round(%s))) + ' FPS  ·  ' + str(int(round(%s))) + ' ms'" % (fps, ms),
               CTRL, 13, expr=True)
    salud = ("min(max(0.0, min(1.0, (%s / project.cookRate - 0.6) / 0.35)), "
             "max(0.0, min(1.0, (1.0 - %s * project.cookRate / 1000.0) / 0.3)))") % (fps, ms)
    for k, ch in enumerate('rgb'):
        getattr(t3.par, 'fontcolor' + ch).expr = '%g + (%g - %g) * %s' % (ROJO[k], COL['CAMARAS'][k], ROJO[k], salud)
    # (antes aqui iba "Extras · libres": si el candado tambien bloquea los extras de las escenas. Es algo que se
    #  elige una vez, no en show: quedo como opcion en AJUSTES > CONTROLES > Candado. 2026-11-30)
    cand = "bool(getattr(op('/project2/show').par, 'Modoshow', 0))"
    if ui.op('btn_candadoaj') is not None:
        ui.op('btn_candadoaj').destroy()
    # MODO SHOW (candado, setup_modo_show.py): naranja = puesto
    b = texto(ui, 'btn_modoshow', xr + (BW + 8), yb, BW, hb,
              "'MODO SHOW  ·  ACTIVO' if %s else 'MODO SHOW'" % cand, CTRL, 13, expr=True, negrita=True)
    pintar(b, cand, AMBAR, tinta_on=BG, tinta_off=TXT)
    b.store('tipo', 'MODOSHOW')
    b.store('dato', '')
    b = texto(ui, 'btn_thumbs', xr + 2 * (BW + 8), yb, BW, hb, 'Actualizar thumbs', CTRL, 13)
    for k, ch in enumerate('rgb'):          # apagado con candado: no hace nada
        getattr(b.par, 'fontcolor' + ch).expr = '%g if %s else %g' % (TXT2[k] * 0.5, cand, TXT[k])
    b.store('tipo', 'THUMBS')
    b.store('dato', '')
    b = texto(ui, 'btn_resetfb', xr + 3 * (BW + 8), yb, BW, hb, 'Reset feedback', CTRL, 13, tinta=ROJO)
    b.store('tipo', 'RESETFB')
    b.store('dato', '')
    top = H - TOP_H - GAP
    x1, x2, x3 = GAP, GAP * 2 + cw, GAP * 3 + 2 * cw
    y0 = top - TITLE_H - TAB_H - 8
    # VISUAL
    vis = "op('ui_lib').module.activo('VISUAL')"
    cv = cw * 2 + GAP if solo else cw
    titulo_col(ui, 'tit_visual', x1, top - TITLE_H, cv, TITLE_H, 'VISUAL', COL['VISUAL'])
    contenido(ui, 'VISUAL', x1, y0, cv, vis, 'Visual', "op('/project2/master_visuales')", None,
              "'VISUAL  ·  ' + op('ui_lib').module.nombre(%s)" % vis)
    tabs = []
    if not solo:
        # ESCENA / FX / CAMARAS
        esc = "op('ui_lib').module.activo('ESCENA')"
        fx = "op('ui_lib').module.activo('FX')"
        titulo_col(ui, 'tit_escena', x2, top - TITLE_H, cw, TITLE_H, 'ESCENA', COL['ESCENA'])
        tabs = [('escena', 'ESCENA')] + ([('fx', 'FX')] if hay_fx else []) + [('cams', 'CAMARAS')]     # CH9 escenas, luego CH10 FX
        pestanas(ui, 'media', x2, top - TITLE_H - TAB_H - 4, cw, tabs, COL['ESCENA'])
        contenido(ui, 'ESCENA', x2, y0, cw, esc, 'Layout', "op('%s/master_video')" % ESC, 'tab_media_escena',
                  "op('ui_lib').module.tipo_escena(%s) + '  ·  ' + op('ui_lib').module.nombre(%s)" % (esc, esc))
        if hay_fx:
            contenido(ui, 'FX', x2, y0, cw, fx, 'Filter', "op('/project2/master_fx')", 'tab_media_fx',
                      "'FX  ·  ' + op('ui_lib').module.nombre(%s)" % fx)
        camaras(ui, x2, y0, cw, 'tab_media_cams')
    # SHOW
    hay_audio_vivo = getattr(R.op('show').par, 'Autonivel', None) is not None      # setup_audio_global.py
    # el estado de la salida vive en la pastilla de la barra (btn_salida), no en el titulo
    titulo_col(ui, 'tit_show', x3, top - TITLE_H, cw, TITLE_H, 'SHOW', COL['SHOW'])
    pestanas(ui, 'show', x3, top - TITLE_H - TAB_H - 4, cw,
             [('hub', 'CONTROLES')] + ([('audio', 'AUDIO EN VIVO')] if hay_audio_vivo else [])
             + ([('piloto', 'PILOTO')] if hay_piloto else [])
             + ([('fxg', 'FX GLOBALES')] if FX_GLOBALES else []), COL['SHOW'])
    w_expr, h_expr = _preview_expr(cw)
    cont_show = imagen(ui, 'prev_show', x3, y0 - (PREV_H - 8), cw, PREV_H - 8, "op('/project1/ndiout1')")
    _bind_preview_dims(cont_show, x3, y0, cw, w_expr, h_expr)
    ys = y0 - PREV_H - 6
    # emergencia, siempre a la vista: BLACKOUT (fundido de 0.8 s a negro; otro toque regresa)
    negro = "(op('/project2/show').par.Master < 0.5)"
    # boton destructivo: en reposo rojo apagado con letra roja; en negro, rojo lleno (imposible no verlo)
    wbo = int(cw * 0.6)                 # BLACKOUT 60 % · MASTER 40 % en la misma fila (2026-11-30)
    b = texto(ui, 'btn_blackout', x3, ys - 46, wbo - 4, 46, "'En negro  ·  toca para volver' if %s else 'BLACKOUT'" % negro,
              CTRL, 16, expr=True, negrita=True)
    pintar(b, negro, ROJO, off=(0.26, 0.09, 0.08), tinta_on=(1.0, 1.0, 1.0), tinta_off=ROJO)
    b.store('tipo', 'BLACKOUT')
    b.store('dato', '')
    barra_master(ui, x3 + wbo, ys - 46, cw - wbo, 46)
    ys -= 52
    # lugares libres para los ui.py de modulos: la columna SHOW debajo de BLACKOUT y la barra a la izquierda
    # de los chips (un modulo que pone algo en la barra lo pone ahi y mueve barra_x a su izquierda)
    guarda(ui, 'show_area', [x3, GAP, cw, ys - GAP])
    guarda(ui, 'barra_x', x_pil if hay_piloto else x_sal)
    # AUDIO EN VIVO: onda y bandas + lo que se toca por track (Autonivel · Reaccion · Suavizado · Gain)
    if hay_audio_vivo:
        a1 = panel(ui, opviewerCOMP, 'onda_vivo', x3, ys - 120, cw, 116)
        setp(a1, ['opviewer'], "op('/project2/audio/audio_gain')", expr=True)
        a2 = panel(ui, opviewerCOMP, 'bandas_vivo', x3, ys - 196, cw, 72)
        setp(a2, ['opviewer'], "op('/project2/audio/master_audio')", expr=True)
        ya = ys - 200 - 14
        bloques = []
        # menos es mas (2026-11-30): en EN VIVO solo lo que se toca en show (Gain + golpes / tempo de ui_envivo_bpm).
        # Autonivel · Reaccion · Suavizado se dejan en el soundcheck: AJUSTES > CONTROLES > Audio.
        grupos = [('nivel', 'Sepnivel Audiogain*', 2)]
        if getattr(R.op('show').par, 'Golpesens', None) is not None:       # Paleta Audio (si el show la tiene)
            grupos.append(('golpes', 'Sepgolpes Golpesens', 2))
        for clave, scope, filas in grupos:
            hb = filas * 23 + 8
            pa = panel(ui, parameterCOMP, 'par_show_audio_' + clave, x3, ya - hb, cw, hb)
            setp(pa, ['op'], "op('/project2/show')", expr=True)
            setp(pa, ['pagescope'], 'Audio')
            setp(pa, ['parscope'], scope)
            setp(pa, ['pagenames'], False)
            setp(pa, ['builtin'], False)
            setp(pa, ['custom'], True)
            setp(pa, ['header'], False)
            bloques.append(pa)
            ya -= hb + 30
        tagear('tab_show_audio', [a1, a2] + bloques)
    # PILOTO: estado (ahora / cuenta / vigia) + SIGUIENTE + ajustes (paginas Piloto y Vigia del hub)
    if hay_piloto:
        pl = "op('/project2/show/piloto')"
        e1 = texto(ui, 'piloto_estado', x3, ys - 40, cw - 150, 40,
                   "'AL AIRE: ' + str(%s.fetch('ahora_txt', '-', search=False)) + '   ·   ' + op('/project2/show/piloto/piloto_lib').module.estado_txt()" % pl,
                   SUP, 14, expr=True, negrita=True)
        e2 = texto(ui, 'piloto_vigia', x3, ys - 74, cw - 150, 30,
                   "'VIGIA: ' + str(%s.fetch('vigia_txt', '-', search=False))" % pl, SUP, 12, expr=True, tinta=TXT2)
        b = texto(ui, 'btn_piloto_sig', x3 + cw - 144, ys - 74, 144, 74, 'Siguiente', CTRL, 15, tinta=COL['CAMARAS'], negrita=True)
        b.store('tipo', 'PILOTOSIG')
        b.store('dato', '')
        pp = panel(ui, parameterCOMP, 'par_show_piloto', x3, GAP, cw, ys - 84 - GAP)
        setp(pp, ['op'], "op('/project2/show')", expr=True)
        setp(pp, ['pagescope'], 'Piloto Repertorio Vigia')
        setp(pp, ['pagenames'], True)
        setp(pp, ['builtin'], False)
        setp(pp, ['custom'], True)
        setp(pp, ['header'], False)
        tagear('tab_show_piloto', [e1, e2, b, pp])
    for k, opx, pag, alto in (('hub', "op('/project2/show')", '*', ys - 200),):
        pc = panel(ui, parameterCOMP, 'par_show_' + k, x3, GAP, cw, alto - GAP)
        setp(pc, ['op'], opx, expr=True)
        setp(pc, ['pagescope'], pag)
        setp(pc, ['pagenames'], k == 'hub')      # pestanas nativas dentro del panel
        setp(pc, ['builtin'], False)
        setp(pc, ['custom'], True)
        setp(pc, ['header'], False)
        pc.tags.add('tab_show_' + k)
        pc.store('h_con', alto - GAP)
        pc.store('h_sin', ys - GAP)
    # CONTROLES: el hub tiene muchas paginas y las pestanas nativas de TD no parten renglon (se salen por la
    # derecha y no se llega a las ultimas). Selector propio en filas de 5 encima del panel; el panel ensena una.
    hubp = ui.op('par_show_hub')
    try:
        _cfg = json.load(open(project.folder + '/proyecto.json', encoding='utf-8'))
    except Exception:
        _cfg = {}
    _logo = bool(_cfg.get('logo', False) or _cfg.get('modulos', {}).get('logo', False))
    pags = [g.name for g in R.op('show').customPages if not g.name.startswith(HUB_FUERA)
            and (not HUB_SOLO or g.name.startswith(HUB_SOLO)) and (g.name != 'Logo' or _logo)]
    alcance = lambda n: "'%s'" % n if ' ' in n else n
    if pags:
        # filas: titulo de grupo (18 px) + sus botones de 5 en 5 (28 px)
        grupos = []
        usados = []
        for tit, nombres in HUB_GRUPOS:
            g = [n for n in nombres if n in pags]
            usados += g
            grupos.append([tit, g])
        grupos[-1][1] += [n for n in pags if n not in usados]
        grupos = [g for g in grupos if g[1]]
        filas = []                                  # (tipo, contenido) de arriba a abajo
        for tit, g in grupos:
            filas.append(('t', tit))
            for k in range(0, len(g), 5):
                filas.append(('b', g[k:k + 5]))
        alto_f = {'t': 18, 'b': 28}
        alto_sel = sum(alto_f[t] for t, _ in filas) + 4
        for clave in ('h_con', 'h_sin'):
            hubp.store(clave, hubp.fetch(clave) - alto_sel)
        hubp.par.h = hubp.fetch('h_con')
        setp(hubp, ['pagenames'], False)
        setp(hubp, ['parscope'], '* ^Master ^Sepmaster')    # Master vive junto a BLACKOUT (barra MASTER), no en Correccion
        elegida = ui.fetch('hub_pag', None, search=False)
        setp(hubp, ['pagescope'], elegida if elegida in [alcance(n) for n in pags] else alcance(pags[0]))
        bw = cw // 5
        off = alto_sel                              # distancia desde el borde de arriba del panel hacia arriba
        i = 0
        for tipo, cont in filas:
            off -= alto_f[tipo]
            if tipo == 't':
                t = texto(ui, 'lab_hubgrupo_%d' % i, x3, 0, cw, 18, cont, BG, 10, tinta=TXT2)
                t.par.y.expr = "op('par_show_hub').par.y + op('par_show_hub').par.h + %d" % off
                setp(t, ['alignx'], 'left')
                t.tags.add('tab_show_hub')
                i += 1
                continue
            for c, n in enumerate(cont):
                b = texto(ui, 'btn_hubpag_%d' % i, x3 + c * bw, 0, bw - 2, 26, HUB_ETIQUETA.get(n, n), CTRL, 12, tinta=TXT2)
                b.par.y.expr = "op('par_show_hub').par.y + op('par_show_hub').par.h + %d" % off
                pintar(b, "op('par_show_hub').par.pagescope.eval() == %r" % alcance(n), SEL, tinta_on=(1.0, 1.0, 1.0))
                b.store('tipo', 'HUBPAG')
                b.store('dato', alcance(n))
                b.tags.add('tab_show_hub')
                i += 1
    w1 = panel(ui, opviewerCOMP, 'onda', x3, ys - 120, cw, 116)
    setp(w1, ['opviewer'], "op('/project2/audio/audio_gain')", expr=True)
    w2 = panel(ui, opviewerCOMP, 'bandas', x3, ys - 196, cw, 72)
    setp(w2, ['opviewer'], "op('/project2/audio/master_audio')", expr=True)
    tagear('tab_show_hub', [w1, w2])
    vx = ui.create(parameterexecuteDAT, 'onda_toggle')
    vx.par.op = '/project2/show'
    vx.par.pars = 'Vermonitor'
    vx.par.valuechange = True
    vx.text = chr(10).join(['def onValueChange(par, prev):', "    op('ui_lib').module.ondas()", '    return', ''])
    sc = ui.create(parameterexecuteDAT, 'seguir_canal')
    sc.par.op = '/project2/switch2'
    sc.par.pars = 'index'
    sc.par.valuechange = True
    sc.text = chr(10).join(['def onValueChange(par, prev):', "    op('ui_lib').module.seguir_canal('visual')", '    return', ''])
    for nom, o, p, g in (('seguir_canal_fx', '/project2/switch23', 'index', 'fx'), ('seguir_canal_escena', ESC, 'Modoescena', 'escena')):
        x = ui.create(parameterexecuteDAT, nom)
        x.par.op = o
        x.par.pars = p
        x.par.valuechange = True
        x.text = chr(10).join(['def onValueChange(par, prev):', "    op('ui_lib').module.seguir_canal(%r)" % g, '    return', ''])
    px = ui.create(panelexecuteDAT, 'th_click')
    px.par.panels = 'th_*/img_p btn_* bar_cancion bar_sigue *_panel/btn_*'     # el click lo recibe la imagen, no el marco; *_panel = modulos; la cancion abre el Setlist
    px.par.panelvalue = 'lselect'
    px.par.offtoon = True
    px.par.ontooff = False
    px.par.valuechange = False
    px.text = chr(10).join(['def onOffToOn(panelValue):', '    c = panelValue.owner',
                            "    c = c.parent() if c.name == 'img_p' else c",
                            # defensivo (1): si el panel no tiene 'tipo' almacenado, lo ignoramos.
                            # Esto protege de btn_* externos (p. ej. selector de camara) que no tienen contrato.
                            "    tipo = c.fetch('tipo', '', search=False)",
                            "    if not tipo:", "        return",
                            # defensivo (2): si el panel está en una pestaña inactiva (enable=False /
                            # display=False), ignoramos. Esto evita que un thumb de FX dispare acciones
                            # sobre thumbs de MULTIVIEW subyacentes y viceversa.
                            "    try:",
                            "        if not bool(c.par.enable.eval()): return",
                            "        if not bool(c.par.display.eval()): return",
                            "    except Exception:", "        pass",
                            "    op('ui_lib').module.elegir(tipo, c.fetch('dato', '', search=False))", '    return', ''])
    m = lib.module
    if not solo:
        m.tab('media', 'escena')
    m.tab('show', 'hub')
    return ui, tabs


def perform(ui):
    w = op('/perform') or op('/').create(windowCOMP, 'perform')
    w.par.winop = ui.path
    setp(w, ['winw'], W)
    setp(w, ['winh'], H)
    # La UI mide 1920x1080 en pixeles reales. Con la escala de Windows (125 %, 150 %) y 'usedpiscale'
    # se dibuja mas grande que el monitor y se corta arriba y a la derecha: se abre nativa y sin bordes.
    setp(w, ['dpiscaling'], 'native')
    setp(w, ['borders'], False)
    setp(w, ['justifyh'], 'left')
    setp(w, ['justifyv'], 'top')
    return w


def respaldo_ui_vieja():
    ops = [R.op(n) for n in UI_VIEJA if R.op(n) is not None]
    if not ops:
        return []
    r = R.op('_respaldo')
    d = r.op('ui_vieja') or r.create(baseCOMP, 'ui_vieja')
    d.copyOPs(ops)
    d.allowCooking = False
    out = [o.name for o in ops]
    for o in ops:
        o.destroy()
    return out


_L = globals().get('_log') or (lambda t: None)     # rastro en control/armar_log.txt (desde armar.py)
_L('     ui: build')
ui, secs = build()
try:
    open(project.folder + '/control/ui_log.txt', 'a', encoding='utf-8').write('== build ok' + chr(10))
except Exception:
    pass
_L('     ui: perform')
if R.fetch('tdvj_ui_pendiente', False, search=False):      # la UI ya esta al dia: cancela la recarga pendiente
    R.unstore('tdvj_ui_pendiente')
w = perform(ui)
print('[ok] %s · pestanas centro: %s' % (ui.path, [t[1] for t in secs]))
print('[ok] UI vieja al respaldo:', respaldo_ui_vieja())

# Pestanas de thumbs por canal del Beatstep (BANCOS de ui_bancos.py): van encima de lo construido arriba
_L('     ui: ui_bancos')
_p = project.folder + '/builders/herramientas/ui_bancos.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# etiquetas largas de las bases -> cortas (una larga deja sin slider a todo el panel de parametros)
_L('     ui: etiquetas_cortas')
_p = project.folder + '/builders/herramientas/etiquetas_cortas.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# UI de los modulos instalados (p.ej. led_salida: pestana SALIDA LED + chip). modulos/modulos.py
_L('     ui: modulos')
_p = project.folder + '/modulos/modulos.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p, ACCION='ui', TARDE=False))

# FX GLOBALES: cadena FEEDBACK -> CIRCUIT B. -> VVEB con ON y A/B (necesita setup_fx_globales.py)
_L('     ui: ui_fx_globales')
_p = project.folder + '/builders/herramientas/ui_fx_globales.py'
if FX_GLOBALES and os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# boton GUARDAR en la barra + Ctrl+S desde la UI (despues de los chips de los modulos)
_L('     ui: ui_guardar')
_p = project.folder + '/builders/herramientas/ui_guardar.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# AUDIO EN VIVO: barras verticales (boton BARRAS / ONDA)
_L('     ui: ui_barras_audio')
_p = project.folder + '/builders/herramientas/ui_barras_audio.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# pestana SALIDA (si esta el modulo led_salida): OUTPUT al otro monitor + PANTALLA / TEST PATTERN
_L('     ui: ui_salida')
_p = project.folder + '/builders/herramientas/ui_salida.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# EN VIVO: tempo y golpes · columna SHOW en pestanas (EN VIVO · [VIDEOS] · FX GLOBALES · AJUSTES): al ultimo, ya con todo armado
_L('     ui: ui_envivo_bpm')
_p = project.folder + '/builders/herramientas/ui_envivo_bpm.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# EN VIVO: LA PISTA (transporte + linea de tiempo con marcas por cancion; motor en setup_audio_pista.py)
_L('     ui: ui_pista')
_p = project.folder + '/builders/herramientas/ui_pista.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# pestana MEZCLA (visual de fondo + CCTV arriba, de un toque; de ACHAL). Antes de ui_orden_show: ahi sale su pestana
_L('     ui: ui_mezcla')
_p = project.folder + '/builders/herramientas/ui_mezcla.py'
if os.path.exists(_p) and op('/project1/blend_vis_esc/mezcla_lib') is not None:
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
_L('     ui: ui_orden_show')
_p = project.folder + '/builders/herramientas/ui_orden_show.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# paneles de parametros de VISUAL / ESCENA / FX dibujados por shader (tema Google, ui_panel_gl.py); el de TD queda escondido
_L('     ui: ui_panel_gl')
_p = project.folder + '/builders/herramientas/ui_panel_gl.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# LOS 5 SLIDERS EN VIVO: barritas al pie de cada preview (slider + lo que suma el audio)
_L('     ui: ui_sliders_vivo')
_p = project.folder + '/builders/herramientas/ui_sliders_vivo.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# modulos con "ui_tarde" (p.ej. lzx_sinte: su pestana SINTE va junto a PARAMETROS / EN VIVO, que el paso de arriba rehace)
_L('     ui: modulos (tarde)')
_p = project.folder + '/modulos/modulos.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p, ACCION='ui', TARDE=True))
# DESHACER: Ctrl+Z / Ctrl+Y + boton en la barra (historial propio de parametros)
_L('     ui: ui_deshacer')
_p = project.folder + '/builders/herramientas/ui_deshacer.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# CONTROLES EN VIVO: pastillas MIX / XL / BEATSTEP en la barra (llega senal o no esta conectado)
_L('     ui: ui_control_vivo')
_p = project.folder + '/builders/herramientas/ui_control_vivo.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
# CHECK PRE-SHOW: QUITADO de la UI (2026-12-01, pedido del usuario: la hoja se quedaba abierta encima de VISUAL y
# ESCENA y "estaba rara"). El check sigue por fuera: control/preshow_check.py. Aqui solo se borra lo que habia.
for _n in ('btn_preshow', 'btn_preshow_hoja', 'uimod_preshow'):
    _o = ui.op(_n)
    if _o is not None:
        for _d in list(_o.docked):
            _d.destroy()
        _o.destroy()
# barra de arriba: al ultimo, ya con los botones y pastillas de todos los modulos (nada encimado)
_L('     ui: ui_barra')
_p = project.folder + '/builders/herramientas/ui_barra.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))

# Stream Deck + XL: lo que ensena la UI -> control/xl_datos.json (control/gen_companion_xl.py arma el XL como su espejo)
_p = project.folder + '/control/xl_exportar.py'
if os.path.exists(_p):
    try:
        exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), dict(globals(), __file__=_p))
    except Exception as _e:
        print('[aviso] xl_exportar:', _e)
# al final, ya con los botones de los modulos: pestanas como al abrir (una sola encendida por grupo)
try:
    ui.op('ui_lib').module.tab('show', 'audio' if ui.op('btn_show4_audio') is not None else 'hub')
    if not solo_visuales():
        ui.op('ui_lib').module.tab('media', 'escena')
except Exception as e:
    print('[aviso] pestanas al abrir:', e)
