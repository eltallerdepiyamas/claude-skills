# setup_pantalla_unica.py — show a UNA pantalla LED, estilo Resolume (necesita el modulo led_salida). Ejemplo (ACHAL,
#   Flow Fest 2026): salida 1 a 3840 x 2160; pantalla principal 2184 x 1248 en X 0, Y 0 (21 x 6 gabinetes de 104 x 208).
#   - Resolucion del show = la de la pantalla (2184 x 1248): todo se dibuja 1:1, sin estirar.
#   - /project1/led: sin cuadricula de banner; la salida completa va directo al lienzo 3840 x 2160 en (X, Y).
#   - El pixel map del venue va en TEST PATTERN (Patron = imagen); si mide lo de la salida, sale tal cual (setup_lienzo_completo.py).
#   - La ventana de salida nunca cae en el monitor de la UI: va al primer monitor que no es el de la UI
#     (prefiere uno que no sea el principal); el que elijas en SALIDA se queda.
#   Los datos salen de proyecto.json -> "led". Idempotente.
import json
R = project.folder
cfg = json.load(open(R + '/proyecto.json', encoding='utf-8'))
led = cfg.get('led', {})
PW, PH = int(led.get('pantalla_w', 2184)), int(led.get('pantalla_h', 1248))
S = op('/project2/show')
B = op('/project1/led')

# 1 · resolucion del show = la de la pantalla
S.par.W, S.par.H = PW, PH

# 2 · lienzo del procesador y posicion
B.par.Lienzow, B.par.Lienzoh = int(led.get('lienzo_w', 3840)), int(led.get('lienzo_h', 2160))
B.par.Posx, B.par.Posy = int(led.get('x', 0)), int(led.get('y', 0))
if led.get('pixelmap'):
    S.par.Imagenarchivo = led['pixelmap']        # el pixel map del venue = TEST PATTERN en modo imagen
B.par.Prueba = False

# 3 · una pantalla: lo que entra a master_banner va directo (ajustado al tamano de la pantalla) al lienzo
mb = B.op('master_banner')
src = mb.inputs[0] if mb.inputs else None
while src is not None and src.parent() == B and src.inputs:       # sale de /project1/led hasta la fuente real
    src = src.inputs[0]
ts = op('/project1/test_switch')
if ts is not None:
    src = ts            # con TEST PATTERN prendido, el patron tambien sale por la pantalla
fit = B.op('pantalla') or B.create(fitTOP, 'pantalla')
fit.nodeX, fit.nodeY = mb.nodeX, mb.nodeY + 150
if src is not None:
    if src.parent() != B:                 # de otra red: entra con un Select TOP
        sel = B.op('pantalla_in') or B.create(selectTOP, 'pantalla_in')
        sel.par.top = src.path
        sel.nodeX, sel.nodeY = fit.nodeX - 200, fit.nodeY
        src = sel
    fit.inputConnectors[0].connect(src)
fit.par.outputresolution = 'custom'
fit.par.resolutionw.expr = "op('/project2/show').par.W"
fit.par.resolutionh.expr = "op('/project2/show').par.H"
fit.par.fit = 'fill'
B.op('fuente_led').inputConnectors[0].connect(fit)
fit.comment = 'Una pantalla: salida completa -> lienzo. master_banner ya no se usa.'

# 4 · la salida nunca al monitor de la UI
EXT_VIEJO = "    return [i for i, m in enumerate(monitors) if not m.isPrimary]"
EXT_NUEVO = ("    ui = op('/perform')\n"
             "    ui_m = int(ui.par.monitor.eval()) if ui is not None and ui.isOpen else -1\n"
             "    libres = [i for i in range(len(monitors)) if i != ui_m]\n"
             "    return sorted(libres, key=lambda i: monitors[i].isPrimary)    # primero los que no son el principal")
v = B.op('led_ventana')
if EXT_VIEJO in v.text:
    v.text = v.text.replace(EXT_VIEJO, EXT_NUEVO)
# 4b · siempre al OTRO monitor (el mas grande que no es el de la UI); no se elige numero
for a, b in (
        ("    return sorted(libres, key=lambda i: monitors[i].isPrimary)    # primero los que no son el principal",
         "    return sorted(libres, key=lambda i: (-monitors[i].width * monitors[i].height, monitors[i].isPrimary))    # el otro monitor: el mas grande libre"),
        ("        if int(B.par.Monitor.eval()) not in sec:\n            B.par.Monitor = sec[0]",
         "        B.par.Monitor = sec[0]          # siempre el otro monitor (no se elige)"),
        ("        elif not modo_show(w) or int(B.par.Monitor.eval()) not in sec:",
         "        elif not modo_show(w) or int(B.par.Monitor.eval()) != sec[0]:"),
        ("        donde = 'monitor externo %d (%dx%d)' % (B.par.Monitor.eval(), m.width, m.height)",
         "        donde = 'otro monitor (%dx%d)' % (m.width, m.height)")):
    v.text = v.text.replace(a, b)
# 5 · TEST PATTERN (show.Pantallas) ya sale por la pantalla: no abre su propia ventana si la salida esta armada
pw = op('/project1/perform_test_watch')
if pw is not None and 'Ledarmada' not in pw.text:
    pw.text = pw.text.replace("    if par.eval():\n        pw.par.winopen.pulse()",
                              "    if par.eval():\n"
                              "        if op('/project1/led').par.Ledarmada.eval():\n"
                              "            return            # el patron ya sale por la pantalla (test_switch -> led)\n"
                              "        pw.par.winopen.pulse()")
# 5b · la ventana vieja del test (768x1366, de otro show) ya no se usa: TEST PATTERN sale SIEMPRE por OUTPUT
#      (si OUTPUT esta apagado, lo prende: una sola ventana, en el otro monitor, con el pixel map correcto)
if pw is not None:
    pw.text = '''# TEST PATTERN (show.Pantallas): sale por OUTPUT (/salida_led). La ventana vieja perform_test ya no se abre.
def onValueChange(par, prev):
    pt = op('/project1/perform_test')
    if pt is not None and pt.isOpen:
        pt.par.winclose.pulse()
    if par.eval():
        L = op('/project1/led')
        if not L.par.Ledarmada.eval():
            L.par.Ledarmada = True
            L.op('led_ventana').module.colocar(True)
'''
print('fuente de la pantalla:', fit.inputs[0].path if fit.inputs else None)
print('[ok] una pantalla: show %dx%d -> lienzo %dx%d en (%d,%d) | externos %s | pixel map %s' % (
    PW, PH, B.par.Lienzow.eval(), B.par.Lienzoh.eval(), B.par.Posx.eval(), B.par.Posy.eval(),
    v.module.externos(), B.par.Pixelmap.eval()))
# 6 · imagen de prueba del tamano de la salida (pixel map del venue) va directo, sin recolocar
f = project.folder + '/builders/herramientas/setup_lienzo_completo.py'
exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), dict(globals(), __file__=f))
