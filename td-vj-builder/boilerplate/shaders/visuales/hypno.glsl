// hypno.glsl — HYPNO: instrumento de dos osciladores de FORMAS con FM cruzada y feedback (modulo lzx_hypno).
// Cableado (toda senal 0..1, como 0-1 V de LZX):
//   ESPEJO / CALEIDO  dobla las coordenadas antes de todo
//   OSC A, OSC B      forma (barras / circulos / poligono / rafaga / cuadricula / espiral) -> giro acumulado ->
//                     frecuencia -> seno o borde duro -> ganancia.  FM CRUZADA: B mueve la fase de A y A la de B.
//                     HYPER: la imagen anterior (feedback) tambien mueve la fase de los dos.
//   MEZCLA            modo (suma / multiplica / diferencia / max / B recorta a A) con balance A / B
//                     -> pliegue -> escalones -> contraste -> invertir
//   COLOR             colorizer de la PALETA del show; B corre el tono (dos tintas que se persiguen)
//   FEEDBACK          imagen anterior con zoom / giro / corrimiento de color; cantidad < 1 siempre
//   HYPNO 2 (2026-12-10, ideas del manual del Hypno 2): RESTA (un oscilador le resta al otro), KEY del feedback
//                     (solo regresan las luces, o la imagen anterior TAPA a la nueva donde es clara) y la forma
//                     CAMARAS (la luz de las camaras del rig, sTD2DInputs[0], entra como un oscilador mas)
// Reconstruccion inspirada en el Hypno de Sleepy Circuits (dos osciladores de formas + feedback); no es su firmware.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_low;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel de salida (fader MASTER)
uniform float u_speed;       // S2 velocidad general (ya va dentro de u_mov: giros y deriva acumulados)
uniform float u_fold;        // S3 pliegue de la mezcla (wavefolder)
uniform float u_tono;        // S4 tono de la paleta
uniform float u_escala;      // S5 firma: escala de las dos frecuencias
uniform vec4  u_a;           // OSC A: forma (indice), frecuencia, ganancia, borde duro
uniform vec4  u_b;           // OSC B: lo mismo
uniform vec4  u_mod;         // FM B -> A, FM A -> B, lados (poligono / rafaga / brazos), hyper
uniform vec4  u_mez;         // modo, balance A / B, contraste, invertir
uniform vec4  u_col;         // tono de B, ciclo, color vs luma, invertir paleta
uniform vec4  u_fb;          // cantidad, zoom, giro, corrimiento de color
uniform vec4  u_sim;         // espejo (0 nada, 1 h, 2 v, 3 cuatro, 4 caleido), segmentos, escalones, brillo
uniform vec4  u_aud;         // graves -> frecuencia, agudos -> giro, golpe -> destello, audio (todo)
uniform vec4  u_mov;         // acumulados (CHOP hyp_mov, radianes): giro A, giro B, deriva, -
uniform vec4  u_h2;          // A resta, B resta, key del feedback (0 nada, 1 luces, 2 tapa), umbral del key
out vec4 fragColor;

#define TAU 6.28318530718
#define PI  3.14159265359

float fold(float x, float n)   { return abs(fract(x * n * 0.5) * 2. - 1.); }
float stairs(float x, float n) { return floor(x * n) / max(n - 1., 1.); }
vec2  rot2(vec2 p, float a)    { float c = cos(a), s = sin(a); return mat2(c, -s, s, c) * p; }
float luma(vec3 c)             { return dot(c, vec3(0.299, 0.587, 0.114)); }

