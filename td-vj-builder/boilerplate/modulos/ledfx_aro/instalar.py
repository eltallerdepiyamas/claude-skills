# efecto_aro.py — 2026-11-21 dia 2 (pedido: "las luces LED de la casa, algo similar, como parte de los chasers"). Efecto de
# segunda capa ARO: aro de neon en la orilla de cada bocina con un arco con cola que GIRA al tempo (vueltas por compas);
# cada bocina desfasada para que el giro pase de una a otra, como los aros de la casa. Luz que se SUMA al visual.
# Va en /project1/slices entre respira_led y mascara (orden 60). Pagina Aro. Fundido con fade_lib (Fadearo).
# v2 (mismo dia, "arma todas como un menu"): Aromodo = giro · alternado · varios arcos · kick · doble · crece con graves ·
# persecucion · dos tintas; Aroarcos (2-6) para "varios". var_par = Aromodo: la capa varia el modo al entrar.
# Se instala APAGADO (Aroon) y FUERA de la rotacion de la capa (Capaaro = off); re-correrlo no cambia Aroon ni Capaaro.
# Seguro: el shader nuevo se compila en una COPIA; solo si compila pasa al aro_led real (que puede estar al aire).
# QUITAR = True lo saca de la cadena (mascara vuelve a respira_led) y lo apaga.
QUITAR = False
C = op('/project1/slices')
H = "op('/project2/show').par"
MA = "op('/project2/audio/master_audio')"
MODOS = [('giro', 'Giro'), ('alternado', 'Alternado (pares / nones al reves)'), ('varios', 'Varios arcos'),
         ('kick', 'Kick: el aro entero en cada golpe'), ('doble', 'Doble: dos aros opuestos'),
         ('crece', 'Crece con los graves'), ('persecucion', 'Persecucion: una bocina a la vez'),
         ('dostintas', 'Dos tintas: cabeza y cola'),
         ('segmentos', 'Segmentos: aro punteado que se prende en secuencia'),
         ('marcas', 'Marcas: rayitas como reloj, una por tiempo'),
         ('trazo', 'Trazo: un segmento fino que da un paso por tiempo')]
LIMPIOS = ('segmentos', 'marcas', 'trazo')     # v3: los que entran en la rotacion (menos es mas)

