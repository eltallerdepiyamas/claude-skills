# fundido_fx2.py (2026-11-20 noche): el fundido de efectos lo mueve un Execute DAT cada cuadro (fade_exec) y lo escribe
# en Fadeeq / Fadebarrido / Fadesolido (pagina Efectos, lectura); los shaders leen esos parametros. (La version que
# calculaba dentro de la expresion no avanzaba: TD no la recalcula cada cuadro.) Corre despues de fundido_fx.py.
C = op('/project1/slices')
pg = next(p for p in C.customPages if p.name == 'Efectos')
PARS = (('Fadeeq', 'Eqon', 'eq_led'), ('Fadebarrido', 'Barridoon', 'barrido_led'), ('Fadesolido', 'Salemezcla', 'base'))
for n, _on, _g in PARS:
    if not hasattr(C.par, n):
        p = pg.appendFloat(n, label=n.replace('Fade', 'Fundido ') + ' (lectura)')[0]
    getattr(C.par, n).readOnly = True
lib = C.op('fade_lib')
lib.text = r'''# fade_lib — fundido de entrada / salida de los efectos de segunda capa (control/fundido_fx.py / fundido_fx2.py)
PARS = %r


def _obj(C, nombre):
    p = getattr(C.par, nombre)
    if nombre == 'Salemezcla':
        return 1.0 if p.eval() == 'efectos' else 0.0
    return 1.0 if p.eval() else 0.0


def tick():
    C = me.parent()
    t = absTime.seconds
    dur = max(C.par.Fadeseg.eval(), 0.01) if hasattr(C.par, 'Fadeseg') else 1.0
    for dest, on, _g in PARS:
        if not hasattr(C.par, on) or not hasattr(C.par, dest):
            continue
        obj = _obj(C, on)
        val, t0 = C.fetch('fade_' + on, (obj, t), search=False)
        paso = max(0.0, min(t - t0, 0.25)) / dur
        val = obj if abs(obj - val) <= paso else val + (paso if obj > val else -paso)
        C.store('fade_' + on, (val, t))
        e = val * val * (3.0 - 2.0 * val)
        p = getattr(C.par, dest)
        if abs(p.eval() - e) > 1e-4:
            p.readOnly = False
            p.val = e
            p.readOnly = True


def v(nombre):
    C = me.parent()
    d = {on: dest for dest, on, _g in PARS}.get(nombre)
    return getattr(C.par, d).eval() if d and hasattr(C.par, d) else 0.0
''' % (PARS,)
ex = C.op('fade_exec') or C.create(executeDAT, 'fade_exec')
ex.nodeX, ex.nodeY = 1200, 400
ex.text = "# mueve el fundido de efectos cada cuadro (fade_lib)\ndef onFrameStart(frame):\n    op('fade_lib').module.tick()\n    return\n"
ex.par.framestart = True
ex.par.active = True
for dest, on, gname in PARS:
    g = C.op(gname)
    g.par.vec0valuex.expr = 'parent().par.%s' % dest
orden = [t[0].tupletName for t in pg.parTuplets]
for n, _o, _g in PARS:
    orden.remove(n)
i = orden.index('Fadeseg') + 1
orden[i:i] = [n for n, _o, _g in PARS]
pg.sort(*orden)
print('[ok] fade_exec · ', [(n, round(getattr(C.par, n).eval(), 2)) for n, _o, _g in PARS])
