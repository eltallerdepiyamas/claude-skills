// eyesy.glsl — EYESY: instrumento de OSCILOSCOPIO (modulo lzx_eyesy). La onda del audio dibuja la imagen.
// Cableado:
//   audio crudo (TOP de una fila, sTD2DInputs[0]) -> ganancia -> ventana (cuanta onda entra) + ONDA PROPIA (seno, para
//   que viva sin audio) -> N puntos -> MODO (linea / rayos / area / barras / barras acostadas / dos paneles /
//   tres espejos / espectro en los bordes / espectro al centro / anillo / rejilla / y las familias de FIGURAS
//   (2026-12-10: rayos radiales, brazos, perimetro, lineas y figuras AL GOLPE, fila, gusano, red, cara, rebote;
//   CANTIDAD de figuras, TAMANO, FORMA, RELLENO; el golpe o el CAMBIO solo las reparte de nuevo)
//   -> color de la PALETA del show
//   (cada punto toma su lugar en la paleta y corre con el tiempo) -> fondo + reticula -> ESTELA (imagen anterior).
// Viene del proyecto EYESY del usuario (2026-07, familias scope / barras / spectrum de los modes de fabrica del EYESY
// de Critter & Guitari, re-interpretados en GLSL); aqui con la paleta del show en vez de los 8 colores del original.
uniform float u_time;
uniform vec2  u_res;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel de salida (fader MASTER)
uniform float u_speed;       // S2 velocidad (ya va dentro de u_mov)
uniform float u_amp;         // S3 amplitud de la onda
uniform float u_tono;        // S4 tono de la paleta
uniform float u_grosor;      // S5 firma: grosor del trazo (px a 1080)
uniform vec4  u_ey1;         // modo, posicion (linea base), puntos, espejo
uniform vec4  u_ey2;         // sombra, punto (bolita, px), ganancia del audio, ventana (0..1 de la onda)
uniform vec4  u_ey3;         // ciclo de paleta, fondo, color vs blanco, invertir paleta
uniform vec4  u_ey4;         // estela, zoom de la estela, giro de la estela, reticula
uniform vec4  u_ey5;         // onda propia, golpe -> grosor, -, -
uniform vec4  u_mov;         // fase acumulada (CHOP ey_mov), -, -, -
uniform vec4  u_ey6;         // FIGURAS: cantidad, tamano, cambio solo, relleno
uniform vec4  u_ey7;         // forma (0 circulo, 1 triangulo, 2 cuadro), golpes contados, -, -
out vec4 fragColor;

#include </project2/shader_lib/ruido>

#define TAU 6.28318530718
#define WAVE sTD2DInputs[0]
#define PREV sTD2DInputs[1]

vec3 paleta(float x) {
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

// la onda en u = 0..1, normalizada a +-1
float audN(float u) {
    u = clamp(u, 0.0, 1.0);
    float s = texture(WAVE, vec2(mix(0.002, 0.998, u * u_ey2.w), 0.5)).r * u_ey2.z;
    s += u_ey5.x * (0.6 * sin(u * TAU * 2.0 + u_mov.x * 2.0) + 0.4 * sin(u * TAU * 5.0 - u_mov.x * 3.1));
    return clamp(s, -1.0, 1.0);
}

float sdSeg(vec2 p, vec2 a, vec2 b) {
    vec2 pa = p - a, ba = b - a;
    return length(pa - ba * clamp(dot(pa, ba) / max(dot(ba, ba), 1e-6), 0.0, 1.0));
}

float gN;                                 // puntos de la onda (lo pone main)
float ond(float u) {                      // la onda interpolada entre sus N puntos
    float f = clamp(u, 0.0, 1.0) * (gN - 1.0);
    return mix(audN(floor(f) / (gN - 1.0)), audN(min(floor(f) + 1.0, gN - 1.0) / (gN - 1.0)), fract(f));
}
vec2 rot2(vec2 p, float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c) * p; }
float forma(vec2 q, float r, int f) {     // 0 circulo, 1 triangulo, 2 cuadro
    if (f == 1) { q.y += r * 0.25; q.x = abs(q.x); return max(q.x * 0.866025 + q.y * 0.5, -q.y) - r * 0.5; }
    if (f == 2) { vec2 d = abs(q) - vec2(r * 0.85); return max(d.x, d.y); }
    return length(q) - r;
}
float dibuja(float d, float th, float aa, float relleno) {
    return mix(1.0 - smoothstep(th, th + aa, abs(d)), 1.0 - smoothstep(0.0, aa, d), relleno);
}

