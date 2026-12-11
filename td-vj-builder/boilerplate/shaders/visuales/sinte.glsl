// sinte.glsl — SINTE: instrumento de sintesis de video estilo LZX / Mainbow (modulo lzx_sinte).
// Cableado (toda senal 0..1, como 0-1 V de LZX):
//   4 GENERADORES  rampa(H/V/radial/polar/diamante/diagonal) -> osc(seno/tri/sierra/cuadrada) -> fold -> nivel
//                  A modulado (FM) por la imagen anterior (feedback), B por A, C por B, D por C. CV: LFO o graves.
//   MEZCLA         A..D en cadena con el MODO (suma / multiplica / max / XOR / diferencia / 4 cuadrantes)
//                  -> pliegue final -> escalones -> contraste
//   KEY            keyer suave o topograma (bandas) con umbral y suavidad; KEY = cuanto entra
//   COLOR          colorizer de la PALETA del show (Color1..3), tono + ciclo; COLOR = color vs luma
//   FEEDBACK       imagen anterior con zoom / giro / corrimiento de color; cantidad < 1 siempre
// Reconstruccion inspirada en LZX (Cadet / Prismatic Ray / Staircase / Topogram) y el Mainbow; no es el firmware.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_low;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel de salida (fader MASTER)
uniform float u_speed;       // S2 velocidad general (multiplica las 4 velocidades)
uniform float u_pliegue;     // S3 pliegue final (wavefolder de la mezcla)
uniform float u_tono;        // S4 cruce de paleta
uniform float u_escala;      // S5 firma: escala de las 4 frecuencias
uniform vec4  u_g1;          // generador A: frecuencia, velocidad, fold, nivel
uniform vec4  u_g2;
uniform vec4  u_g3;
uniform vec4  u_g4;
uniform vec4  u_fase;        // fase acumulada de cada generador (ciclos): CHOP fases = suma de velocidad x velocidad general x dt
uniform vec4  u_t1;          // generador A: rampa (indice), onda (indice), FM, CV (0 nada / 1 LFO / 2 graves)
uniform vec4  u_t2;
uniform vec4  u_t3;
uniform vec4  u_t4;
uniform vec4  u_mezcla;      // modo, escalones, contraste, invertir
uniform vec4  u_key;         // umbral, suavidad, bandas, cantidad (negativa = key invertido)
uniform vec4  u_col;         // ciclo, brillo, color vs luma, invertir paleta
uniform vec4  u_fb;          // cantidad, zoom, giro, corrimiento de color
out vec4 fragColor;

#define TAU 6.28318530718

// ---------- modulos (de vsynth_core.glsl) ----------
float fold(float x, float n)       { return abs(fract(x * n * 0.5) * 2. - 1.); }
float stairs(float x, float n)     { return floor(x * n) / max(n - 1., 1.); }
float mul4q(float a, float b)      { return clamp(0.5 + 2. * (a - 0.5) * (b - 0.5), 0., 1.); }
float keySoft(float x, float th, float s) { return smoothstep(th - s, th + s, x); }
float quantBits(float x, float bits) { float n = exp2(bits) - 1.; return floor(clamp(x, 0., 1.) * n + 0.5) / n; }
float bitXor(float a, float b) { int n = 15; return float((int(a * 15.) ^ int(b * 15.)) & n) / 15.; }
vec2  rot2(vec2 p, float a)        { float c = cos(a), s = sin(a); return mat2(c, -s, s, c) * p; }
float luma(vec3 c)                 { return dot(c, vec3(0.299, 0.587, 0.114)); }

float topogram(float x, float n, float s) {
    float acc = 0.0;
    for (int i = 1; i < 16; i++) { if (float(i) >= n) break; acc += keySoft(x, float(i) / n, s); }
    return acc / max(n - 1.0, 1.0);
}

float rampa(vec2 p, float tipo) {        // p centrado, x con aspecto
    int t = int(tipo + 0.5);
    if (t == 0) return p.x + 0.5;
    if (t == 1) return p.y + 0.5;
    if (t == 2) return length(p) * 1.41421;
    if (t == 3) return atan(p.y, p.x) / TAU + 0.5;
    if (t == 4) return (abs(p.x) + abs(p.y));
    return dot(p, vec2(0.70711)) + 0.5;
}

float onda(float r, float tipo) {        // r = fase (ciclos)
    int t = int(tipo + 0.5);
    if (t == 0) return 0.5 + 0.5 * sin(TAU * r);
    if (t == 1) return abs(fract(r) * 2. - 1.);
    if (t == 2) return fract(r);
    return step(0.5, fract(r));
}

