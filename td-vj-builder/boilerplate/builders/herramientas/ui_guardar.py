# ui_guardar.py — boton GUARDAR en la barra de la UI de perform + Ctrl+S desde la UI. Idempotente.
# De Casa Bacardi x Corona Capital (2026-11-20); a la plantilla el 2026-11-24. setup_ui.py lo corre despues de los modulos.
#   Boton: "GUARDAR · <nombre del archivo>"; "Guardado · <nombre>" en verde unos segundos; rojo si no se pudo.
#   Guarda igual que Ctrl+S de TD (si TD numera versiones, sigue la numeracion; si no, sobre el mismo archivo).
#   Se comprueba en disco y, 3 s despues, si el principal (X.toe) quedo CORTADO lo repara desde el numerado
#   (X.12.toe): solo si es exactamente su comienzo. Si trae otra cosa no lo toca: PRINCIPAL DISTINTO en rojo.
#   ARCHIVO CORTADO = el numerado salio mal: no cierres TD, guarda otra vez.
#   Ctrl+S: si ya lo guardo el editor de TD, no guarda dos veces.
#   Con setlist: el nombre del archivo ya no cabe en el titulo, por eso va en el boton.
try:
    ParMode
except NameError:          # al rehacer la UI desde tdvj_core no viene en el contexto
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
if U is None:
    raise SystemExit('[alto] falta /project2/ui_perform (correr setup_ui.py)')

LIB = r'''# uimod_guardar — boton GUARDAR y Ctrl+S (lo escribe builders/herramientas/ui_guardar.py; no editar aqui)
import os, re, time

MIN = 20000          # un .toe de verdad nunca pesa menos


def ruta(n):
    return project.folder + '/' + n


def principal():
    """X.12.toe -> X.toe (el que TD deja sin numero). Si el proyecto no trae numero, None."""
    b = re.sub(r'\.\d+(\.toe)$', r'\1', project.name, flags=re.I)
    return b if b != project.name else None


def fecha():
    try:
        return os.path.getmtime(ruta(project.name))
    except OSError:
        return 0.0


def nombre():
    n = project.name[:-4] if project.name.lower().endswith('.toe') else project.name
    return n if len(n) <= 20 else n[:11] + '...' + n[-6:]


def leer(n):
    with open(ruta(n), 'rb') as h:
        return h.read()


def marcar(ok, msg='NO SE GUARDO'):
    p = parent()
    p.store('guardado_t', time.time())
    p.store('guardado_ok', bool(ok))
    p.store('guardado_msg', msg)


def reparar(b, bueno):
    """Pone el numerado (ya leido) en el principal: archivo temporal, se comprueba y se cambia de un golpe."""
    tmp = ruta(b) + '.tmp'
    try:
        with open(tmp, 'wb') as h:
            h.write(bueno)
            h.flush()
            os.fsync(h.fileno())
        with open(tmp, 'rb') as h:
            if h.read() != bueno:
                return False
        os.replace(tmp, ruta(b))
        return leer(b) == bueno
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def revisar():
    """El guardado quedo completo? Si el principal esta CORTADO (es el comienzo del numerado), lo repara.
    Si trae otra cosa no lo toca: avisa. (En Google Drive TD lo deja cortado: 2026-11-24.)"""
    try:
        bueno = leer(project.name)
        ref = parent().fetch('guardado_ref', 0, search=False) or 0
        if len(bueno) < MIN or len(bueno) < 0.5 * ref:
            marcar(False, 'ARCHIVO CORTADO')
            debug('GUARDAR: ARCHIVO CORTADO', project.name, len(bueno), '- no cierres TD; guarda otra vez')
            return
        parent().store('guardado_ref', len(bueno))
        b = principal()
        if b is None or not os.path.exists(ruta(b)):
            return
        p = leer(b)
        if p == bueno:
            return
        if len(p) < len(bueno) and bueno[:len(p)] == p:
            if reparar(b, bueno):
                marcar(True)
                debug('GUARDAR: %s estaba cortado (%d de %d bytes): reparado' % (b, len(p), len(bueno)))
            else:
                marcar(False, 'PRINCIPAL CORTADO')
        else:
            marcar(False, 'PRINCIPAL DISTINTO')
            debug('GUARDAR: %s no es igual a %s y no esta cortado: no lo toque' % (b, project.name))
    except Exception as e:
        marcar(False, 'PRINCIPAL CORTADO')
        debug('GUARDAR: no pude revisar / reparar (%s bueno):' % project.name, e)


def revisar_despues():
    run('op(%r).module.revisar()' % me.path, delayFrames=int(3 * project.cookRate))


def guardar():
    t0 = time.time()
    try:
        project.save()
        ok = fecha() >= t0 - 3.0
    except Exception as e:
        ok = False
        debug('GUARDAR fallo:', e)
    marcar(ok)
    if ok:
        revisar_despues()
    debug(('GUARDADO ' if ok else 'NO SE GUARDO ') + project.name)


def reciente():
    bien = parent().fetch('guardado_ok', False, search=False)      # bien: 6 s · mal: 60 s en rojo
    return time.time() - parent().fetch('guardado_t', 0, search=False) < (6.0 if bien else 60.0)


def texto():
    if not reciente():
        return 'GUARDAR  ·  ' + nombre()
    if parent().fetch('guardado_ok', False, search=False):
        return 'Guardado  ·  ' + nombre()
    return parent().fetch('guardado_msg', 'NO SE GUARDO', search=False)


def tinta(k):
    if not reciente():
        return (0.93, 0.93, 0.95)[k]
    return ((0.30, 0.85, 0.45) if parent().fetch('guardado_ok', False, search=False) else (1.0, 0.27, 0.23))[k]


def ctrl_s():
    run("op(%r).module.ctrl_s_fin(%r, %r)" % (me.path, project.name, time.time()), delayFrames=10)


def ctrl_s_fin(antes, t0):
    if project.name != antes or fecha() >= t0 - 1.0:      # ya lo guardo el editor: solo se avisa en el boton
        marcar(True)
        revisar_despues()
    else:
        guardar()


def elegir(tipo, dato):
    if tipo == 'GUARDAR':
        guardar()
        return True
    return False
'''