// barras en una caja de tamano sz (q local): devuelve la mascara; iB = indice de la barra
float barras(vec2 q, vec2 sz, float base, float amp, float N, float th, float dotR, float aa, bool mag, out float iB) {
    float ci = floor(q.x / sz.x * N);
    float d = 1e6, dd = 1e6; iB = ci;
    for (int k = -1; k <= 1; k++) {
        float fi = clamp(ci + float(k), 0.0, N - 1.0);
        float xC = (fi + 0.5) / N * sz.x;
        float w = audN(fi / max(N - 1.0, 1.0));
        if (mag) w = abs(w);
        w *= amp;
        float e = sdSeg(q, vec2(xC, base), vec2(xC, base + w));
        if (e < d) { d = e; iB = fi; }
        dd = min(dd, length(q - vec2(xC, base + w)) - dotR);
    }
    float m = 1.0 - smoothstep(th, th + aa, d);
    if (dotR > 0.5) m = max(m, 1.0 - smoothstep(0.0, aa, dd));
    return m;
}

void main() {
    vec2 uv = vUV.st;
    vec2 p = uv * u_res;
    if (u_ey1.w > 0.5) p.x = abs(p.x * 2.0 - u_res.x);            // espejo
    float px = u_res.y / 1080.0;
    float aa = 1.5 * px;
    float th = max(u_grosor * px * (1.0 + u_kick * u_ey5.y * 2.0), 1.0);
    float N = clamp(floor(u_ey1.z + 0.5), 4.0, 100.0);
    int modo = int(u_ey1.x + 0.5);
    float pos = u_ey1.y;
    float baseY = mix(0.15, 0.85, pos) * u_res.y;
    float amp = u_amp * 0.35 * u_res.y;
    float dotR = u_ey2.y * px;
    float m = 0.0, msh = 0.0, idx = 0.0;
    gN = N;
    float K = clamp(floor(u_ey6.x + 0.5), 1.0, 32.0);            // figuras
    float tam = (0.02 + u_ey6.y * 0.1) * u_res.y;
    float rel = u_ey6.w;
    int fo = int(u_ey7.x + 0.5);
    float sd = u_ey7.y + floor(u_mov.x * u_ey6.z);               // semilla: cambia con cada golpe y sola con CAMBIO

    if (modo == 0) {                                              // linea conectada (+ sombra)
        float fi = p.x / u_res.x * (N - 1.0);
        float i0 = floor(fi), d = 1e6, ds = 1e6;
        vec2 off = vec2(-150.0) * u_ey2.x * px;
        for (int k = -2; k <= 2; k++) {
            float ia = clamp(i0 + float(k), 0.0, N - 2.0);
            vec2 a = vec2(ia / (N - 1.0) * u_res.x, baseY + audN(ia / (N - 1.0)) * amp);
            vec2 b = vec2((ia + 1.0) / (N - 1.0) * u_res.x, baseY + audN((ia + 1.0) / (N - 1.0)) * amp);
            float e = sdSeg(p, a, b);
            if (e < d) { d = e; idx = ia; }
            ds = min(ds, sdSeg(p - off, a, b));
        }
        m = 1.0 - smoothstep(th, th + aa, d);
        if (u_ey2.x > 0.01) msh = 1.0 - smoothstep(th, th + aa, ds);
    } else if (modo == 1) {                                       // rayos de un ancla a la onda
        vec2 anc = vec2(u_res.x * (0.5 + 0.42 * sin(u_mov.x * 0.8)), pos * u_res.y);
        float d = 1e6, dd = 1e6;
        for (int k = 0; k < 64; k++) {
            float fi = float(k);
            if (fi >= N) break;
            vec2 pt = vec2(fi / (N - 1.0) * u_res.x, 0.5 * u_res.y + audN(fi / (N - 1.0)) * amp * 1.15);
            float e = sdSeg(p, anc, pt);
            if (e < d) { d = e; idx = fi; }
            dd = min(dd, length(p - pt) - (dotR + th));
        }
        m = max(0.9 * (1.0 - smoothstep(th * 0.6, th * 0.6 + aa, d)), 1.0 - smoothstep(0.0, aa, dd));
    } else if (modo == 2) {                                       // area rellena bajo la curva
        float fi = p.x / u_res.x * (N - 1.0);
        float i0 = floor(fi), i1 = min(i0 + 1.0, N - 1.0);
        float wy = baseY + mix(audN(i0 / (N - 1.0)), audN(i1 / (N - 1.0)), fract(fi)) * amp;
        float lo = min(baseY, wy), hi = max(baseY, wy);
        m = 0.75 * smoothstep(lo - aa, lo + aa, p.y) * (1.0 - smoothstep(hi - aa, hi + aa, p.y));
        m = max(m, 1.0 - smoothstep(th * 0.6, th * 0.6 + aa, abs(p.y - wy)));
        idx = i0;
    } else if (modo == 3) {                                       // barras con bolita
        m = barras(p, u_res, baseY, amp, N, th, dotR, aa, false, idx);
    } else if (modo == 4) {                                       // barras acostadas
        m = barras(p.yx, u_res.yx, mix(0.15, 0.85, pos) * u_res.x, u_amp * 0.35 * u_res.x, N, th, dotR, aa, false, idx);
    } else if (modo == 5) {                                       // dos paneles
        float h = u_res.x * 0.5;
        bool der = p.x >= h;
        float b = mix(0.15, 0.85, der ? pos : 1.0 - pos) * u_res.y;
        m = barras(vec2(p.x - (der ? h : 0.0), p.y), vec2(h, u_res.y), b, amp * 0.75, N, th, dotR, aa, false, idx);
        if (der) idx += N;
    } else if (modo == 6) {                                       // tres zonas, la de en medio al reves
        float t3 = u_res.x / 3.0;
        float st = clamp(floor(p.x / t3), 0.0, 2.0);
        float lx = p.x - st * t3;
        if (st == 1.0) lx = t3 - lx;
        m = barras(vec2(lx, p.y), vec2(t3, u_res.y), baseY, amp, N, th, dotR, aa, false, idx);
    } else if (modo == 7) {                                       // espectro desde los bordes
        float pull = pos * 0.35 * u_res.y, i2;
        m = max(barras(p, u_res, pull, amp * 1.4, N, th, 0.0, aa, true, idx),
                barras(p, u_res, u_res.y - pull, -amp * 1.4, N, th, 0.0, aa, true, i2));
    } else if (modo == 8) {                                       // espectro al centro
        float i2;
        m = max(barras(p, u_res, baseY, amp * 1.3, N, th, 0.0, aa, true, idx),
                barras(p, u_res, baseY, -amp * 1.3, N, th, 0.0, aa, true, i2));
    } else if (modo == 9) {                                       // anillo
        vec2 c = p - 0.5 * u_res;
        float a = atan(c.y, c.x) / TAU + 0.5;
        float u = abs(a * 2.0 - 1.0);                             // ida y vuelta: sin costura
        float R = (0.12 + 0.3 * pos) * u_res.y + audN(u) * amp * 0.6;
        m = 1.0 - smoothstep(th, th + aa, abs(length(c) - R));
        idx = u * N;
    } else if (modo == 11 || modo == 12) {                        // radial: rayos (11) o brazos con figura (12)
        bool br = modo == 12;
        float n = br ? K : N;
        vec2 c = rot2(p - 0.5 * u_res, u_mov.x * (br ? 0.5 : 0.1));
        float k = min(floor((atan(c.y, c.x) / TAU + 0.5) * n), n - 1.0);
        float ac = (k + 0.5) / n * TAU - 3.14159265;
        vec2 dir = vec2(cos(ac), sin(ac));
        float w = abs(audN(k / max(n - 1.0, 1.0)));
        float len = (0.08 + 0.2 * pos) * u_res.y + w * amp * 1.2;
        m = 1.0 - smoothstep(th, th + aa, sdSeg(c, dir * 0.04 * u_res.y, dir * len));
        if (br) m = max(m, dibuja(forma(c - dir * len, tam * (0.5 + w), fo), th, aa, rel));
        else if (dotR > 0.5) m = max(m, 1.0 - smoothstep(0.0, aa, length(c - dir * len) - dotR));
        idx = k * N / n;
    } else if (modo == 13) {                                      // perimetro: la onda en los cuatro bordes
        float ins = (0.04 + 0.3 * pos) * u_res.y, a4 = amp * 0.35;
        float d = min(min(abs(p.y - ins - ond(p.x / u_res.x) * a4), abs(u_res.y - p.y - ins - ond(1.0 - p.x / u_res.x) * a4)),
                      min(abs(p.x - ins - ond(p.y / u_res.y) * a4), abs(u_res.x - p.x - ins - ond(1.0 - p.y / u_res.y) * a4)));
        m = 1.0 - smoothstep(th, th + aa, d);
        idx = (p.x / u_res.x + p.y / u_res.y) * 0.5 * N;
    } else if (modo == 19) {                                      // cara: la boca es la onda, los ojos el volumen
        vec2 c0 = 0.5 * u_res;
        float bw = 0.22 * u_res.x, u = (p.x - (c0.x - bw)) / (2.0 * bw);
        if (u > 0.0 && u < 1.0) m = 1.0 - smoothstep(th, th + aa, abs(p.y - (c0.y - 0.18 * u_res.y + ond(u) * amp * 0.5)));
        float pk = abs(audN(0.5));
        for (int s = -1; s <= 1; s += 2) {
            vec2 e = c0 + vec2(float(s) * 0.13 * u_res.x, (0.08 + 0.12 * pos) * u_res.y);
            float r = tam * 1.4 * (0.7 + pk);
            m = max(m, dibuja(forma(p - e, r, fo), th, aa, rel * 0.3));
            m = max(m, 1.0 - smoothstep(0.0, aa, length(p - e - 0.45 * r * vec2(sin(u_mov.x * 0.7), cos(u_mov.x * 0.9))) - 0.3 * r));
        }
        idx = u * N;
    } else if (modo >= 14) {                                      // K figuras sueltas: 14 lineas al golpe · 15 figuras al golpe ·
        vec2 off = vec2(-150.0) * u_ey2.x * px;                   // 16 fila · 17 gusano · 18 red · 20 rebote
        float asp = u_res.x / u_res.y;
        for (int i = 0; i < 32; i++) {
            float fi = float(i);
            if (fi >= K) break;
            float w = abs(audN(fi / max(K - 1.0, 1.0)));
            vec2 h = hash22(vec2(fi + 1.0, sd));
            float e, es = 1e6;
            if (modo == 14) {                                     // lineas (Forma: horizontales / verticales / las dos)
                bool vert = fo == 1 || (fo == 2 && mod(fi, 2.0) > 0.5);
                vec2 q = vert ? p.yx : p, S = vert ? u_res.yx : u_res;
                float l0 = h.y * 0.5 * S.x, l1 = l0 + (0.2 + 0.5 * hash12(vec2(fi, sd + 7.0))) * S.x;
                float gr = th * w * (1.0 + u_ey6.y * 6.0);
                e = sdSeg(q, vec2(l0, h.x * S.y), vec2(l1, h.x * S.y)) - gr;
                es = sdSeg(q - off, vec2(l0, h.x * S.y), vec2(l1, h.x * S.y)) - gr;
                e = 1.0 - smoothstep(th, th + aa, e);
            } else if (modo == 18) {                              // red: cuerdas de un circulo que la onda empuja
                float j = mod(fi + floor(K * 0.5) + 1.0, K);
                float a0 = fi / K * TAU + u_mov.x * 0.2, a1 = j / K * TAU + u_mov.x * 0.2;
                float rr = (0.22 + 0.2 * pos) * u_res.y;
                vec2 A = 0.5 * u_res + (rr + audN(fi / max(K - 1.0, 1.0)) * amp * 0.5) * vec2(cos(a0) * asp * 0.75, sin(a0));
                vec2 Bp = 0.5 * u_res + (rr + audN(j / max(K - 1.0, 1.0)) * amp * 0.5) * vec2(cos(a1) * asp * 0.75, sin(a1));
                e = 1.0 - smoothstep(th * 0.6, th * 0.6 + aa, sdSeg(p, A, Bp));
                if (dotR > 0.5) e = max(e, 1.0 - smoothstep(0.0, aa, length(p - A) - dotR));
            } else {
                vec2 c;
                float r = tam * (0.4 + 1.6 * w);
                if (modo == 15) c = h * u_res;                                                    // donde caiga, al golpe
                else if (modo == 16) c = vec2((fi + 0.5) / K * u_res.x, baseY + sin(u_mov.x * (0.6 + 0.11 * fi) + fi * 1.7) * amp);
                else if (modo == 17) {                                                            // gusano: se siguen
                    float t = u_mov.x * 0.6 - fi * 0.22;
                    c = 0.5 * u_res + vec2(sin(t * 1.3) * 0.38 * u_res.x, sin(t * 0.9 + 1.0) * (0.15 + 0.3 * pos) * u_res.y);
                    r = tam * (0.3 + 1.5 * w + 0.5 * fi / K);
                } else {                                                                          // rebote
                    vec2 hh = hash22(vec2(fi + 1.0, 3.0));
                    vec2 t = u_mov.x * (0.04 + 0.08 * hh) + hh * 7.0;
                    r = tam * (0.6 + w);
                    c = abs(fract(t) * 2.0 - 1.0) * (u_res - 2.0 * r) + r;
                }
                e = dibuja(forma(p - c, r, fo), th, aa, rel);
            }
            if (e > m) { m = e; idx = fi * N / K; }
            if (u_ey2.x > 0.01) msh = max(msh, 1.0 - smoothstep(th, th + aa, es));
        }
    } else {                                                      // rejilla de figuras
        float nx = clamp(floor(N / 4.0), 4.0, 24.0);
        float cell = u_res.x / nx;
        vec2 id = floor(p / cell);
        float ny = ceil(u_res.y / cell);
        float w = abs(audN((id.x + id.y * nx + 0.5) / (nx * ny)));
        float r = min((0.06 + w * u_amp) * cell * 0.5, cell * 0.48);
        float d = forma((fract(p / cell) - 0.5) * cell, r, fo);
        m = mix(1.0 - smoothstep(th, th + aa, abs(d)), 1.0 - smoothstep(0.0, aa, d), pos);
        idx = id.x + id.y * 3.0;
    }

    // ---------- color: cada punto toma su lugar en la paleta ----------
    float x = u_tono + idx / N * u_ey3.x + u_mov.x * 0.05;
    if (u_ey3.w > 0.5) x = -x;
    vec3 lc = mix(vec3(1.0), paleta(x), u_ey3.z);
    vec3 col = paleta(u_tono + 0.5) * u_ey3.y * 0.3;             // fondo
    if (u_ey4.w > 0.001) {                                        // reticula 12 x 8
        vec2 g = vec2(u_res.x / 12.0, u_res.y / 8.0);
        vec2 dg = min(mod(p, g), g - mod(p, g));
        float mg = 1.0 - smoothstep(px * 0.6, px * 0.6 + aa, min(dg.x, dg.y));
        col = mix(col, paleta(u_tono + 0.33), mg * u_ey4.w * 0.5);
    }
    col = mix(col, vec3(0.5 * u_ey2.x), msh);
    col = mix(col, lc, clamp(m, 0.0, 1.0));

    // ---------- estela ----------
    if (u_ey4.x > 0.001) {
        float cg = cos(u_ey4.z), sg = sin(u_ey4.z);
        vec2 q = uv - 0.5; q.x *= u_res.x / u_res.y;
        q = mat2(cg, -sg, sg, cg) * q / max(u_ey4.y, 0.01);
        q.x /= u_res.x / u_res.y;
        col = max(col, texture(PREV, q + 0.5).rgb * u_ey4.x);
    }
    fragColor = TDOutputSwizzle(vec4(clamp(col * u_intensity, 0.0, 1.0), 1.0));
}
