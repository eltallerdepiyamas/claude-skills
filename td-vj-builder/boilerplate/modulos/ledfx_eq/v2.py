# efecto_eq_v2.py — 2026-11-21 noche (pedido: "armalas todas"). EQ de bocinas v2, formas nuevas en el menu Eqmodo:
#   brillo · anillo · nivel (de antes) · MEDIDOR GIGANTE (4 columnas x 3 filas: cada columna una banda que sube de
#   la fila C a la A, cruza tres bocinas) · SEGMENTOS (VU por escalones, como LED) · ESPEJO (crece del centro hacia
#   arriba y abajo) · LOGO (el sello de cada bocina se prende y late con su banda).
# Ademas: PICO QUE CAE (rayita / segmento en el maximo que baja despacio: eq_pico + eq_pico_fb), DOS TINTAS (cuerpo
# en una tinta, arriba / pico en la otra de la paleta) y, con Capavariar, al entrar el EQ cambia forma, ORDEN de
# bandas y dos tintas al azar (parche a capa_lib).
# Compila primero en una copia; si falla no toca nada. Conserva los valores. QUITAR = True regresa el shader de antes
# (guardado en eq_led_pixel_antes_v2) y el menu de 3 formas.
# Tras reinstalar ledfx_eq / led_slices: volver a correr (y fx_intensidad_global.py, blanco_fx_85.py).
QUITAR = False
C = op('/project1/slices')
S = 'op(\'/project2/show\').par.'

