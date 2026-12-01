# prueba_tapa_esc.py — SIN abrir ventanas. 1) LAPTOP CERRADA: con monitores falsos, externos() de las dos ventanas.
# 2) la salida no va al monitor de la UI. 3) Esc: cierra la UI (/perform), no la salida. Escribe en control/armar_log.txt.
LOG = project.folder + '/control/armar_log.txt'
out = []


class M:
    def __init__(self, w, h, prim):
        self.width, self.height, self.isPrimary = w, h, prim


for nom, dat, comp in (('pantalla', '/project1/led/led_ventana', '/project1/led'), ('slices', '/project1/slices/slices_ventana', '/project1/slices')):
    mod = op(dat).module
    C = op(comp)
    viejo = C.fetch('mon_salida', None, search=False)
    C.store('mon_salida', (1920, 1080))
    mod.monitors = [M(1920, 1080, True)]                  # tapa cerrada: queda el proyector, ahora principal
    a = mod.externos()
    mod.monitors = [M(1366, 768, True)]                   # se fue el proyector, queda la lap
    b = mod.externos()
    del mod.monitors
    if viejo is None:
        C.unstore('mon_salida')
    else:
        C.store('mon_salida', viejo)
    out.append('%s: laptop cerrada -> externos %s (debe ser [0]) · sin proyector -> %s (debe ser [])' % (nom, a, b))

# la salida nunca va al monitor de la UI
for d in ('/project1/slices/slices_ventana', '/project1/led/led_ventana'):
    m = op(d).module
    u, e = m.ui_monitor(), m.externos()
    out.append('%s: UI en monitor %s -> salida a %s %s' % (d.split('/')[-1], u, e, '[ok]' if u not in e[:1] else '[X] cae en la UI'))
out.append('Esc: /perform closeescape = %s (Esc cierra la UI) · salidas: %s' % (
    op('/perform').par.closeescape.eval(), [op(w).par.closeescape.eval() for w in ('/salida_led', '/salida_slices') if op(w)]))
open(LOG, 'w', encoding='utf-8').write(chr(10).join(out) + chr(10) + '== fin' + chr(10))