float generador(vec2 p, vec4 g, vec4 t, float modula, float i, float ph) {
    float cv = 0.0;
    if (t.w > 0.5 && t.w < 1.5) cv = sin(u_time * (0.21 + 0.13 * i)) * 0.5;          // LFO lento
    if (t.w > 1.5) cv = u_low;                                                      // graves
    float f = g.x * u_escala * (1.0 + 0.6 * cv);
    if (int(t.x + 0.5) == 3) f = max(1.0, floor(f + 0.5));   // polar: ciclos enteros, sin costura
    float r = rampa(p, t.x);
    // fase acumulada, NO u_time * velocidad: con u_time en miles de segundos, mover la perilla brincaba cientos de ciclos
    float fase = r * f + ph + t.z * (modula - 0.5);
    float s = onda(fase, t.y);
    if (g.z > 0.001) s = fold(s, 1.0 + g.z * 7.0);
    return s;
}

// combina dos senales con el modo; n = nivel de la segunda (0 = neutra para ese modo)
float combina(float a, float b, float n, float modo) {
    int m = int(modo + 0.5);
    if (m == 0) return a + b * n;                                    // suma (se normaliza afuera)
    if (m == 1) return a * mix(1.0, b, n);                           // multiplica
    if (m == 2) return max(a, b * n);                                // max (NAM)
    if (m == 3) return bitXor(a, b * n);                             // XOR de 4 bits
    if (m == 4) return abs(a - b * n);                               // diferencia
    return mul4q(a, mix(1.0, b, n));                                 // 4 cuadrantes
}

vec3 paleta(float x) {                    // Color1 -> Color2 -> Color3 -> Color1
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

void main() {
    vec2 uv = vUV.st;
    float asp = u_res.x / max(u_res.y, 1.0);
    vec2 p = uv - 0.5; p.x *= asp;

    // imagen anterior (feedback) con zoom / giro alrededor del centro
    vec2 q = rot2(uv - 0.5, u_fb.z) / max(u_fb.y, 0.01) + 0.5;
    vec4 prev = texture(sTD2DInputs[0], q);
    float prevL = luma(prev.rgb);

    // ---------- 4 generadores en cadena de FM ----------
    float a = generador(p, u_g1, u_t1, prevL, 0.0, u_fase.x);
    float b = generador(p, u_g2, u_t2, a, 1.0, u_fase.y);
    float c = generador(p, u_g3, u_t3, b, 2.0, u_fase.z);
    float d = generador(p, u_g4, u_t4, c, 3.0, u_fase.w);

    // ---------- mezcla ----------
    float modo = u_mezcla.x;
    float s;
    if (int(modo + 0.5) == 0) {
        float tot = u_g1.w + u_g2.w + u_g3.w + u_g4.w;
        s = (a * u_g1.w + b * u_g2.w + c * u_g3.w + d * u_g4.w) / max(tot, 0.001);
    } else {
        int m = int(modo + 0.5);
        s = mix(m == 1 || m == 5 ? 1.0 : 0.0, a, u_g1.w);      // A contra el neutro de su modo
        s = combina(s, b, u_g2.w, modo);
        s = combina(s, c, u_g3.w, modo);
        s = combina(s, d, u_g4.w, modo);
    }
    s = clamp(s, 0., 1.);
    if (u_pliegue > 0.001) s = fold(s, 1.0 + u_pliegue * 6.0);
    if (u_mezcla.y >= 2.0) s = stairs(s, u_mezcla.y);
    s = clamp((s - 0.5) * u_mezcla.z + 0.5, 0., 1.);
    if (u_mezcla.w > 0.5) s = 1.0 - s;

    // ---------- key ----------
    float k = u_key.z >= 2.0 ? topogram(s + u_key.x - 0.5, u_key.z, u_key.y)
                             : keySoft(s, u_key.x, u_key.y);
    if (u_key.w < 0.0) k = 1.0 - k;
    s = mix(s, k, abs(u_key.w));

    // ---------- color (paleta del show) ----------
    float x = s * u_col.x + u_tono;
    if (u_col.w > 0.5) x = -x;
    vec3 col = mix(vec3(s), paleta(x) * smoothstep(0.0, 0.08, s), u_col.z) * u_col.y;

    // ---------- feedback ----------
    vec3 pr = mix(prev.rgb, prev.gbr, u_fb.w);
    col = col + pr * u_fb.x * (1.0 - clamp(luma(col) * 1.5, 0., 1.));

    fragColor = TDOutputSwizzle(vec4(clamp(col * u_intensity, 0., 1.), 1.0));
}