vec3 paleta(float x) {                    // Color1 -> Color2 -> Color3 -> Color1
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

// un oscilador de formas: devuelve 0..1.  fm = corrimiento de fase (ciclos)
float osc(vec2 p, vec4 o, float giro, float fm, float lados, float deriva) {
    int forma = int(o.x + 0.5);
    float f = o.y * u_escala * (1.0 + u_low * u_aud.x * u_aud.w);
    vec2 q = rot2(p, giro);
    float n = max(3.0, floor(lados + 0.5));
    float fase;
    float s;
    if (forma == 0) {                                   // barras
        fase = q.y * f;
    } else if (forma == 1) {                            // circulos
        fase = length(q) * f;
    } else if (forma == 2) {                            // poligono de n lados
        float a = atan(q.y, q.x);
        fase = length(q) * cos(mod(a, TAU / n) - PI / n) / cos(PI / n) * f;
    } else if (forma == 3) {                            // rafaga: rayos (ciclos enteros, sin costura)
        fase = atan(q.y, q.x) / TAU * max(1.0, floor(f + 0.5));
    } else if (forma == 4) {                            // cuadricula
        float g = sin(TAU * (q.x * f + fm + deriva)) * sin(TAU * (q.y * f + fm));
        s = 0.5 + 0.5 * g;
        if (o.w > 0.5) { float w = max(fwidth(g), 0.002); s = smoothstep(-w, w, g); }
        return s;
    } else if (forma == 6) {                            // camaras: su luz es la senal; frecuencia = zoom, la FM la mueve
        vec2 c = q * (f / 4.0);
        c.x /= u_res.x / max(u_res.y, 1.0);
        c += 0.5 + vec2(fm * 0.15 + deriva * 0.25, fm * 0.15);
        s = luma(texture(sTD2DInputs[0], 1.0 - abs(1.0 - mod(c, 2.0))).rgb);       // se repite en espejo
        return o.w > 0.5 ? smoothstep(0.45, 0.55, s) : s;
    } else {                                            // espiral: brazos enteros
        fase = length(q) * f + atan(q.y, q.x) / TAU * max(1.0, floor(n / 3.0 + 0.5));
    }
    fase += fm + deriva;
    float g = sin(TAU * fase);
    s = 0.5 + 0.5 * g;
    if (o.w > 0.5) { float w = max(fwidth(fase) * TAU, 0.002); s = smoothstep(-w, w, g); }
    return s;
}

void main() {
    vec2 uv = vUV.st;
    float asp = u_res.x / max(u_res.y, 1.0);
    vec2 p = uv - 0.5; p.x *= asp;
    float aud = u_aud.w;

    // ---------- espejo / caleidoscopio ----------
    int esp = int(u_sim.x + 0.5);
    if (esp == 1 || esp == 3) p.x = abs(p.x);
    if (esp == 2 || esp == 3) p.y = abs(p.y);
    if (esp == 4) {
        float seg = TAU / max(2.0, floor(u_sim.y + 0.5));
        float a = abs(mod(atan(p.y, p.x), seg) - seg * 0.5);
        p = length(p) * vec2(cos(a), sin(a));
    }

    // ---------- imagen anterior (feedback) con zoom / giro alrededor del centro ----------
    vec2 qf = rot2(uv - 0.5, u_fb.z) / max(u_fb.y, 0.01) + 0.5;
    vec4 prev = texture(sTD2DInputs[1], qf);
    float prevL = luma(prev.rgb);
    float hyper = u_mod.w * (prevL - 0.5) * 2.0;

    // ---------- dos osciladores con FM cruzada ----------
    float giroA = u_mov.x + u_high * u_aud.y * aud * 0.6;
    float giroB = u_mov.y - u_high * u_aud.y * aud * 0.6;
    float der = u_mov.z / TAU;
    float b0 = osc(p, u_b, giroB, hyper, u_mod.z, -der);
    float a  = osc(p, u_a, giroA, u_mod.x * (b0 - 0.5) + hyper, u_mod.z, der);
    float b  = osc(p, u_b, giroB, u_mod.y * (a - 0.5) + hyper, u_mod.z, -der);

    // ---------- mezcla ----------
    float wa = u_a.z * clamp((1.0 - u_mez.y) * 2.0, 0., 1.);
    float wb = u_b.z * clamp(u_mez.y * 2.0, 0., 1.);
    int modo = int(u_mez.x + 0.5);
    if (u_h2.x > 0.5) wa = -wa;                          // RESTA: en suma le quita al otro; en los demas modos entra invertido
    if (u_h2.y > 0.5) wb = -wb;
    if (modo != 0) {
        if (wa < 0.0) { a = 1.0 - a; wa = -wa; }
        if (wb < 0.0) { b = 1.0 - b; wb = -wb; }
    }
    float s;
    if (modo == 0)      s = (a * wa + b * wb) / max(1.0, max(wa, 0.0) + max(wb, 0.0));
    else if (modo == 1) s = mix(1.0, a, wa) * mix(1.0, b, wb) * clamp(wa + wb, 0., 1.);
    else if (modo == 2) s = abs(a * wa - b * wb);
    else if (modo == 3) s = max(a * wa, b * wb);
    else                s = a * wa * mix(1.0, smoothstep(0.42, 0.58, b), wb);     // B recorta a A
    s = clamp(s, 0., 1.);
    if (u_fold > 0.001) s = fold(s, 1.0 + u_fold * 6.0);
    if (u_sim.z >= 2.0) s = stairs(s, floor(u_sim.z));
    s = clamp((s - 0.5) * u_mez.z + 0.5, 0., 1.);
    if (u_mez.w > 0.5) s = 1.0 - s;

    // ---------- color (paleta del show): B corre el tono ----------
    float x = s * u_col.y + u_tono + u_col.x * b;
    if (u_col.w > 0.5) x = -x;
    vec3 col = mix(vec3(s), paleta(x) * smoothstep(0.0, 0.08, s), u_col.z) * u_sim.w;
    col *= 1.0 + u_kick * u_aud.z * aud;

    // ---------- feedback ----------
    vec3 pr = mix(prev.rgb, prev.gbr, u_fb.w);
    int km = int(u_h2.z + 0.5);
    float key = smoothstep(u_h2.w - 0.08, u_h2.w + 0.08, prevL);
    if (km == 2) col = mix(col, pr * 0.93, key * u_fb.x);                           // la anterior tapa a la nueva (y se va apagando)
    else col = col + pr * u_fb.x * (km == 1 ? key : 1.0) * (1.0 - clamp(luma(col) * 1.5, 0., 1.));

    fragColor = TDOutputSwizzle(vec4(clamp(col * u_intensity, 0., 1.), 1.0));
}
