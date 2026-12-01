# ui_deshacer.py — DESHACER / REHACER de la UI de perform (2026-12-01, UI_LAB). TD no deshace lo que se mueve desde
# los paneles de perform, las barras tactiles ni el MIDI; esto lleva su propio historial:
#   - Parameter Execute 'deshacer_vigia' sobre bases, escenas, MEZCLA, FX globales y el hub (paginas de audio / color):
#     cada cambio de un parametro fijo se guarda con su valor anterior. Un arrastre seguido (menos de 1 s entre
#     cambios del mismo parametro) cuenta como UN paso.
#   - Ctrl+Z = deshacer · Ctrl+Y o Ctrl+Shift+Z = rehacer (Keyboard In 'deshacer_teclas', como el Ctrl+S de ui_guardar).
#   - Boton en la barra: "Deshacer · WARP" (lo que va a deshacer); para la pantalla tactil.
# setup_ui.py lo corre antes de ui_barra.py. Idempotente (rehacerlo borra el historial).
U = op('/project2/ui_perform')

VIGILAR = ('/project2/base* /project2/base17/escena_modular/layout_* /project2/show /project1/blend_vis_esc '
           '/project1/feedback_HSV1 /project1/curcuitBending1')

LIB = r'''# uimod_deshacer — historial propio de cambios de parametros (lo escribe builders/herramientas/ui_deshacer.py)
import time
MAX = 200
JUNTAR = 1.0                     # s: cambios seguidos del mismo parametro = un solo paso (un arrastre)
ESTILOS = ('Float', 'Int', 'Toggle', 'Menu', 'StrMenu', 'RGB', 'RGBA', 'XY', 'XYZ', 'UV', 'UVW', 'WH')
SHOW_PAGINAS = ('Audio', 'Correccion de color', 'VVeb', 'VVebmodos', 'Logo', 'Golpes')
SHOW_PARS = ('Master',)
IGNORAR = ('Energy', 'Tempobpm', 'Tempoconf', 'Audiotiempo', 'Audioir', 'Audioirtxt')
_hist, _rehacer = [], []
_aplicando = [False]


def _cuenta(p):
    if _aplicando[0] or p.mode not in (ParMode.CONSTANT, ParMode.BIND) or p.readOnly or p.isPulse:
        return False
    if p.style not in ESTILOS or p.name in IGNORAR:
        return False
    if p.owner.path == '/project2/show':
        return p.name in SHOW_PARS or (p.page is not None and p.page.name in SHOW_PAGINAS)
    return True


def registrar(p, prev):
    if not _cuenta(p):
        return
    ahora = time.time()
    if _hist and _hist[-1]['op'] == p.owner.path and _hist[-1]['par'] == p.name and ahora - _hist[-1]['t'] < JUNTAR:
        _hist[-1]['t'] = ahora              # sigue el mismo arrastre: se queda el valor de ANTES de empezar
        return
    _hist.append({'op': p.owner.path, 'par': p.name, 'prev': prev, 'nuevo': p.eval(), 't': ahora})
    del _hist[:-MAX]
    del _rehacer[:]


def _poner(e, cual):
    o = op(e['op'])
    p = getattr(o.par, e['par'], None) if o is not None else None
    if p is None:
        return False
    _aplicando[0] = True
    try:
        e['nuevo'] = p.eval() if cual == 'prev' else e['nuevo']
        p.val = e[cual]
    finally:
        run("op('/project2/ui_perform/uimod_deshacer').module._suelta()", delayFrames=2)
    return True


def _suelta():
    _aplicando[0] = False


def deshacer():
    while _hist:
        e = _hist.pop()
        if _poner(e, 'prev'):
            _rehacer.append(e)
            return True
    return False


def rehacer():
    while _rehacer:
        e = _rehacer.pop()
        if _poner(e, 'nuevo'):
            e['t'] = 0
            _hist.append(e)
            return True
    return False


def _nombre(e):
    o = op(e['op'])
    p = getattr(o.par, e['par'], None) if o is not None else None
    lab = p.label if p is not None else e['par']
    n = (lab.split(' ', 1)[-1] if lab[:1].isdigit() else lab).split('(')[0].strip().upper()
    return n if len(n) <= 14 else n[:13] + '…'      # cabe en el boton de la barra


def texto():
    return ('Deshacer  ·  ' + _nombre(_hist[-1])) if _hist else 'Deshacer'


def hay():
    return bool(_hist)


def elegir(tipo, dato):
    if tipo != 'DESHACER':
        return False
    deshacer()
    return True
'''

VIGIA = '''# deshacer_vigia — cada cambio de parametro va al historial (ui_deshacer.py)
def onValueChange(par, prev):
    op('uimod_deshacer').module.registrar(par, prev)
    return
'''

KEY = '''# Ctrl+Z = deshacer · Ctrl+Y / Ctrl+Shift+Z = rehacer (lo escribe ui_deshacer.py)
def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time, cmd, lCmd, rCmd):
    if not state or not (ctrl or cmd):
        return
    k = str(key).lower()
    m = op('uimod_deshacer').module
    if k == 'z' and not shift:
        m.deshacer()
    elif k == 'y' or (k == 'z' and shift):
        m.rehacer()
    return

def onShortcut(dat, shortcutName, time):
    return
'''

lib = U.op('uimod_deshacer') or U.create(textDAT, 'uimod_deshacer')
lib.text = LIB
lib.nodeX, lib.nodeY = -800, -1200
vg = U.op('deshacer_vigia') or U.create(parameterexecuteDAT, 'deshacer_vigia')
vg.text = VIGIA
vg.par.op = VIGILAR
vg.par.pars = '*'
vg.par.custom = True
vg.par.builtin = False
vg.par.valuechange = True
vg.par.onpulse = False
vg.nodeX, vg.nodeY = -800, -1350
kb = U.op('deshacer_teclas') or U.create(keyboardinDAT, 'deshacer_teclas')
cb = U.op('deshacer_teclas_cb') or U.create(textDAT, 'deshacer_teclas_cb')
cb.text = KEY
kb.par.callbacks = cb
kb.nodeX, kb.nodeY = -800, -1500
cb.nodeX, cb.nodeY = -600, -1500

# boton en la barra (ui_barra.py lo acomoda con las acciones)
if U.op('btn_deshacer') is not None:
    U.op('btn_deshacer').destroy()
b = texto(U, 'btn_deshacer', 0, U.height - 48, 160, 40, "op('uimod_deshacer').module.texto() if absTime.frame >= 0 else ''",
          CTRL, 13, expr=True)
for k, ch in enumerate('rgb'):
    getattr(b.par, 'fontcolor' + ch).expr = "%g if op('uimod_deshacer').module.hay() else %g" % (TXT[k], TXT2[k] * 0.6)
b.store('tipo', 'DESHACER')
b.store('dato', '')
print('[ok] DESHACER: Ctrl+Z / Ctrl+Y + boton en la barra · vigila %s' % VIGILAR)