FRAG = r'''// eq_led v2 — cada bocina se prende con su banda del espectro (2026-11-21: medidor, segmentos, espejo, logo, pico)
uniform vec4 uEq;      // x on (fundido) · y modo · z fondo · w intensidad
uniform vec4 uCfg;     // x orden (0 graves->agudos, 1 agudos->graves, 2 graves al centro) · y dos tintas · z segmentos · w pico
uniform vec4 uTinta;
uniform vec4 uTinta2;  // la otra tinta de la paleta
uniform vec4 uLogo;    // x tamano del logo (fraccion de la bocina) · y bandas
out vec4 fragColor;
// entrada 2 = eq_datos 512x513: filas 0-511 = logo · fila 512 = nivel (r) y pico (g) de cada banda
const int FILA = 512;
float nivel(int k, int nb) { return clamp(texelFetch(sTD2DInputs[2], ivec2(clamp(k, 0, nb - 1), FILA), 0).r, 0.0, 1.0); }
float pico(int k, int nb)  { return clamp(texelFetch(sTD2DInputs[2], ivec2(clamp(k, 0, nb - 1), FILA), 0).g, 0.0, 1.0); }

// barra vertical en la coordenada h (0 abajo, 1 arriba) con nivel L y pico P
vec3 barra(vec3 src, float h, float L, float P, bool seg, float fuerza) {
    vec3 c = mix(uTinta.rgb, uTinta2.rgb, uCfg.y * smoothstep(0.15, 0.95, h));
    vec3 cp = mix(uTinta.rgb, uTinta2.rgb, uCfg.y);
    float lit, top, pk;
    if (seg) {
        float n = max(uCfg.z, 3.0);
        float s = floor(h * n);
        float f = fract(h * n);
        float hueco = step(0.14, f) * step(f, 0.86);
        float centro = (s + 0.5) / n;
        lit = step(centro, L) * hueco;
        top = 0.0;
        pk = (abs(centro - P) < 0.5 / n ? 1.0 : 0.0) * hueco * step(0.04, P) * uCfg.w * (1.0 - lit);
        return src * mix(uEq.z, 1.0, lit) + (c * lit * 0.55 * fuerza + cp * pk * 0.9) * uEq.w;
    }
    lit = 1.0 - smoothstep(L - 0.01, L + 0.01, h);
    top = exp(-abs(h - L) * 90.0) * step(0.02, L);
    pk = exp(-abs(h - P) * 110.0) * step(0.04, P) * uCfg.w * step(L + 0.02, P);
    return src * mix(uEq.z, 1.0, lit) + (c * (lit * 0.10 + top * 0.9) * fuerza + cp * pk * 0.9) * uEq.w;
}

void main() {
    vec4 src = texture(sTD2DInputs[0], vUV.st);
    if (uEq.x < 0.001) { fragColor = TDOutputSwizzle(vec4(src.rgb, 1.0)); return; }
    vec4 m = texelFetch(sTD2DInputs[1], ivec2(gl_FragCoord.xy), 0);      // indice: slice, cuantos, u, v
    if (m.r < -0.5) { fragColor = TDOutputSwizzle(vec4(src.rgb, 1.0)); return; }
    float N = max(m.g, 1.0);
    float i = m.r;
    int nb = max(int(uLogo.y + 0.5), 1);
    int modo = int(uEq.y + 0.5);
    vec2 lu = m.ba;
    vec3 col;

    if (modo == 3 && N > 11.5) {                          // MEDIDOR GIGANTE: 4 columnas x 3 filas
        float cc = mod(i, 4.0);
        float row = floor(i / 4.0);                        // 0 = fila A (arriba)
        float b = cc;
        if (uCfg.x > 1.5) b = abs(cc - 1.5) * 2.0;        // graves al centro (0..3)
        else if (uCfg.x > 0.5) b = 3.0 - cc;
        float kf = b / 3.0 * float(nb - 1);
        int k = int(floor(kf + 0.5));
        float L = max(nivel(k, nb), 0.5 * (nivel(k - 1, nb) + nivel(k + 1, nb)));
        float P = max(pico(k, nb), L);
        float h = (2.0 - row + lu.y) / 3.0;                 // altura en las tres filas
        col = barra(src.rgb, h, L, P, false, 1.0);
        col += mix(uTinta.rgb, uTinta2.rgb, uCfg.y * h) * (1.0 - smoothstep(L - 0.01, L + 0.01, h)) * 0.25 * uEq.w;
    } else {
        float b = i;                                       // posicion en el espectro 0..N-1
        if (uCfg.x > 1.5) b = abs(i - (N - 1.0) * 0.5) * 2.0;
        else if (uCfg.x > 0.5) b = N - 1.0 - i;
        int k = int(clamp(floor(b / max(N - 1.0, 1.0) * float(nb - 1) + 0.5), 0.0, float(nb - 1)));
        float L = nivel(k, nb);
        float P = max(pico(k, nb), L);
        vec3 tinta = mix(uTinta.rgb, uTinta2.rgb, uCfg.y * L);
        if (modo == 0) {                                   // BRILLO
            // luz propia (2026-11-21): la bocina se llena de tinta con su banda aunque abajo este negro
            float rr = length(lu - 0.5) * 2.0;
            float disco = 1.0 - smoothstep(0.7, 1.0, rr) * 0.6;
            col = src.rgb * mix(uEq.z, 1.0, L) + tinta * (L * L * 0.12 + L * 0.45 * disco) * uEq.w;
        } else if (modo == 1) {                            // ANILLO
            float r = length(lu - 0.5) * 2.0;
            float rad = 0.25 + 0.7 * L;
            float aro = exp(-pow((r - rad) / 0.045, 2.0)) * smoothstep(0.02, 0.15, L);
            float rp = 0.25 + 0.7 * P;
            float aro_p = exp(-pow((r - rp) / 0.02, 2.0)) * step(0.04, P) * uCfg.w * step(L + 0.03, P);
            col = src.rgb * mix(uEq.z, 1.0, L) + (tinta * aro + uTinta2.rgb * aro_p * 0.6) * uEq.w;
        } else if (modo == 4) {                            // SEGMENTOS
            col = barra(src.rgb, lu.y, L, P, true, 1.0);
        } else if (modo == 5) {                            // ESPEJO
            col = barra(src.rgb, abs(lu.y - 0.5) * 2.0, L, P, false, 1.0);
        } else if (modo == 6) {                            // LOGO
            float tam = max(uLogo.x, 0.05) * (0.92 + 0.12 * L);
            vec2 l = (lu - 0.5) / tam + 0.5;
            float glow = 0.0;
            if (l.x > 0.0 && l.y > 0.0 && l.x < 1.0 && l.y < 1.0) {
                vec4 lg = texture(sTD2DInputs[2], vec2(l.x, l.y * 511.0 / 513.0));
                float lum = max(lg.r, max(lg.g, lg.b));
                glow = lg.a * mix(0.3, 1.0, lum);
            }
            // luz propia: el sello se dibuja en su tinta (tenue en silencio, lleno con la banda)
            col = src.rgb * mix(uEq.z, 1.0, L) * (1.0 - glow * 0.5) + tinta * glow * (0.12 + 0.88 * L) * uEq.w;
        } else {                                           // NIVEL (VU de abajo hacia arriba)
            col = barra(src.rgb, lu.y, L, P, false, 1.0);
        }
    }
    fragColor = TDOutputSwizzle(vec4(mix(src.rgb, col, clamp(uEq.x, 0.0, 1.0)), 1.0));   // fundido
}
'''