FRAG = r"""// aro_led — ARO: aro de neon en la orilla de cada bocina con un arco con cola que gira al tempo (efecto_aro.py v2)
uniform vec4 uAro;     // x fundido · y fase (vueltas) · z largo del arco · w desfase entre bocinas
uniform vec4 uAro2;    // x ancho · y radio (0-1 = orilla de la bocina) · z intensidad
uniform vec4 uAro3;    // x modo · y kick · z graves · w arcos (modo varios)
uniform vec4 uTinta;
uniform vec4 uTinta2;  // la otra tinta (modo dos tintas)
out vec4 fragColor;
float anillo(float r, float R, float w) {
    return exp(-pow((r - R) / w, 2.0)) + exp(-pow((r - R) / (w * 4.0), 2.0)) * 0.35;
}
float cola(float ang, float cab, float largo, float sentido) {
    float at = sentido > 0.0 ? fract(cab - ang) : fract(ang - cab);   // cuanto queda atras de la cabeza
    return at < largo ? pow(1.0 - at / largo, 1.6) : 0.0;
}
void main() {
    vec4 src = texture(sTD2DInputs[0], vUV.st);
    vec4 m = texelFetch(sTD2DInputs[1], ivec2(gl_FragCoord.xy), 0);
    if (uAro.x < 0.001 || m.r < -0.5) { fragColor = TDOutputSwizzle(vec4(src.rgb, 1.0)); return; }
    int modo = int(uAro3.x + 0.5);
    float i = m.r, N = max(m.g, 1.0);
    vec2 p = m.ba - 0.5;
    float r = length(p) * 2.0;                                  // 0 centro · 1 orilla del slice (como la mascara)
    float w = max(uAro2.x, 0.003), R = uAro2.y;
    float ang = atan(p.y, p.x) / 6.2831853 + 0.5;
    float largo = max(uAro.z, 0.02);
    float base = 0.06;                                          // el aro apagado se alcanza a ver (neon tenue)
    float sentido = (modo == 1 && mod(i, 2.0) > 0.5) ? -1.0 : 1.0;
    float cab = fract(sentido * uAro.y + i * uAro.w);
    float c = 0.0;
    float L = 0.0;
    vec3 tinta = uTinta.rgb;
    if (modo == 2) {                                            // varios arcos repartidos
        float n = clamp(floor(uAro3.w + 0.5), 2.0, 6.0);
        for (int k = 0; k < 6; k++) {
            if (float(k) >= n) break;
            c = max(c, cola(ang, fract(cab + float(k) / n), min(largo, 0.9 / n), 1.0));
        }
        L = anillo(r, R, w) * mix(base, 1.0, c);
    } else if (modo == 4) {                                     // doble: aro de afuera y de adentro, sentidos opuestos
        float c2 = cola(ang, fract(-uAro.y + i * uAro.w + 0.5), largo, -1.0);
        c = cola(ang, cab, largo, 1.0);
        L = anillo(r, R, w) * mix(base, 1.0, c) + anillo(r, R * 0.8, w) * mix(base, 1.0, c2) * 0.8;
    } else if (modo == 6) {                                     // persecucion: una bocina a la vez trae el arco
        float act = mod(floor(uAro.y), N);
        c = abs(i - act) < 0.5 ? cola(ang, fract(uAro.y), largo, 1.0) : 0.0;
        L = anillo(r, R, w) * mix(base, 1.0, c);
    } else if (modo >= 8) {                                     // v3: formas limpias, sin aro de fondo ni halo
        float n = modo == 10 ? 8.0 : 12.0;
        float pos = fract(cab) * n;
        float head = floor(pos);
        float k = floor(ang * n), f = fract(ang * n);
        float d = mod(head - k + n, n);                         // cuantos pasos atras de la cabeza
        float wl = max(w, 0.035);                               // en la bocina fisica (~320 px) una linea mas fina no se ve
        float core = exp(-pow((r - R) / wl, 2.0));
        if (modo == 8) {                                        // SEGMENTOS: aro punteado, la cabeza y dos atras
            float hueco = smoothstep(0.12, 0.2, f) * (1.0 - smoothstep(0.8, 0.88, f));
            c = d < 0.5 ? 1.0 : (d < 1.5 ? 0.4 : (d < 2.5 ? 0.12 : 0.0));
            L = core * hueco * c;
        } else if (modo == 9) {                                 // MARCAS: rayitas radiales hacia adentro
            float raya = 1.0 - smoothstep(0.04, 0.07, abs(f - 0.5) / n * 6.2831853 * R);
            float dentro = smoothstep(R - 0.16, R - 0.13, r) * (1.0 - smoothstep(R - 0.01, R + 0.02, r));
            c = d < 0.5 ? 1.0 : (d < 1.5 ? 0.25 : 0.05);
            L = raya * dentro * c;
        } else {                                                // TRAZO: un solo segmento corto, salta por tiempo
            float hueco = smoothstep(0.1, 0.2, f) * (1.0 - smoothstep(0.8, 0.9, f));
            c = d < 0.5 ? 1.0 : 0.0;
            L = core * hueco * c;
        }
    } else {
        float lg = modo == 5 ? clamp(0.08 + 0.85 * uAro3.z, 0.05, 1.0) : largo;   // crece con los graves
        c = cola(ang, cab, lg, sentido);
        if (modo == 3) c = max(c, clamp(uAro3.y, 0.0, 1.0));    // kick: el aro entero
        L = anillo(r, R, w) * mix(base, 1.0, c);
        if (modo == 7) tinta = mix(uTinta2.rgb, uTinta.rgb, c); // dos tintas: cabeza / cola
    }
    L *= uAro2.z;
    vec3 col = min(src.rgb + tinta * L * clamp(uAro.x, 0.0, 1.0), vec3(1.0));
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
"""


