# setup_fx_globales.py — FX GLOBALES de /project1 en cadena: FEEDBACK -> CIRCUIT B. -> VVEB (si esta instalado).
# Idempotente. Cada FX lleva ON y A/B (pagina "En show" del propio FX; VVEB usa los suyos del hub):
#   FEEDBACK  feedback_HSV1.On (switch feedback_bypass: apagado = pasa select2 directo) · .Preview
#   CIRCUIT   curcuitBending1.On (se suma a Power, que tambien prende el MIDI) · .Preview
#   VVEB      show.Vvebon · show.Vvebpreview
# Ademas: ruta OSC /td/fxg/<fb|cb>/<Par> del Stream Deck (oscin1_callbacks), variables fxg_* a Companion
# (/project1/fxg_avisos) y control/fx_globales.json (que FX hay: lo lee gen_companion_fx_globales.py).
# Despues: setup_ui.py (pestana FX GLOBALES) y, fuera de TD, python control/gen_companion_fx_globales.py
import os, json
F = project.folder
P1, S = op('/project1'), op('/project2/show')
FB, CB, VV = P1.op('feedback_HSV1'), P1.op('curcuitBending1'), P1.op('lzx_vveb')


def en_show(c):
    pg = next((g for g in c.customPages if g.name == 'En show'), None) or c.appendCustomPage('En show')
    c.sortCustomPages('En show', *[g.name for g in c.customPages if g.name != 'En show'])
    return pg


def on_ab(c, on_default):
    pg = en_show(c)
    if not hasattr(c.par, 'On'):
        pg.appendToggle('On', label='ON (al aire)')[0].val = on_default
    if not hasattr(c.par, 'Preview'):
        p = pg.appendMenu('Preview', label='Previo (A/B)')[0]
        p.menuNames, p.menuLabels = ['despues', 'antes'], ['CON efecto', 'SIN efecto (antes)']
        p.default, p.val = 'despues', 'despues'


# 1 · FEEDBACK: ON por switch (el feedback sigue cocinando: el A/B lo ensena aunque este fuera del aire)
on_ab(FB, False)       # nace APAGADO (2026-12-01): con Estela visible por default, un show nuevo arrancaba con feedback al aire
# valores de nacimiento que SI se ven (2026-12-01): con Alphamult y Valuemult en 0, prender el feedback no hacia nada
# ("prendido pero no se ve", ACHAL). Solo la primera vez: despues manda lo que se ajuste en el show.
# Tambien el DEFAULT: "Reset" / "Reset todo" de FX GLOBALES regresa al default, y en 0 volvia a ser invisible.
FB.par.Alphamult.default, FB.par.Valuemult.default = 0.6, 0.9      # cuanta estela se mezcla · cuanto dura
if not FB.fetch('fxg_nacido', False, search=False):
    if float(FB.par.Alphamult.eval()) == 0.0 and float(FB.par.Valuemult.eval()) == 0.0:
        FB.par.Alphamult, FB.par.Valuemult = 0.6, 0.9
    FB.store('fxg_nacido', True)
sw = P1.op('feedback_bypass') or P1.create(switchTOP, 'feedback_bypass')
sw.nodeX, sw.nodeY = FB.nodeX, FB.nodeY - 160
# lo que entra a la cadena: la MEZCLA visual + CCTV (setup_blend_visesc.py) si existe; si no, la escena directo.
# (2026-12-01: antes conectaba select2 siempre y, al correrlo despues del blend, dejaba la MEZCLA fuera de la salida)
_entra = P1.op('blend_vis_esc') or P1.op('select2')
sw.inputConnectors[0].connect(_entra.outputConnectors[0])
if _entra.name == 'blend_vis_esc':
    FB.inputConnectors[0].connect(_entra.outputConnectors[0])
sw.inputConnectors[1].connect(FB.outputConnectors[0])
sw.par.index.expr = "1 if op('feedback_HSV1').par.On else 0"
CB.inputConnectors[0].connect(sw)

# 2 · CIRCUIT: ON se suma a Power ADENTRO (switch onOff = Power o On); Power queda libre para el MIDI como antes.
# (2026-12-01) Antes se le ponia una expresion a Power sin pasarlo a modo expresion: Power seguia en 0 y la tarjeta
# decia AL AIRE sin que se viera nada.
on_ab(CB, bool(CB.par.Power.eval()))
pw = CB.par.Power
if 'me.par.On' in (pw.expr or ''):
    pw.expr = ''
t3 = CB.op('transform3')            # Fx1: venia con sx 1.1 = la imagen se estiraba a los lados al prenderlo (2026-12-01)
if t3 is not None:
    t3.par.sx = 1.0
oo = CB.op('onOff')
if oo is not None:
    oo.par.index.expr = "1 if (parent().par.Power or parent().par.On) else 0"
    oo.par.index.mode = ParMode.EXPRESSION