PICO = r'''// eq_pico — pico de cada banda que cae despacio (entrada 0 = eq_tex, 1 = cuadro anterior)
uniform vec4 uPico;    // x segundos que tarda en caer todo · y segundos por cuadro
out vec4 fragColor;
void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    float L = texelFetch(sTD2DInputs[0], p, 0).r;
    float ant = texelFetch(sTD2DInputs[1], p, 0).g;
    float v = max(L, ant - uPico.y / max(uPico.x, 0.05));
    fragColor = vec4(L, clamp(v, 0.0, 1.0), 0.0, 1.0);      // r = nivel · g = pico
}
'''

DATOS = r'''// eq_datos — un solo TOP para eq_led (que solo acepta 3 entradas): filas 0-511 logo · fila 512 nivel / pico
out vec4 fragColor;
void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    if (p.y >= 512) {
        int nb = textureSize(sTD2DInputs[0], 0).x;
        fragColor = p.x < nb ? texelFetch(sTD2DInputs[0], ivec2(p.x, 0), 0) : vec4(0.0);
        return;
    }
    fragColor = texture(sTD2DInputs[1], (vec2(p) + 0.5) / 512.0);
}
'''

MODOS = [('brillo', 'Brillo'), ('anillo', 'Anillo'), ('nivel', 'Nivel (barra)'), ('medidor', 'Medidor gigante (4 x 3)'),
         ('segmentos', 'Segmentos LED'), ('espejo', 'Espejo'), ('logo', 'Logo que late')]

CAPA_VIEJO = "                pvar.val = random.choice(otros)\n"
CAPA_NUEVO = ("                pvar.val = random.choice(otros)\n"
              "            if pvar.name == 'Eqmodo':          # EQ v2: orden de bandas y dos tintas al azar\n"
              "                if getattr(H.par, 'Eqorden', None) is not None:\n"
              "                    H.par.Eqorden.val = random.choice(H.par.Eqorden.menuNames)\n"
              "                if getattr(H.par, 'Eqdostintas', None) is not None:\n"
              "                    H.par.Eqdostintas = random.random() < 0.5\n")


