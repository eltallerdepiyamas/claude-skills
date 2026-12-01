# solido_logo.py — 2026-11-21 dia 2 (pedido: "los solidos de color del fx con el logo de Bacardi encima, y que el chaser /
# efecto le de el brillo"). En SOLO EFECTOS (color solido), opcion de dibujar el sello en cada bocina, centrado, encima del
# solido. Va en el shader `base` de /project1/slices, ANTES de los efectos: chaser / onda / respira / cascada lo afectan.
# Pagina Efectos > SOLO EFECTOS: FONDO: Baselogo (on/off), Baselogotinta (otra tinta de la paleta / negro / blanco),
# Baselogotam (tamano dentro del circulo). Logo = assets/logo_murcielago.png; su luminancia da el grabado (lineas negras).
# Seguro: el shader nuevo se compila primero en una copia fuera de la cadena; si falla no se toca el `base` real.
# PRENDER = True deja Baselogo prendido.  QUITAR = True regresa el shader de antes (guardado en base_frag_antes_logo).
PRENDER = True
QUITAR = False
C = op('/project1/slices')
g = C.op('base')
frag = op(g.par.pixeldat.eval())

NUEVO = r"""// base — lo que reciben los efectos: el visual (mapa) o, en SOLO EFECTOS, color solido en las bocinas
// 2026-11-21: con Baselogo, el sello encima del solido en cada bocina (entrada 2 = logo; indice.ba = posicion en el slice)
uniform vec4 uBase;    // x 1 = solo efectos · y nivel · z prueba (bordes / guia: pasa el mapa tal cual)
uniform vec4 uTinta;
uniform vec4 uLogo;    // x logo on · y tamano (fraccion del slice)
uniform vec4 uLogoCol; // color del logo
out vec4 fragColor;
void main() {
    vec4 src = texture(sTD2DInputs[0], vUV.st);
    if (uBase.x < 0.001 || uBase.z > 0.5) { fragColor = TDOutputSwizzle(vec4(src.rgb, 1.0)); return; }
    vec4 m = texelFetch(sTD2DInputs[1], ivec2(gl_FragCoord.xy), 0);
    float dentro = m.r < -0.5 ? 0.0 : 1.0;
    vec3 sol = uTinta.rgb * uBase.y * dentro;
    if (uLogo.x > 0.5 && dentro > 0.5) {
        vec2 l = (m.ba - 0.5) / max(uLogo.y, 0.05) + 0.5;
        if (l.x > 0.0 && l.y > 0.0 && l.x < 1.0 && l.y < 1.0) {
            vec4 lg = texture(sTD2DInputs[2], l);
            float lum = max(lg.r, max(lg.g, lg.b));          // relleno y brillos = color · grabado = negro
            sol = mix(sol, uLogoCol.rgb * uBase.y * lum, lg.a);
        }
    }
    fragColor = TDOutputSwizzle(vec4(mix(src.rgb, sol, clamp(uBase.x, 0.0, 1.0)), 1.0));   // fundido
}
"""
H = "op('/project2/show').par"
COL = ("[%s.Colorb%s, %s.Colora%s, %s.Colora%s][parent().par.Basetinta.menuIndex] if parent().par.Baselogotinta.eval() == 'otra' "
       "else (1.0 if parent().par.Baselogotinta.eval() == 'blanco' else 0.0)")


def poner_uniforms(t):
    t.par.vec2name = 'uLogo'
    t.par.vec2valuex.expr = 'int(parent().par.Baselogo.eval())'
    t.par.vec2valuey.expr = 'parent().par.Baselogotam'
    t.par.vec3name = 'uLogoCol'
    for i, ch in enumerate('rgb'):
        getattr(t.par, 'vec3value' + 'xyz'[i]).expr = COL % (H, ch, H, ch, H, ch)
    t.par.vec3valuew = 1.0


if QUITAR:
    viejo = C.op('base_frag_antes_logo')
    frag.text = viejo.text
    C.par.Baselogo = False
    print('[ok] shader de antes regresado')
else:
    # 1) parametros (apagados) en Efectos > SOLO EFECTOS: FONDO
    pg = next(x for x in C.customPages if x.name == 'Efectos')
    if not hasattr(C.par, 'Baselogo'):
        p = pg.appendToggle('Baselogo', label='Logo encima del solido')[0]; p.default = False; p.val = False
    if not hasattr(C.par, 'Baselogotinta'):
        p = pg.appendMenu('Baselogotinta', label='Color del logo')[0]
        p.menuNames = ['otra', 'negro', 'blanco']
        p.menuLabels = ['La otra tinta de la paleta', 'Negro', 'Blanco']
        p.default = 'otra'; p.val = 'otra'
    if not hasattr(C.par, 'Baselogotam'):
        p = pg.appendFloat('Baselogotam', label='Tamano del logo (en la bocina)')[0]
        p.default = 0.8; p.val = 0.8; p.normMin, p.normMax = 0.3, 1.0
    nombres = [x.name for x in pg.pars]
    if 'Basenivel' in nombres:
        resto = [n for n in nombres if n not in ('Baselogo', 'Baselogotinta', 'Baselogotam')]
        i = resto.index('Basenivel') + 1
        pg.sort(*(resto[:i] + ['Baselogo', 'Baselogotinta', 'Baselogotam'] + resto[i:]))
    # 2) el logo
    lg = C.op('base_logo') or C.create(moviefileinTOP, 'base_logo')
    lg.par.file = project.folder + '/assets/logo_murcielago.png'
    lg.nodeX, lg.nodeY = g.nodeX, g.nodeY - 200
    if C.op('eq_datos') is not None:              # ledfx_eq se instalo antes: que su LOGO use el logo de verdad
        C.op('eq_datos').inputConnectors[1].connect(lg)
        if C.op('eq_sin_logo') is not None:
            C.op('eq_sin_logo').destroy()
    # 3) prueba en una copia fuera de la cadena
    td = C.op('_prueba_base_frag') or C.create(textDAT, '_prueba_base_frag')
    td.text = NUEVO
    tg = C.op('_prueba_base') or C.create(glslTOP, '_prueba_base')
    tg.par.pixeldat = td.path
    for i, src in enumerate((g.inputs[0], g.inputs[1], lg)):
        tg.inputConnectors[i].connect(src)
    tg.par.vec0name, tg.par.vec1name = 'uBase', 'uTinta'
    poner_uniforms(tg)
    tg.cook(force=True)
    err = tg.errors() + tg.warnings()
    info = ''
    try:
        info = C.op('_prueba_base_info').text if C.op('_prueba_base_info') else ''
    except Exception:
        pass
    print('prueba en copia:', err or 'compila sin errores')
    if err and 'error' in err.lower():
        print('[X] NO se toco el base real')
    else:
        # 4) al base real: guardar el shader de antes, conectar el logo, uniforms, texto nuevo
        bk = C.op('base_frag_antes_logo') or C.create(textDAT, 'base_frag_antes_logo')
        if 'uLogo' not in frag.text:
            bk.text = frag.text
        g.inputConnectors[2].connect(lg)
        poner_uniforms(g)
        frag.text = NUEVO
        g.cook(force=True)
        print('[ok] base con logo · errores base:', g.errors() or 'ninguno')
        if PRENDER:
            C.par.Baselogo = True
    for n in ('_prueba_base', '_prueba_base_frag'):
        if C.op(n) is not None:
            C.op(n).destroy()
    print('Baselogo', C.par.Baselogo.eval(), '| tinta logo', C.par.Baselogotinta.eval(), '| tam', C.par.Baselogotam.eval())