# 3 · ruta OSC del Stream Deck en el DAT vivo (el archivo control/oscin1_callbacks.py ya la trae)
cb = op('/project2/base17/escena_modular/oscin1_callbacks')
src = open(F + '/control/oscin1_callbacks.py', encoding='utf-8').read().lstrip('﻿')
if cb is not None and ('def fxInc' not in cb.text or 'def fxReset' not in cb.text):
    bloque = src[src.index("FXG = {"):src.index("def setFx(i):")]
    rama = ("\telif len(parts) == 3 and parts[1] == 'fxg' and parts[2] == 'reset':\n"
            "\t\tfxReset(args[0] if args and isinstance(args[0], str) else 'all')\n"
            "\telif len(parts) == 4 and parts[1] == 'fxg' and parts[3] == 'Reset':\n"
            "\t\tfxReset(parts[2])\n"
            "\telif len(parts) == 4 and parts[1] == 'fxg':\n"
            "\t\tfxInc(parts[2], parts[3], args[0] if args else 1)\n")
    ancla = "\telif len(parts) == 4 and parts[1] == 'show' and parts[2] == 'inc':"
    t = cb.text
    # quitar bloque / rama viejos antes de reinyectar (idempotente)
    if 'FXG = {' in t:
        i, j = t.index('FXG = {'), t.index('def setFx(i):')
        t = t[:i] + t[j:]
    for vieja in ("\telif len(parts) == 4 and parts[1] == 'fxg':\n\t\tfxInc(parts[2], parts[3], args[0] if args else 1)\n",):
        t = t.replace(vieja, '')
    if 'def setFx(i):' in t and ancla in t:
        t = t.replace('def setFx(i):', bloque + 'def setFx(i):', 1).replace(ancla, rama + ancla, 1)
        cb.text = t
        print('[ok] oscin1_callbacks: rutas /td/fxg/... + /td/fxg/reset')
    else:
        print('[aviso] oscin1_callbacks no tiene las anclas; correr control/actualizar_companion.py')

# 4 · VVEB: el MIDI Mix entra en modo VVEB tambien con FX GLOBALES -> VVEB elegido en la UI
VIEJO = "    return u is not None and u.fetch('tab_show', '', search=False) == 'vveb'"
NUEVO = ("    t = u.fetch('tab_show', '', search=False) if u is not None else ''\n"
         "    return t == 'vveb' or (t == 'fxg' and u.fetch('fxg_sel', '', search=False) == 'vveb')")
vc = VV.op('vveb_ctl') if VV is not None else None
if vc is not None and VIEJO in vc.text:
    vc.text = vc.text.replace(VIEJO, NUEVO)

# 5 · estado a Companion: variables fxg_<fb|cb>_<par> (ON, %, CON / SIN)
CTL = r'''# fxg_ctl — estado de FEEDBACK y CIRCUIT al Stream Deck (lo escribe builders/herramientas/setup_fx_globales.py)
FX = {'fb': '/project1/feedback_HSV1', 'cb': '/project1/curcuitBending1'}
AB = {'despues': 'CON', 'antes': 'SIN'}


def txt(p):
    v = p.eval()
    if p.isToggle:
        return 'ON' if v else ''
    if p.isMenu:
        return AB.get(v, str(v))
    if p.isFloat:
        r = (p.normMax - p.normMin) or 1.0
        return '%d%%' % round((float(v) - p.normMin) / r * 100)
    return str(v)


def avisar(clave, p):
    o = op('cmp_out')
    if o is None or p.isPulse or p.style == 'Header':
        return
    try:
        o.sendOSC('/custom-variable/fxg_%s_%s/value' % (clave, p.name.lower()), [txt(p)])
    except Exception:
        pass


def avisar_todo():
    for k, ruta in FX.items():
        c = op(ruta)
        if c is not None:
            for p in c.customPars:
                avisar(k, p)
'''
A = P1.op('fxg_avisos') or P1.create(baseCOMP, 'fxg_avisos')
A.nodeX, A.nodeY = sw.nodeX + 200, sw.nodeY
A.comment = 'FX GLOBALES -> Companion (setup_fx_globales.py)'
for c in list(A.children):
    c.destroy()
ctl = A.create(textDAT, 'fxg_ctl')
ctl.text = CTL
port = 12321
pj = F + '/proyecto.json'
if os.path.exists(pj):
    port = int(json.load(open(pj, encoding='utf-8')).get('companion', {}).get('companion_escucha', 12321))
co = A.create(oscoutDAT, 'cmp_out')
co.par.address, co.par.port = '127.0.0.1', port
co.nodeY = -150
for i, (k, c) in enumerate((('fb', FB), ('cb', CB))):
    d = A.create(parameterexecuteDAT, 'avisos_' + k)
    d.par.op, d.par.pars, d.par.valuechange = c.path, '*', True
    d.nodeX, d.nodeY = 200, -150 * i
    d.text = ("def onValueChange(par, prev):\n"
              "    op('fxg_ctl').module.avisar('%s', par)\n"
              "    return\n" % k)
ctl.module.avisar_todo()

# 6 · que FX hay en este show, en el orden de la cadena (BLEND se agrega desde setup_blend_visesc.py)
fx = []
if P1.op('blend_vis_esc') is not None:
    fx.append({'clave': 'bl', 'nombre': 'BLEND'})
fx += [{'clave': 'fb', 'nombre': 'FEEDBACK'}, {'clave': 'cb', 'nombre': 'CIRCUIT B.'}]
if VV is not None:
    fx.append({'clave': 'vveb', 'nombre': 'VVEB'})
json.dump({'fx': fx}, open(F + '/control/fx_globales.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('[ok] FX GLOBALES: %s · FEEDBACK On=%s · CIRCUIT On=%s Power=%s · Companion :%d' % (
    ' -> '.join(f['nombre'] for f in fx), FB.par.On.eval(), CB.par.On.eval(), CB.par.Power.eval(), port))

# FX GLOBALES con AUDIO (de ACHAL): pagina Audio en cada FX (apagada por default) y el motor que la mueve
_p = project.folder + '/builders/herramientas/setup_fxg_audio.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), {'__file__': _p})
