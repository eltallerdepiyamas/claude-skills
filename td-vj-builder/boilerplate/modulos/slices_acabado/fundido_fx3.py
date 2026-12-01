# fundido_fx3.py — 2026-11-21 dia 2 (pedido: "el fx entra muy intenso", p.ej. al entrar con Moneda Glitch). EQ, Barrido
# y el fondo solido ya entraban con fundido (fundido_fx.py / fundido_fx2.py); CHASER, ONDA, RESPIRA y CASCADA se prendian
# de golpe (uniform x = 0/1). Ahora tambien con fundido de Fadeseg s: fade_lib escribe Fadechaser / Fadeonda /
# Faderespira / Fadecascada (lectura, pagina Efectos) y cada shader mezcla mix(visual, efecto, fade).
# Orden seguro: 1) parametros y fade_lib (arrancan en el estado actual) 2) shaders (con x = 0/1 se ven igual)
# 3) expresiones. Idempotente. Tras reinstalar led_slices / ledfx_*: correr fundido_fx.py, fundido_fx2.py y este.
C = op('/project1/slices')
NUEVOS = (('Fadechaser', 'Chaseron', 'chaser_led', 'uCh'), ('Fadeonda', 'Ondaon', 'onda_led', 'uOn'),
          ('Faderespira', 'Respiraon', 'respira_led', 'uRes'), ('Fadecascada', 'Cascadaon', 'cascada_led', 'uCas'))

# 1) parametros de lectura + fade_lib
pg = next(g for g in C.customPages if g.name == 'Efectos')
for dest, on, top, u in NUEVOS:
    if not hasattr(C.par, dest):
        p = pg.appendFloat(dest, label=dest.replace('Fade', 'Fundido ') + ' (lectura)')[0]
        p.val = 1.0 if getattr(C.par, on).eval() else 0.0
        p.readOnly = True
fl = C.op('fade_lib')
t = fl.text
VIEJO = "('Fadesolido', 'Salemezcla', 'base'))"
if 'Fadechaser' not in t:
    assert t.count(VIEJO) == 1
    t = t.replace(VIEJO, "('Fadesolido', 'Salemezcla', 'base'),\n        " +
                  ", ".join("('%s', '%s', '%s')" % (d, o, g) for d, o, g, _u in NUEVOS) + ")")
    fl.text = t

# 2) shaders: el "if apagado" solo con fade ~0 y la salida mezclada con el fade
CAMBIOS = {
    'chaser_led': [('if (uCh.x < 0.5)', 'if (uCh.x < 0.001)'),
                   ('    fragColor = TDOutputSwizzle(vec4(col, 1.0));', '    fragColor = TDOutputSwizzle(vec4(mix(src.rgb, col, clamp(uCh.x, 0.0, 1.0)), 1.0));')],
    'onda_led': [('if (uOn.x < 0.5)', 'if (uOn.x < 0.001)'),
                 ('    fragColor = TDOutputSwizzle(vec4(col, 1.0));', '    fragColor = TDOutputSwizzle(vec4(mix(src.rgb, col, clamp(uOn.x, 0.0, 1.0)), 1.0));')],
    'respira_led': [('if (uRes.x < 0.5)', 'if (uRes.x < 0.001)'),
                    ('vec4(src.rgb * mix(uRes.z, 1.0, nivel), 1.0)', 'vec4(mix(src.rgb, src.rgb * mix(uRes.z, 1.0, nivel), clamp(uRes.x, 0.0, 1.0)), 1.0)')],
    'cascada_led': [('if (uCas.x < 0.5)', 'if (uCas.x < 0.001)'),
                    ('mix(vivo.rgb, atras, uCas.y)', 'mix(vivo.rgb, atras, uCas.y * clamp(uCas.x, 0.0, 1.0))')],
}
res = []
for top, cambios in CAMBIOS.items():
    d = op(C.op(top).par.pixeldat.eval())
    s = d.text
    for viejo, nuevo in cambios:
        if nuevo in s:
            continue
        # la linea de salida puede no llevar sangria
        if s.count(viejo) != 1 and viejo.startswith('    ') and s.count(viejo.strip()) == 1:
            viejo, nuevo = viejo.strip(), nuevo.strip()
        assert s.count(viejo) == 1, '%s: no encontre %r (%d)' % (top, viejo, s.count(viejo))
        s = s.replace(viejo, nuevo)
    d.text = s
    res.append((top, C.op(top).errors() or 'ok'))

# 3) expresiones: el x de cada uniform lee su fundido
for dest, on, top, u in NUEVOS:
    C.op(top).par.value0x.expr = "parent().par.%s" % dest
print('[ok] fundido de chaser / onda / respira / cascada (Fadeseg %.1f s) · shaders: %s' % (C.par.Fadeseg.eval(), res))
print('ahora:', {d: round(getattr(C.par, d).eval(), 2) for d, *_ in NUEVOS}, '| on:', {o: getattr(C.par, o).eval() for _d, o, *_r in NUEVOS})