KEY = '''# Ctrl+S en la UI de perform -> uimod_guardar (lo escribe ui_guardar.py)
def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time, cmd, lCmd, rCmd):
    if state and (ctrl or cmd) and str(key).lower() == 's':
        op('uimod_guardar').module.ctrl_s()
    return

def onShortcut(dat, shortcutName, time):
    return
'''

lib = U.op('uimod_guardar') or U.create(textDAT, 'uimod_guardar')
lib.text = LIB
lib.nodeX, lib.nodeY = -600, -1200
kb = U.op('guardar_teclas') or U.create(keyboardinDAT, 'guardar_teclas')
cb = U.op('guardar_teclas_cb') or U.create(textDAT, 'guardar_teclas_cb')
cb.text = KEY
kb.par.callbacks = cb
kb.nodeX, kb.nodeY = -600, -1350
cb.nodeX, cb.nodeY = -400, -1350

# boton en el lugar libre de la barra (barra_x), a la izquierda de las pastillas
plantilla = U.op('btn_thumbs') or U.op('btn_piloto')
chips = [U.op(n) for n in ('btn_led_estado', 'btn_slices_estado', 'btn_piloto', 'btn_salida') if U.op(n) is not None]
izq = min([c.par.x.eval() for c in chips] + ([U.fetch('barra_x')] if U.fetch('barra_x', None, search=False) else []))
b = U.op('btn_guardar')
if b is not None:
    b.destroy()
b = U.copy(plantilla, name='btn_guardar')
for t in list(b.tags):
    b.tags.remove(t)
ANCHO = 168
b.par.x, b.par.w = izq - ANCHO - 4, ANCHO
b.par.y, b.par.h = plantilla.par.y.eval(), plantilla.par.h.eval()
b.par.text.expr = "op('uimod_guardar').module.texto() if absTime.frame >= 0 else ''"
b.par.text.mode = ParMode.EXPRESSION
for k, c in enumerate('rgb'):
    for pre in ('bgcolor', 'fontcolor'):
        p = getattr(b.par, pre + c, None)
        if p is not None:
            p.expr = ''
            p.mode = ParMode.CONSTANT
    getattr(b.par, 'bgcolor' + c).val = (0.17, 0.17, 0.18)[k]
    getattr(b.par, 'fontcolor' + c).expr = "op('uimod_guardar').module.tinta(%d) if absTime.frame >= 0 else 0.9" % k
    getattr(b.par, 'fontcolor' + c).mode = ParMode.EXPRESSION
b.store('tipo', 'GUARDAR')
b.store('dato', '')

# el titulo le deja lugar; con setlist se recorre a la izquierda y "Sigue" queda mas angosto
tit, sig = U.op('titulo'), U.op('bar_sigue')
if tit is not None:
    if sig is not None:
        sig.par.w = 140
        tit.par.x = sig.par.x.eval() + 148
    tit.par.w = max(60, b.par.x.eval() - 10 - tit.par.x.eval())
    e = tit.par.text.expr
    if e.startswith("'") and sig is None:      # nombre del archivo en vivo (setup_ui.py lo escribe fijo)
        import re
        tit.par.text.expr = re.sub(r"^'[^']*'", "(project.name.replace('.toe', '') if absTime.frame >= 0 else '')", e, count=1)
print('[ok] GUARDAR en la barra (x %d) y Ctrl+S en la UI · %s' % (b.par.x.eval(), lib.module.nombre()))
