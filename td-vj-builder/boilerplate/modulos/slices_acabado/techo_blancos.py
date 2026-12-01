# techo_blancos.py — 2026-11-21 noche (pedido: "los blancos de intensity y chaser son muy blancos; pantalla y master en 60").
# Al final de la salida de slices (mascara -> techo_blancos -> out_slices): comprime suave SOLO lo brillante.
# Debajo de la Rodilla no cambia nada; arriba se acerca al Techo sin pasarlo. Por el canal mas alto (no cambia el color).
# Pagina Efectos de /project1/slices, arriba: TECHO DE BLANCOS (Techoon, Techo, Techorodilla). Sale en el cel solo.
# QUITAR = True lo saca de la cadena (mascara -> out_slices otra vez).
QUITAR = False
TECHO, RODILLA = 0.8, 0.65
C = op('/project1/slices')
FRAG = r'''// techo_blancos — comprime lo brillante (rodilla suave) sin tocar medios ni oscuros
uniform vec4 uTecho;   // x on · y techo · z rodilla
out vec4 fragColor;
void main() {
    vec4 c = texture(sTD2DInputs[0], vUV.st);
    if (uTecho.x < 0.5) { fragColor = TDOutputSwizzle(c); return; }
    float techo = clamp(uTecho.y, 0.3, 1.0);
    float rod = min(uTecho.z, techo - 0.02);
    float m = max(c.r, max(c.g, c.b));
    if (m > rod) {
        float rango = techo - rod;
        float nm = rod + rango * (1.0 - exp(-(m - rod) / rango));
        c.rgb *= nm / m;
    }
    fragColor = TDOutputSwizzle(vec4(c.rgb, 1.0));
}
'''
m, o = C.op('mascara'), C.op('out_slices')
if QUITAR:
    o.inputConnectors[0].connect(m)
    if C.op('techo_blancos'):
        C.op('techo_blancos').destroy()
    print('[ok] techo fuera: mascara -> out_slices')
else:
    pg = next(p for p in C.customPages if p.name == 'Efectos')
    if not hasattr(C.par, 'Techoon'):
        pg.appendHeader('Htecho', label='TECHO DE BLANCOS (SALIDA)')
        q = pg.appendToggle('Techoon', label='Techo de blancos prendido')[0]; q.default = True
        q = pg.appendFloat('Techo', label='Techo (lo mas blanco que sale, 0-1)')[0]
        q.min, q.max, q.clampMin, q.clampMax, q.default = 0.3, 1.0, True, True, TECHO
        q = pg.appendFloat('Techorodilla', label='Desde donde comprime (abajo no cambia)')[0]
        q.min, q.max, q.clampMin, q.clampMax, q.default = 0.3, 1.0, True, True, RODILLA
        C.par.Techoon, C.par.Techo, C.par.Techorodilla = True, TECHO, RODILLA
        nombres = [p.name for p in pg.pars]
        prim = ['Htecho', 'Techoon', 'Techo', 'Techorodilla']
        pg.sort(*(prim + [n for n in nombres if n not in prim]))
    t = C.op('techo_blancos_pixel') or C.create(textDAT, 'techo_blancos_pixel')
    t.text = FRAG
    # prueba en copia
    g = C.op('_prueba_techo') or C.create(glslTOP, '_prueba_techo')
    g.par.pixeldat = t.path
    g.inputConnectors[0].connect(m)
    g.par.vec0name = 'uTecho'
    g.par.vec0valuex, g.par.vec0valuey, g.par.vec0valuez = 1, TECHO, RODILLA
    g.cook(force=True)
    err = g.errors()
    g.destroy()
    print('prueba en copia:', err or 'compila sin errores')
    if not err:
        g = C.op('techo_blancos') or C.create(glslTOP, 'techo_blancos')
        g.par.pixeldat = t.path
        g.par.format = m.par.format.eval() if hasattr(m.par, 'format') else g.par.format.eval()
        g.inputConnectors[0].connect(m)
        g.par.vec0name = 'uTecho'
        g.par.vec0valuex.expr = 'float(parent().par.Techoon)'
        g.par.vec0valuey.expr = 'parent().par.Techo'
        g.par.vec0valuez.expr = 'parent().par.Techorodilla'
        g.nodeX, g.nodeY = (m.nodeX + o.nodeX) / 2, m.nodeY - 150
        t.nodeX, t.nodeY = g.nodeX, g.nodeY - 150
        g.cook(force=True)
        if not g.errors():
            o.inputConnectors[0].connect(g)
        print('[ok] mascara -> techo_blancos -> out_slices · errores:', g.errors() or 'ninguno',
              '· techo', C.par.Techo.eval(), 'desde', C.par.Techorodilla.eval(), '· out_slices lee', o.inputs[0].name)