def pars():
    pg = next(p for p in C.customPages if p.name == 'EQ')
    p = C.par.Eqmodo
    v = p.eval()
    p.menuNames = [a for a, b in MODOS]; p.menuLabels = [b for a, b in MODOS]
    p.val = v if v in p.menuNames else 'nivel'
    if not hasattr(C.par, 'Eqdostintas'):
        pg.appendToggle('Eqdostintas', label='Dos tintas (cuerpo / arriba)')
    if not hasattr(C.par, 'Eqsegmentos'):
        q = pg.appendInt('Eqsegmentos', label='Segmentos (forma Segmentos LED)')[0]
        q.min, q.max, q.clampMin, q.clampMax, q.default, q.val = 3, 16, True, True, 8, 8
    if not hasattr(C.par, 'Eqpico'):
        q = pg.appendToggle('Eqpico', label='Pico que cae')[0]; q.default = True; q.val = True
    if not hasattr(C.par, 'Eqpicocaida'):
        q = pg.appendFloat('Eqpicocaida', label='Pico: tarda en caer (s)')[0]
        q.min, q.max, q.clampMin, q.default, q.val = 0.2, 4.0, True, 1.5, 1.5
    if not hasattr(C.par, 'Eqlogotam'):
        q = pg.appendFloat('Eqlogotam', label='Tamano del logo (forma Logo)')[0]
        q.min, q.max, q.clampMin, q.clampMax, q.default, q.val = 0.2, 1.0, True, True, 0.8, 0.8
    exec(open(project.folder + '/modulos/secciones.py', encoding='utf-8').read(), globals())
    secciones(C, 'EQ', [('Heq', 'EQ DE BOCINAS', ['Eqon', 'Eqmodo', 'Eqorden']),
                        ('Heqlook', 'COMO SE VE', ['Eqfondo', 'Eqint', 'Eqtinta', 'Eqdostintas']),
                        ('Heqforma', 'SEGMENTOS, PICO Y LOGO', ['Eqsegmentos', 'Eqpico', 'Eqpicocaida', 'Eqlogotam']),
                        ('Heqaudio', 'AUDIO', ['Eqganancia', 'Eqpiso', 'Eqcaida', 'Eqfuente'])])


def pico_nodos():
    tex = C.op('eq_tex')
    pk = C.op('eq_pico') or C.create(glslTOP, 'eq_pico')
    pt = C.op('eq_pico_pixel') or C.create(textDAT, 'eq_pico_pixel')
    pt.text = PICO
    fb = C.op('eq_pico_fb') or C.create(feedbackTOP, 'eq_pico_fb')
    fb.inputConnectors[0].connect(tex)
    fb.par.top = pk.path
    pk.par.pixeldat = pt.path
    pk.par.outputresolution = 'custom'
    pk.par.resolutionw, pk.par.resolutionh = tex.width, 1
    pk.par.format = 'rgba32float'
    pk.inputConnectors[0].connect(tex)
    pk.inputConnectors[1].connect(fb)
    pk.par.vec0name = 'uPico'
    pk.par.vec0valuex.expr = "parent().par.Eqpicocaida"
    pk.par.vec0valuey.expr = "1.0 / max(project.cookRate, 1)"
    x, y = tex.nodeX, tex.nodeY
    dt = C.op('eq_datos') or C.create(glslTOP, 'eq_datos')
    dp = C.op('eq_datos_pixel') or C.create(textDAT, 'eq_datos_pixel')
    dp.text = DATOS
    dt.par.pixeldat = dp.path
    dt.par.outputresolution = 'custom'
    dt.par.resolutionw, dt.par.resolutionh = 512, 513
    dt.par.format = 'rgba16float'
    dt.inputConnectors[0].connect(pk)
    # el logo lo crea slices_acabado (va despues); sin el, un logo vacio para que eq_datos compile
    # (2026-12-01: sin esto, ledfx_eq tronaba en armar.py y se saltaban los modulos que siguen)
    logo = C.op('base_logo')
    if logo is None:
        logo = C.op('eq_sin_logo') or C.create(constantTOP, 'eq_sin_logo')
        logo.par.outputresolution = 'custom'
        logo.par.resolutionw, logo.par.resolutionh = 8, 8
        logo.par.alpha = 0
        logo.nodeX, logo.nodeY = x + 400, y - 450
    dt.inputConnectors[1].connect(logo)
    pk.nodeX, pk.nodeY = x + 200, y - 150
    fb.nodeX, fb.nodeY = x, y - 150
    pt.nodeX, pt.nodeY = x + 200, y - 300
    dt.nodeX, dt.nodeY = x + 400, y - 150
    dp.nodeX, dp.nodeY = x + 400, y - 300
    return dt