def pars():
    pg = next((x for x in C.customPages if x.name == 'Aro'), None) or C.appendCustomPage('Aro')
    def f(n, lab, v, lo, hi):
        if not hasattr(C.par, n):
            p = pg.appendFloat(n, label=lab)[0]; p.default = v; p.val = v
        p = getattr(C.par, n); p.normMin, p.normMax = lo, hi
    if not hasattr(C.par, 'Aroon'):
        p = pg.appendToggle('Aroon', label='ARO (aros que giran en cada bocina)')[0]; p.default = False; p.val = False
    if not hasattr(C.par, 'Aromodo'):
        p = pg.appendMenu('Aromodo', label='Modo')[0]
        p.menuNames = [a for a, b in MODOS]; p.menuLabels = [b for a, b in MODOS]; p.default = 'giro'; p.val = 'giro'
    p = C.par.Aromodo
    if list(p.menuNames) != [a for a, b in MODOS]:
        v = p.eval()
        p.menuNames = [a for a, b in MODOS]; p.menuLabels = [b for a, b in MODOS]
        p.val = v if v in p.menuNames else 'segmentos'
    f('Arovueltas', 'Vueltas por compas', 1.0, 0.25, 4.0)
    f('Arodesfase', 'Desfase entre bocinas (0 = todas juntas)', 0.25, 0.0, 1.0)
    f('Aroarco', 'Largo del arco (fraccion de vuelta)', 0.35, 0.05, 1.0)
    f('Aroarcos', 'Arcos (modo Varios)', 3.0, 2.0, 6.0)
    f('Aroancho', 'Grosor del aro', 0.02, 0.005, 0.08)
    f('Aroradio', 'Radio (1 = orilla de la mascara)', 0.96, 0.6, 1.1)
    f('Aroint', 'Intensidad', 0.9, 0.0, 1.5)
    if not hasattr(C.par, 'Arotinta'):
        p = pg.appendMenu('Arotinta', label='Tinta')[0]
        p.menuNames = ['a', 'b', 'blanco']; p.menuLabels = ['Color A', 'Color B', 'Blanco']; p.default = 'a'; p.val = 'a'
    orden = ['Aroon', 'Aromodo', 'Arovueltas', 'Arodesfase', 'Aroarco', 'Aroarcos', 'Aroancho', 'Aroradio', 'Aroint', 'Arotinta']
    pg.sort(*(orden + [x.name for x in pg.pars if x.name not in orden]))
    pe = next(x for x in C.customPages if x.name == 'Efectos')
    if not hasattr(C.par, 'Fadearo'):
        p = pe.appendFloat('Fadearo', label='Fundido aro (lectura)')[0]; p.val = 0.0; p.readOnly = True
    pc = next((x for x in C.customPages if x.name == 'Capa'), None)
    if pc is not None and not hasattr(C.par, 'Capaaro'):
        p = pc.appendToggle('Capaaro', label='Incluir Aro')[0]; p.default = False; p.val = False


