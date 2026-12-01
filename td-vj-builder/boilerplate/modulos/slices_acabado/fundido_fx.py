# fundido_fx.py (2026-11-20 noche, pedido del usuario: "entre fx y visual se corta"): FUNDIDO de entrada / salida para
# EQ, Barrido y el fondo solido (Solo efectos) de la segunda capa. Antes se prendian y apagaban en un cuadro.
#   fade_lib (Text DAT en /project1/slices): v('Eqon') = 0..1 que sigue al interruptor en Fadeseg segundos (con ease).
#   Los shaders mezclan con ese valor: mix(src, efecto, fade). Pagina Efectos -> 'Fundido de efectos (s)' (1.0).
# Corre en TD (parcha lo vivo) o con python normal: python control/fundido_fx.py  (parcha los instaladores de los modulos).
FADE_LIB = r'''# fade_lib — fundido de entrada / salida de los efectos de segunda capa (lo escribe control/fundido_fx.py)
def _obj(C, nombre):
    p = getattr(C.par, nombre)
    if nombre == 'Salemezcla':
        return 1.0 if p.eval() == 'efectos' else 0.0
    return 1.0 if p.eval() else 0.0


def v(nombre):
    C = me.parent()
    if not hasattr(C.par, nombre):
        return 0.0
    obj = _obj(C, nombre)
    t = absTime.seconds
    val, t0 = C.fetch('fade_' + nombre, (obj, t), search=False)
    dur = max(C.par.Fadeseg.eval(), 0.01) if hasattr(C.par, 'Fadeseg') else 1.0
    paso = max(0.0, min(t - t0, 0.25)) / dur
    val = obj if abs(obj - val) <= paso else val + (paso if obj > val else -paso)
    C.store('fade_' + nombre, (val, t))
    return val * val * (3.0 - 2.0 * val)
'''

# (texto viejo, texto nuevo) en cada shader / instalador
EQ = [("if (uEq.x < 0.5) { fragColor", "if (uEq.x < 0.001) { fragColor"),
      ("    fragColor = TDOutputSwizzle(vec4(col, 1.0));\n}\n'''", "    fragColor = TDOutputSwizzle(vec4(mix(src.rgb, col, clamp(uEq.x, 0.0, 1.0)), 1.0));   // fundido\n}\n'''"),
      ("g.par.vec0valuex.expr = 'int(parent().par.Eqon.eval())'",
       "g.par.vec0valuex.expr = \"op('fade_lib').module.v('Eqon') if op('fade_lib') is not None else int(parent().par.Eqon.eval())\"")]
BAR = [("if (uGlow.x < 0.5) { fragColor", "if (uGlow.x < 0.001) { fragColor"),
       ("fragColor = TDOutputSwizzle(vec4(src.rgb + g * uGlow.w * uRitmo.z, 1.0));",
        "fragColor = TDOutputSwizzle(vec4(src.rgb + g * uGlow.w * uRitmo.z * clamp(uGlow.x, 0.0, 1.0), 1.0));   // fundido"),
       ("g.par.vec0valuex.expr = 'int(parent().par.Barridoon.eval())'",
        "g.par.vec0valuex.expr = \"op('fade_lib').module.v('Barridoon') if op('fade_lib') is not None else int(parent().par.Barridoon.eval())\"")]
BASE = [("if (uBase.x < 0.5 || uBase.z > 0.5)", "if (uBase.x < 0.001 || uBase.z > 0.5)"),
        ("fragColor = TDOutputSwizzle(vec4(uTinta.rgb * uBase.y * dentro, 1.0));",
         "fragColor = TDOutputSwizzle(vec4(mix(src.rgb, uTinta.rgb * uBase.y * dentro, clamp(uBase.x, 0.0, 1.0)), 1.0));   // fundido"),
        ("gb.par.vec0valuex.expr = \"1 if parent().par.Salemezcla.eval() == 'efectos' else 0\"",
         "gb.par.vec0valuex.expr = \"op('fade_lib').module.v('Salemezcla') if op('fade_lib') is not None else (1 if parent().par.Salemezcla.eval() == 'efectos' else 0)\"")]


def cambiar(txt, pares, solo_shader):
    n = 0
    for a, b in pares:
        if solo_shader and ('.expr' in a):
            continue
        if b in txt:
            continue
        if a in txt:
            txt = txt.replace(a, b.replace("\n}\n'''", '\n}\n') if solo_shader else b)
            n += 1
    return txt, n


try:
    op
    EN_TD = True
except NameError:
    EN_TD = False

if EN_TD:
    C = op('/project1/slices')
    d = C.op('fade_lib') or C.create(textDAT, 'fade_lib')
    d.text = FADE_LIB
    d.nodeX, d.nodeY = 1200, 500
    pg = next(p for p in C.customPages if p.name == 'Efectos')
    if not hasattr(C.par, 'Fadeseg'):
        p = pg.appendFloat('Fadeseg', label='Fundido de efectos (s)')[0]
        p.default, p.val = 1.0, 1.0
        p.normMin, p.normMax, p.min, p.clampMin = 0.0, 3.0, 0.0, True
    orden = [t[0].tupletName for t in pg.parTuplets]
    orden.remove('Fadeseg')
    orden.insert(orden.index('Salemezcla') + 1, 'Fadeseg')
    pg.sort(*orden)
    hechos = []
    for g in C.findChildren(type=glslTOP, depth=1):
        nom = g.par.vec0name.eval()
        pares = {'uEq': EQ, 'uGlow': BAR, 'uBase': BASE}.get(nom)
        if pares is None:
            continue
        dat = g.par.pixeldat.eval()
        txt, n = cambiar(dat.text, pares, True)
        dat.text = txt
        on = {'uEq': 'Eqon', 'uGlow': 'Barridoon', 'uBase': 'Salemezcla'}[nom]
        viejo = {'Salemezcla': "(1 if parent().par.Salemezcla.eval() == 'efectos' else 0)"}.get(on, 'int(parent().par.%s.eval())' % on)
        g.par.vec0valuex.expr = "op('fade_lib').module.v('%s') if op('fade_lib') is not None else %s" % (on, viejo)
        hechos.append('%s(%s) shader %d cambios, err: %s' % (g.name, nom, n, g.errors() or 'ok'))
    print('[ok] fundido de efectos:', ' | '.join(hechos), '| Fadeseg', C.par.Fadeseg.eval())
else:
    import os
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'modulos')
    for carpeta, pares in (('ledfx_eq', EQ), ('ledfx_barrido', BAR), ('led_slices', BASE)):
        p = os.path.join(raiz, carpeta, 'instalar.py')
        s = open(p, encoding='utf-8').read()
        s, n = cambiar(s, pares, False)
        open(p, 'w', encoding='utf-8').write(s)
        print(carpeta, n, 'cambios')