def conectar(g, idx, src):
    if idx < len(g.inputConnectors):
        g.inputConnectors[idx].connect(src)
    else:
        src.outputConnectors[0].connect(g)          # agrega la siguiente entrada
    assert len(g.inputs) > idx and g.inputs[idx] == src, 'no conecte la entrada %d de %s' % (idx, g.name)


def uniforms(g, dt):
    conectar(g, 2, dt)
    g.par.vec1valuey.expr = 'float(parent().par.Eqdostintas)'
    g.par.vec1valuez.expr = 'parent().par.Eqsegmentos'
    g.par.vec1valuew.expr = 'float(parent().par.Eqpico)'
    g.par.vec3name = 'uTinta2'
    for k, (a, b) in zip('xyz', (('Colorar', 'Colorbr'), ('Colorag', 'Colorbg'), ('Colorab', 'Colorbb'))):
        getattr(g.par, 'vec3value' + k).expr = '[%s%s, %s%s, %s%s][parent().par.Eqtinta.menuIndex]' % (S, b, S, a, S, a)
    g.par.vec3valuew = 1.0
    g.par.vec4name = 'uLogo'
    g.par.vec4valuex.expr = 'parent().par.Eqlogotam'
    g.par.vec4valuey = C.op('eq_tex').width


g = C.op('eq_led')
real = C.op('eq_led_pixel')
if QUITAR:
    viejo = C.op('eq_led_pixel_antes_v2')
    if viejo is None:
        print('[!] no hay respaldo eq_led_pixel_antes_v2')
    else:
        v = C.par.Eqmodo.eval()
        real.text = viejo.text
        g.inputConnectors[2].connect(C.op('eq_tex'))
        C.par.Eqmodo.menuNames = ['brillo', 'anillo', 'nivel']; C.par.Eqmodo.menuLabels = ['Brillo', 'Anillo', 'Nivel']
        C.par.Eqmodo.val = v if v in ('brillo', 'anillo', 'nivel') else 'nivel'
        print('[ok] EQ de regreso a v1 (3 formas)')
else:
    pars()
    pk = pico_nodos()
    # 1) prueba en una copia suelta
    tp = C.op('_prueba_eq_pixel') or C.create(textDAT, '_prueba_eq_pixel')
    tp.text = FRAG
    for viejo in (C.op('_prueba_eq'),):
        if viejo is not None:
            viejo.destroy()
    gp = C.copy(g, name='_prueba_eq')
    gp.nodeY = g.nodeY - 400
    gp.par.pixeldat = tp.path
    for n, src in enumerate(g.inputs[:3]):
        conectar(gp, n, src)
    uniforms(gp, pk)
    gp.par.vec0valuex.expr = ''; gp.par.vec0valuex = 1.0
    pk.cook(force=True); C.op('eq_pico').cook(force=True); gp.cook(force=True)
    err = gp.errors() + pk.errors() + C.op('eq_pico').errors()
    print('prueba en copia:', err or 'compila sin errores')
    gp.destroy(); tp.destroy()
    if err:
        print('[X] NO se toco el eq_led real')
    else:
        if C.op('eq_led_pixel_antes_v2') is None:
            bk = C.create(textDAT, 'eq_led_pixel_antes_v2'); bk.text = real.text
            bk.nodeX, bk.nodeY = real.nodeX, real.nodeY - 150
        uniforms(g, pk)
        real.text = FRAG
        g.cook(force=True)
        lib = C.op('capa_lib')
        if lib is not None and 'EQ v2: orden' not in lib.text and lib.text.count(CAPA_VIEJO) == 1:
            lib.text = lib.text.replace(CAPA_VIEJO, CAPA_NUEVO)
        print('[ok] EQ v2 · errores eq_led:', g.errors() or 'ninguno', '· eq_pico:', pk.errors() or 'ninguno',
              '· modo', C.par.Eqmodo.eval(), '· formas', C.par.Eqmodo.menuNames, '· capa_lib variar: ok')