def uniforms(g):
    g.par.vec0name = 'uAro'
    g.par.vec0valuex.expr = 'parent().par.Fadearo'
    g.par.vec0valuey.expr = ("op('/project2/audio/tempo/tempo_lib').module.fase() / 4.0 * parent().par.Arovueltas "
                             "if absTime.frame >= 0 else 0")
    g.par.vec0valuez.expr = 'parent().par.Aroarco'
    g.par.vec0valuew.expr = 'parent().par.Arodesfase'
    g.par.vec1name = 'uAro2'
    g.par.vec1valuex.expr = 'parent().par.Aroancho'
    g.par.vec1valuey.expr = 'parent().par.Aroradio * parent().par.Mascaratam'
    g.par.vec1valuez.expr = 'parent().par.Aroint'
    g.par.vec2name = 'uTinta'
    g.par.vec4name = 'uTinta2'
    for i, ch in enumerate('rgb'):
        getattr(g.par, 'vec2value' + 'xyz'[i]).expr = "[%s.Colora%s, %s.Colorb%s, 0.85][parent().par.Arotinta.menuIndex]" % (H, ch, H, ch)
        getattr(g.par, 'vec4value' + 'xyz'[i]).expr = "[%s.Colorb%s, %s.Colora%s, %s.Colora%s][parent().par.Arotinta.menuIndex]" % (H, ch, H, ch, H, ch)
    g.par.vec2valuew = 1.0
    g.par.vec4valuew = 1.0
    g.par.vec3name = 'uAro3'
    g.par.vec3valuex.expr = 'parent().par.Aromodo.menuIndex'
    g.par.vec3valuey.expr = "%s['kick'] if %s is not None and %s['kick'] is not None else 0" % (MA, MA, MA)
    g.par.vec3valuez.expr = "%s['low'] if %s is not None and %s['low'] is not None else 0" % (MA, MA, MA)
    g.par.vec3valuew.expr = 'parent().par.Aroarcos'


ma, re_, ix = C.op('mascara'), C.op('respira_led'), C.op('indice')
if QUITAR:
    ma.inputConnectors[0].connect(re_)
    C.par.Aroon = False
    print('[ok] ARO fuera de la cadena')
else:
    pars()
    # 1) prueba en una copia suelta
    pt = C.op('_prueba_aro_pixel') or C.create(textDAT, '_prueba_aro_pixel')
    pt.text = FRAG
    pg_ = C.op('_prueba_aro') or C.create(glslTOP, '_prueba_aro')
    pg_.par.pixeldat = pt.path
    pg_.inputConnectors[0].connect(re_)
    pg_.inputConnectors[1].connect(ix)
    uniforms(pg_)
    pg_.par.vec0valuex.expr = ''
    pg_.par.vec0valuex = 1.0
    pg_.cook(force=True)
    err = pg_.errors()
    print('prueba en copia:', err or 'compila sin errores')
    pg_.destroy(); pt.destroy()
    if err:
        print('[X] NO se toco el aro_led real')
    else:
        # 2) al real (los uniforms nuevos primero; el texto al final)
        t = C.op('aro_led_pixel') or C.create(textDAT, 'aro_led_pixel')
        g = C.op('aro_led') or C.create(glslTOP, 'aro_led')
        g.par.pixeldat = t.path
        g.inputConnectors[0].connect(re_)
        g.inputConnectors[1].connect(ix)
        uniforms(g)
        t.text = FRAG
        g.tags.add('ledfx')
        g.store('orden', 60)
        g.store('on_par', 'Aroon')
        g.store('var_par', 'Aromodo')               # la capa varia el modo al entrar (Capavariar)
        g.nodeX, g.nodeY = re_.nodeX + 200, re_.nodeY
        t.nodeX, t.nodeY = g.nodeX, g.nodeY - 150
        g.cook(force=True)
        if ma.inputs[0] != g:
            ma.inputConnectors[0].connect(g)        # respira -> aro -> mascara
        fl = C.op('fade_lib')
        if 'Fadearo' not in fl.text:
            V = "('Fadecascada', 'Cascadaon', 'cascada_led')"
            assert fl.text.count(V) == 1
            fl.text = fl.text.replace(V, V + ", ('Fadearo', 'Aroon', 'aro_led')")
        print('[ok] ARO v2 · errores aro:', g.errors() or 'ninguno', '· mascara:', ma.errors() or 'ninguno',
              '· modo', C.par.Aromodo.eval(), '· on', C.par.Aroon.eval())
