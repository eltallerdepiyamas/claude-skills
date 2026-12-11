// videomancer.glsl — VIDEOMANCER: una caja, once programas (idea del LZX Videomancer: 6 perillas + 5 switches que
// cambian de oficio con el programa). Junta en UN instrumento los procesadores que antes eran seis pads sueltos
// (2026-12-10, pedido del usuario: "los aleatorios se parecen" -> ahora el aleatorio tambien cambia de programa y de patron).
// Cableado:
//   FUENTE      patron propio (5 formas, tenido con la paleta) o las CAMARAS del rig (sTD2DInputs[0]) o las dos
//   PROGRAMA    0 SABATTIER  solarizado + linea Mackie            3 ELASTICA  cada linea corrida por una onda
//               1 STIC       cuadros de consola de 1979           4 ISOTHERM  camara termica: escalones + isotermas
//               2 GLORIOUS   tres tiras de color desfasadas       5 SCRAMBLE  tele codificada: lineas cortadas
//               6 V-HOLD     la barra negra rodando                7 DECAY     bits de color cortados por bloques
//               8 GRABADO    trama que sigue la luz                9 PARALLAX  la luz como profundidad
//               10 STIPPLE   posterizado pop art con puntos (6-9: ideas de la libreria comunitaria; 10: program de LZX)
//   MEZCLA      sin procesar / procesado  ->  NIVEL
// Perilla 1-6 y switch 1-5 van de 0 a 1; cada programa los escala a lo suyo (tabla en videomancer_ctl.py).
// El color sale de la PALETA del show. Reconstruccion a partir de notas (research/lzx_videomancer.md); no usa codigo de LZX.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel de salida (fader MASTER)
uniform float u_speed;       // S2 velocidad (va dentro de u_fase)
uniform float u_p1;          // S3 perilla 1: la principal de cada programa
uniform float u_tono;        // S4 tono de la paleta
uniform float u_p2;          // S5 firma: perilla 2
uniform float u_programa;    // que programa corre (0-10)
uniform float u_p3;
uniform float u_p4;
uniform float u_p5;
uniform float u_p6;
uniform float u_s1;          // switch 1: el MODO del programa (2 o 4 opciones)
uniform float u_s2;
uniform float u_s3;
uniform float u_s4;
uniform float u_s5;
uniform float u_croma;       // cuanto color: tinte o saturacion segun el programa
uniform float u_ciclo;       // vueltas de la paleta sobre la luz
uniform float u_fuente;      // 0 patron propio, 1 camaras, 2 camaras x patron
uniform float u_patron;      // forma del patron propio: 0 manchas, 1 aros y barras, 2 calor, 3 carta, 4 tiras
uniform float u_detalle;     // detalle del patron propio
uniform float u_mezcla;      // seco / procesado
uniform float u_fase;        // fase acumulada con la velocidad (CHOP fase_mov)
uniform float u_haycam;      // 1 = hay camaras en el rig
out vec4 fragColor;

#include </project2/shader_lib/ruido>

#define TAU 6.28318530718

float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

vec3 paleta(float x) {                    // Color1 -> Color2 -> Color3 -> Color1
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

// ---------------------------------------------------------------- FUENTE
vec3 tinta(float y, float x) { return mix(vec3(y), paleta(x), 0.8) * (0.25 + 0.95 * y); }
float orilla(float x) { return mix(x, smoothstep(0.38, 0.62, x), 0.65); }

vec3 semilla(vec2 uv) {
    vec2 p = (uv - 0.5) * vec2(u_res.x / u_res.y, 1.0);
    float t = u_fase * 0.2;
    float k = 0.4 + u_detalle * 1.6;
    int f = int(u_patron + 0.5);
    if (f == 1) {                         // aros y barras: verticales y circulos (se nota lo que corre de lado)
        float bar = smoothstep(0.35, 0.65, 0.5 + 0.5 * sin(TAU * uv.x * (2.0 + 6.0 * k)));
        float aro = smoothstep(0.3, 0.7, 0.5 + 0.5 * sin(TAU * length(p) * (2.0 + 3.0 * k)));
        float n = fbm(p * 2.0 + vec2(0.0, u_fase * 0.05), 3);
        float y = clamp(mix(bar, aro, 0.5 + 0.5 * sin(u_fase * 0.11)) * 0.8 + 0.25 * n, 0.0, 1.0);
        return tinta(y, u_tono + 0.4 * aro + 0.2 * n);
    }
    if (f == 2) {                         // calor: manchas suaves que se mueven
        float n = fbm(p * (0.6 + u_detalle * 2.0) + vec2(t * 0.3, -t * 0.2), 4);
        vec2 c = 0.35 * vec2(cos(t * 0.5), sin(t * 0.7));
        float bola = exp(-4.0 * dot(p - c, p - c)) + 0.7 * exp(-7.0 * dot(p + c, p + c));
        float y = clamp(0.55 * n + 0.6 * bola, 0.0, 1.0);
        return tinta(y, u_tono + 0.7 * y);
    }
    if (f == 3) {                         // carta de ajuste: barras de la paleta, un aro, una cruz y una rampa
        float kb = 3.0 + floor(u_detalle * 9.0);
        float b = floor(uv.x * kb) / kb;
        vec3 col = paleta(u_tono + b) * (0.45 + 0.55 * fract(b * 3.7 + 0.2));
        float aro = 1.0 - smoothstep(0.0, 0.012, abs(length(p) - (0.3 + 0.04 * sin(u_fase * 0.2))));
        float cruz = 1.0 - smoothstep(0.0, 0.006, min(abs(p.x), abs(p.y)));
        col = mix(col, vec3(1.0), max(aro, cruz * 0.8));
        if (uv.y < 0.22) col = vec3(fract(uv.x * 2.0 + u_fase * 0.02));
        return col;
    }
    if (f == 4) {                         // tiras: una figura distinta en rojo, verde y azul
        float n1 = fbm(p * (0.8 + k) + vec2(t * 0.3, -t * 0.2), 3);
        float n2 = fbm(p * (1.1 + k) + vec2(7.3 - t * 0.25, 2.1 + t * 0.15), 3);
        vec2 c = 0.35 * vec2(cos(t * 0.6), sin(t * 0.8));
        float r = 0.5 + 0.5 * sin(TAU * (length(p - c) * (0.8 + 1.6 * k) - t * 0.5 + n1));
        float g = 0.5 + 0.5 * sin(TAU * (p.x * 0.6 * k + p.y * 0.35 + n2 + t * 0.3));
        float b = 0.5 + 0.5 * sin(TAU * (length(p + c) * (0.6 + 1.2 * k) + t * 0.4 + n1 * 0.7 - n2 * 0.5));
        float comun = smoothstep(0.42, 0.58, 0.5 + 0.5 * sin(TAU * (length(p + c * 0.5) * (1.0 + k) - t * 0.35 + n2 * 0.6)));
        return mix(vec3(orilla(r), orilla(g), orilla(b)), vec3(comun), 0.28);
    }
    float n = fbm(p * (1.0 + k) + vec2(t * 0.3, -t * 0.2), 4);          // manchas: muchos medios tonos
    vec2 c = 0.3 * vec2(cos(t * 0.6), sin(t * 0.8));
    float a = 0.5 + 0.5 * sin(TAU * (length(p - c) * (1.0 + 2.0 * k) - t * 0.5 + n));
    float b = 0.5 + 0.5 * sin(TAU * (p.x * 0.7 * k - p.y * 0.4 + n * 0.8 + t * 0.3));
    float y = clamp(0.45 * a + 0.3 * b + 0.35 * n, 0.0, 1.0);
    return tinta(y, u_tono + n * 1.3 + 0.3 * b + t * 0.05);
}

vec3 fuente(vec2 uv) {
    int f = u_haycam < 0.5 ? 0 : int(u_fuente + 0.5);
    if (f == 0) return semilla(uv);
    vec3 c = texture(sTD2DInputs[0], uv).rgb;
    return f == 1 ? c : clamp(c * (0.5 + lum(semilla(uv))), 0.0, 1.0);
}

float luz(vec2 uv) { return lum(fuente(uv)); }

// ---------------------------------------------------------------- 0 SABATTIER
// P1 solarizado · P2 linea Mackie · P3 ancho · P4 umbral · P5 color de lo solarizado
// S1 curva S / W · S2 negativo · S3 doble · S4 metal
float sab_prox(float y) {
    return mod(u_s1, 2.0) < 0.5 ? 0.5 - abs(y - 0.5) : 2.0 * (0.25 - abs(mod(y, 0.5) - 0.25));
}

vec2 sab_solar(float y) {                 // (luz solarizada, cuanto bajo 0..1)
    if (u_s2 > 0.5) y = 1.0 - y;
    float d = sab_prox(y) * u_p1 * 2.0 * (1.0 + 0.6 * u_bass) * (u_s3 > 0.5 ? 2.0 : 1.0);
    return vec2(min(abs(y - d), 1.0), clamp(d * 2.0, 0.0, 1.0));
}

vec3 sab_color(float y, float corr) {
    vec3 c = mix(vec3(y), paleta(u_tono + u_ciclo * y + corr) * (0.25 + 0.9 * y), u_croma);
    if (u_s4 > 0.5) {
        float cr = 0.5 + 0.5 * sin(TAU * (y * 1.5 + 0.1));
        c = mix(c, mix(vec3(cr), u_color1 * cr * 1.4, 0.2), 0.8);
    }
    return c;
}

vec3 sabattier(vec2 uv) {
    vec2 px = vec2(u_res.y / u_res.x, 1.0) / 1080.0;
    float d = 2.0 + u_p3 * 10.0;
    vec2 s0 = sab_solar(luz(uv));
    float sx = sab_solar(luz(uv - vec2(d * px.x, 0.0))).x;
    float sy = sab_solar(luz(uv - vec2(0.0, d * px.y))).x;
    float grad = length(vec2(s0.x - sx, s0.x - sy)) * 14.0 / d;
    float mack = min(0.5, max(grad - u_p4, 0.0) * u_p2 * 4.0 * (1.0 + u_high));
    float y = min(1.0, s0.x + mack);
    return sab_color(y, u_p5 * s0.y * 0.5) + mack * 0.9 * mix(u_color2, vec3(1.0), 0.5);
}

// ---------------------------------------------------------------- 1 STIC
// P1 tamano del cuadro · P2 umbral · P3 paso de la pila de fondos · P4 lineas · P5 brillo
// S1 color stack / cuadros de color · S2 rejilla · S3 parpadeo (20 Hz)
vec3 P[16];
vec3 PY[16];
vec3 rgb2yuv(vec3 c) { float y = lum(c); return vec3(y, (c.b - y) * 0.564, (c.r - y) * 0.713); }

void armar_paleta() {
    vec3 a = u_color1, b = u_color2, c = u_color3, w = vec3(1.0);
    P[0] = vec3(0.0);        P[1] = a;                P[2] = b;                P[3] = c;
    P[4] = a * 0.5;          P[5] = b * 0.5;          P[6] = mix(a, b, 0.5);   P[7] = w;
    P[8] = vec3(0.5);        P[9] = mix(a, w, 0.5);   P[10] = mix(b, w, 0.5);  P[11] = mix(c, a, 0.5);
    P[12] = mix(b, c, 0.5);  P[13] = mix(c, w, 0.5);  P[14] = c * 0.5;         P[15] = vec3(0.25);
    for (int i = 0; i < 16; i++) PY[i] = rgb2yuv(P[i]);
}

int cercano(vec3 c, int desde, int hasta) {
    vec3 y = rgb2yuv(c);
    int k = desde;
    float mejor = 1e9;
    for (int i = desde; i < hasta; i++) {
        vec3 d = abs(PY[i] - y);
        float m = d.x + d.y + d.z;
        if (m < mejor) { mejor = m; k = i; }
    }
    return k;
}

vec3 stic_src(vec2 uv) {
    vec3 c = fuente(uv);
    return clamp(mix(vec3(lum(c)), c, u_croma * 2.0) * (0.3 + 1.7 * u_p5), 0.0, 1.0);
}

vec3 stic() {
    armar_paleta();
    float esc = u_res.y / 1080.0;
    float T = max(4.0, floor(16.0 * pow(10.0, u_p1) * esc));
    vec2 fc = vec2(gl_FragCoord.x, u_res.y - gl_FragCoord.y);      // origen arriba, como el barrido
    vec2 tile = floor(fc / T);
    vec2 en = fract(fc / T);
#define UV(q) vec2((q).x / u_res.x, 1.0 - (q).y / u_res.y)
    vec3 col;
    if (mod(u_s1, 2.0) < 0.5) {                                     // COLOR STACK
        vec3 centro = stic_src(UV((tile + 0.5) * T));
        vec3 celda = stic_src(UV((tile + (floor(en * 8.0) + 0.5) / 8.0) * T));
        bool dibujo = lum(celda) > u_p2 * (1.0 - 0.4 * u_bass);
        float cols = ceil(u_res.x / T);
        float paso = floor((tile.x + tile.y * cols) / max(1.0, floor(pow(32.0, u_p3))));
        int k = int(mod(paso + floor(u_fase * 0.5) + step(0.5, u_kick), 4.0));
        int base = int(clamp(u_tono, 0.0, 1.0) * 15.99);
        vec3 fondo = P[(base + k) % 16] * 0.4;
        col = dibujo ? P[cercano(centro, 1, 16)] : fondo;
        if (dibujo && u_s3 > 0.5 && mod(floor(u_time * 60.0), 3.0) < 1.0) col = fondo;
    } else {                                                        // CUADROS DE COLOR
        vec3 bloque = stic_src(UV((tile + (floor(en * 2.0) + 0.5) / 2.0) * T));
        col = lum(bloque) > u_p2 * 0.5 * (1.0 - 0.4 * u_bass) ? P[cercano(bloque, 1, 8)] : vec3(0.0);
    }
    if (u_s2 > 0.5 && (en.x * T < esc + 0.5 || en.y * T < esc + 0.5)) col *= 0.2;
    float fila = floor(fc.y / max(1.0, floor(T / 8.0)));
    return col * (1.0 - u_p4 * 0.6 * mod(fila, 2.0));
}

// ---------------------------------------------------------------- 2 GLORIOUS
// P1 desfase de las tiras · P2 contraste · P3 exposicion tira 1 · P4 exposicion tira 3 · P5 sangrado · P6 grano
// S1 tres tiras / una · S2 sombras levantadas · S3 blanco y negro · S4 destenida · S5 negativo
float glo_hd(float x) {                   // curva H&D: pie x0.5, recta, hombro x1/8
    x = clamp((x - 0.5) * (0.5 + 2.5 * u_p2) + 0.5, 0.0, 1.5);
    float y = x < 0.25 ? x * 0.5 : (x < 0.75 ? 0.125 + (x - 0.25) * 1.5 : 0.875 + (x - 0.75) * 0.125);
    y /= 0.96875;
    return u_s2 > 0.5 ? 0.07 + 0.93 * y : y;
}

vec3 glo_tintas(vec3 s) {                 // imprime las tres tiras con la paleta
    vec3 a = paleta(u_tono), b = paleta(u_tono + 1.0 / 3.0), c = paleta(u_tono + 2.0 / 3.0);
    vec3 suma = a + b + c;
    return (s.r * a + s.g * b + s.b * c) / max(max(suma.r, max(suma.g, suma.b)), 0.2);
}

vec3 glorious(vec2 uv) {
    vec2 px = vec2(u_res.y / u_res.x, 1.0) / 1080.0;
    float n = u_p1 * 24.0 * (mod(u_s1, 2.0) > 0.5 ? 0.5 : 1.0) * (1.0 + 0.8 * u_bass);
    vec2 off = vec2(n, n * 0.35 * sin(u_fase * 1.3)) * px;
    vec3 s = vec3(fuente(uv + off).r, fuente(uv).g, fuente(uv - off).b);
    float r = 2.0 * u_p3, b = 2.0 * u_p4;
    s *= vec3(r, 0.5 * (r + b), b) * (1.0 + 0.5 * u_kick);
    s = vec3(glo_hd(s.r), glo_hd(s.g), glo_hd(s.b));
    s = clamp(s + u_p5 * (s.gbr + 0.5 * s.brg) * 0.5, 0.0, 1.0);
    if (u_s4 > 0.5) s.r *= 0.5;
    float y = dot(s, vec3(0.25, 0.625, 0.125));
    s = mix(vec3(y), s, u_s3 > 0.5 ? 0.0 : u_croma * 2.0);
    if (u_s5 > 0.5) s = 1.0 - s;
    s = clamp(s, 0.0, 1.0);
    s += (hash13(vec3(gl_FragCoord.xy, floor(u_time * 24.0))) - 0.5) * u_p6 * 0.25;
    return glo_tintas(clamp(s, 0.0, 1.0));
}

// ---------------------------------------------------------------- 3 ELASTICA
// P1 frecuencia H · P2 amplitud H · P3 cross-mod · P4 frecuencia V · P5 amplitud V
// S1 onda (seno, triangulo, sierra, cuadrada) · S2 V-warp (apaga lineas) · S3 borde en negro
float ela_onda(float ph) {                // -1..1
    int o = int(u_s1 + 0.5);
    ph = fract(ph);
    if (o == 1) return abs(ph * 4.0 - 2.0) - 1.0;
    if (o == 2) return ph * 2.0 - 1.0;
    if (o == 3) return ph < 0.5 ? 1.0 : -1.0;
    return sin(TAU * ph);
}

vec3 elastica(vec2 uv) {
    float L = floor(uv.y * 540.0);
    float w = ela_onda(L * mix(0.0005, 0.05, u_p1 * u_p1) + u_fase * 0.08);
    float vv = abs(2.0 * fract(L * mix(0.0002, 0.02, u_p4) + u_fase * 0.013) - 1.0);
    float amp = u_p2 * 0.2 * mix(1.0, vv, u_p3) * (1.0 + 0.8 * u_bass);
    float sx = uv.x + w * amp;
    vec3 c;
    if (u_s3 < 0.5) c = fuente(vec2(fract(sx), uv.y));
    else c = (sx < 0.0 || sx > 1.0) ? vec3(0.0) : fuente(vec2(sx, uv.y));
    if (u_s2 > 0.5 && vv * u_p5 > 0.5) c = vec3(0.0);
    float y = lum(c), y0 = luz(uv);
    return mix(c, paleta(u_tono + u_ciclo * mix(y, y0, 0.2)) * (0.2 + 1.0 * y), u_croma);
}

// ---------------------------------------------------------------- 4 ISOTHERM
// P1 escalones · P2 isotermas · P3 ancho de la isoterma · P4 contraste · P5 brillo · P6 suavizado
// S1 mapa (caliente, blanco caliente, ciclo, negro caliente) · S2 invertir · S3 HUD
vec3 iso_mapa(float t) {
    int m = int(u_s1 + 0.5);
    if (u_s2 > 0.5) t = 1.0 - t;
    if (m == 1) return mix(vec3(0.0), mix(u_color1, vec3(1.0), 0.75), t);
    if (m == 2) return paleta(u_tono + u_ciclo * t) * (0.35 + 0.65 * t);
    if (m == 3) t = 1.0 - t;
    vec3 a = paleta(u_tono + 0.6667), b = paleta(u_tono), c = paleta(u_tono + 0.3333);
    t *= 4.0;
    if (t < 1.0) return mix(vec3(0.0), a * 0.6, t);
    if (t < 2.0) return mix(a * 0.6, b, t - 1.0);
    if (t < 3.0) return mix(b, c, t - 2.0);
    return mix(c, vec3(1.0), (t - 3.0) * 0.8);
}

vec3 isotherm(vec2 uv) {
    float dx = u_p6 * 0.02;
    float y = 0.0, wt = 0.0;
    for (int i = -3; i <= 3; i++) {
        float w = 1.0 - abs(float(i)) / 4.0;
        y += luz(uv + vec2(float(i) * dx / 3.0, 0.0)) * w; wt += w;
    }
    y /= wt;
    y = clamp((y - 0.5) * (0.5 + 2.5 * u_p4) * (1.0 + 0.5 * u_bass) + 0.5 + (u_p5 - 0.5), 0.0, 1.0);
    float N = max(floor(2.0 + 30.0 * u_p1 + 0.5), 2.0);
    float yq = min(floor(y * N), N - 1.0) / (N - 1.0);
    if (N >= 31.5) yq = y;                                          // al tope: sin escalones
    vec3 col = iso_mapa(clamp(yq, 0.0, 1.0));
    float nc = floor(16.0 * u_p2 + 0.5);
    if (nc > 0.5) {                                                 // isotermas sobre la luz continua
        float f = y * nc, aa = fwidth(f) * 1.5 + 1e-4;
        float d = abs(fract(f) - 0.5);
        float ln = 1.0 - smoothstep(u_p3 * 0.25, u_p3 * 0.25 + aa, d);
        col = mix(col, vec3(1.0) - step(0.6, lum(col)), ln * 0.85 * min(1.0 + u_high, 1.17));
    }
    if (u_s3 > 0.5) {                                               // cruz y esquinas
        vec2 p = (uv - 0.5) * u_res, a = abs(p);
        float px = u_res.y / 1080.0, g = 2.0 * px, l = 40.0 * px;
        float cruz = ((a.x < g && a.y < l && a.y > l * 0.25) || (a.y < g && a.x < l && a.x > l * 0.25)) ? 1.0 : 0.0;
        vec2 e = 0.5 * u_res - 60.0 * px - a;
        float esq = ((abs(e.x) < g && e.y > 0.0 && e.y < l) || (abs(e.y) < g && e.x > 0.0 && e.x < l)) ? 1.0 : 0.0;
        col = mix(col, vec3(1.0), max(cruz, esq));
    }
    return col;
}

// ---------------------------------------------------------------- 5 SCRAMBLE
// P1 profundidad del corte · P2 lineas por banda · P3 decodificar · P4 semilla · P5 negativo cada tantas bandas · P6 jitter
// S1 corte al azar / sierra · S2 el negativo invierte todo · S3 deriva · S4 doble corte
vec3 scramble(vec2 uv) {
    float L = floor(uv.y * 540.0 / max(floor(pow(64.0, u_p2) + 0.5), 1.0));
    float sem = floor(u_p4 * 64.0);
    float cut = mod(u_s1, 2.0) > 0.5 ? fract(L * 0.037 + u_p4) : hash12(vec2(L, sem));
    if (u_s4 > 0.5) cut += hash12(vec2(L + 91.0, sem + 7.0));
    float off = cut * u_p1 * (1.0 - u_p3);
    if (u_s3 > 0.5) off += u_fase * 0.02;
    off += (hash13(vec3(L, floor(u_time * 30.0), 1.0)) - 0.5) * u_p6 * 0.1 * (1.0 + 3.0 * u_bass);
    vec3 col = fuente(vec2(fract(uv.x + off), uv.y));
    float n = floor(7.0 * u_p5 + 0.5);
    if (n > 0.5 && mod(floor(L / exp2(n - 1.0)), 2.0) > 0.5) {
        if (u_s2 > 0.5) col = 1.0 - col;
        else col = clamp(col + (1.0 - 2.0 * lum(col)), 0.0, 1.0);
    }
    return mix(vec3(lum(col)), col, clamp(u_croma * 2.0, 0.0, 2.0));
}

// ---------------------------------------------------------------- 6 V-HOLD
// P1 posicion de la barra (al centro = imagen quieta) · P2 alto de la barra · P3 jello · P4 colapso · P5 croma atrasado · P6 nieve
// S1 tear (lineas rotas junto a la barra) · S2 estirar en vez de comprimir · S3 rodar sola (con la velocidad)
vec3 vhold(vec2 uv) {
    float roll = fract(u_p1 - 0.5 + (u_s3 > 0.5 ? u_fase * 0.05 : 0.0));
    float vis = smoothstep(0.0, 0.02, min(roll, 1.0 - roll));      // barra en el borde = fuera de cuadro
    float d = fract(roll - uv.y);                                   // que tan abajo de la barra (0 = en ella)
    float reach = 0.05 + 0.3 * u_p4;
    float k = d < reach ? (1.0 - d / reach) * vis : 0.0;
    float k2 = k * k;
    float sy = uv.y - roll + (u_s2 > 0.5 ? -1.0 : 1.0) * k2 * u_p4 * 0.25;
    float L = floor(uv.y * 270.0);
    float jx = u_p3 * 0.04 * sin(TAU * (uv.y * 2.0 + u_fase * 0.25)) * (1.0 + u_bass) * (0.3 + k * 1.5);
    if (mod(u_s1, 2.0) > 0.5) jx += (hash12(vec2(L, floor(u_time * 30.0))) - 0.5) * 0.25 * k2;
    vec2 q = vec2(fract(uv.x + jx), fract(sy));
    vec3 c = fuente(q);
    vec3 c2 = fuente(vec2(fract(q.x - u_p5 * 0.04), q.y));
    c = vec3(lum(c)) + (c2 - lum(c2)) * u_croma * 2.0;              // la luz en su lugar, el color llega tarde
    c *= 1.0 + 1.5 * k2 * u_p4;                                     // el haz se junta bajo la barra
    float bar = (1.0 - smoothstep(u_p2 * 0.12, u_p2 * 0.12 + 0.008, d)) * vis;
    c *= 1.0 - bar;
    c += (hash13(vec3(gl_FragCoord.xy, floor(u_time * 30.0))) - 0.5) * u_p6 * (0.25 + bar + k);
    return clamp(c, 0.0, 1.0);
}

// ---------------------------------------------------------------- 7 DECAY
// P1 P2 P3 mascara de bits del canal 1, 2 y 3 (0 = limpio) · P4 tamano del bloque · P5 quemar (bloques saturados) · P6 ritmo
// S1 operador (AND, XOR, OR, MULT) · S2 por lineas en vez de bloques · S3 cruzar canales
// S4 rebanar a 45 grados · S5 lineas alternas a 2 bits (ideas del circuit bending de LoFi Future: Fragmenter, AudioViz HD)
vec3 decay(vec2 uv) {
    float B = max(4.0, floor(mix(8.0, 240.0, u_p4 * u_p4) * u_res.y / 1080.0));
    vec2 fc = gl_FragCoord.xy;
    vec2 blk = u_s2 > 0.5 ? vec2(0.0, floor(fc.y / max(2.0, floor(B * 0.25)))) : floor(fc / B);
    if (u_s4 > 0.5) blk = vec2(floor((fc.x + fc.y) * 0.7071 / B), 7.0);       // rebanadas en diagonal
    float t = floor(u_fase * mix(0.2, 6.0, u_p6)) + step(0.5, u_kick);
    float h = hash13(vec3(blk, t)), h2 = hash13(vec3(blk + 17.0, t + 3.0));
    vec2 suv = uv;
    if (u_s4 > 0.5 && h2 < 0.6) suv = fract(uv + vec2(u_res.y / u_res.x, -1.0) * (h - 0.5) * 0.25);   // cada rebanada resbala
    vec3 s = clamp(fuente(suv), 0.0, 1.0);
    if (u_s3 > 0.5) s = h < 0.5 ? s.gbr : s.brg;
    ivec3 c = ivec3(s * 255.0);
    if (u_s5 > 0.5 && mod(floor(fc.y / max(1.0, floor(2.0 * u_res.y / 1080.0))), 2.0) > 0.5) c = ((c >> 6) << 6).brg;
    ivec3 m = ivec3(clamp(vec3(u_p1, u_p2, u_p3) * (1.0 + 0.5 * u_bass), 0.0, 1.0) * 255.0);
    int r = int(h * 7.99);
    m = ((m << r) | (m >> (8 - r))) & 255;                          // la mascara gira en cada bloque
    int o = int(u_s1 + 0.5);
    if (o == 1) c = c ^ m;
    else if (o == 2) c = c | m;
    else if (o == 3) c = (c * (1 + (m >> 5))) & 255;
    else c = c & (255 - m);
    vec3 col = vec3(c) / 255.0;
    if (h2 < u_p5 * 0.6) col = step(0.5, col);
    return mix(vec3(lum(col)), col, u_croma * 2.0);
}

// ---------------------------------------------------------------- 8 GRABADO
// P1 paso de la trama · P2 tinta · P3 relieve (la luz dobla las lineas) · P4 angulo · P5 contraste · P6 bordes
// S1 trama (lineas, cruzado, puntos, ondas) · S2 invertir (tinta oscura sobre papel claro)
vec3 grabado(vec2 uv) {
    vec2 px = vec2(u_res.y / u_res.x, 1.0) / 1080.0;
    float y = clamp((luz(uv) - 0.5) * (0.5 + 2.5 * u_p5) + 0.5, 0.0, 1.0);
    vec2 p = (uv - 0.5) * vec2(u_res.x / u_res.y, 1.0);
    float a = u_p4 * 3.14159265;
    mat2 Rm = mat2(cos(a), -sin(a), sin(a), cos(a));
    float fq = mix(160.0, 18.0, u_p1);
    vec2 q = Rm * p * fq;
    float aa = 3.0 * fq / u_res.y;
    int md = int(u_s1 + 0.5);
    float rel = u_p3 * 2.0 * y * (1.0 + 0.5 * u_bass);
    float w = y * (0.3 + 1.4 * u_p2);
    float ink;
    if (md == 2) {
        float rr = length(fract(q) - 0.5) * 2.0;
        ink = (1.0 - smoothstep(w - aa, w + aa, rr)) * step(0.02, w);
    } else {
        float ph = q.y + rel + (md == 3 ? 0.35 * sin(q.x * 0.6 + u_fase * 0.3) : 0.0);
        ink = (1.0 - smoothstep(w - aa, w + aa, abs(fract(ph) - 0.5) * 2.0)) * step(0.02, w);
        if (md == 1) {
            float w2 = max(y - 0.45, 0.0) * 2.0 * (0.3 + 1.4 * u_p2);
            ink = max(ink, (1.0 - smoothstep(w2 - aa, w2 + aa, abs(fract(q.x + rel) - 0.5) * 2.0)) * step(0.02, w2));
        }
    }
    float e = length(vec2(luz(uv + vec2(2.0 * px.x, 0.0)) - luz(uv - vec2(2.0 * px.x, 0.0)),
                          luz(uv + vec2(0.0, 2.0 * px.y)) - luz(uv - vec2(0.0, 2.0 * px.y))));
    ink = max(ink, u_p6 * smoothstep(0.06, 0.2, e * 3.0) * (1.0 + u_high));
    if (u_s2 > 0.5) ink = 1.0 - ink;
    vec3 tin = mix(vec3(1.0), paleta(u_tono + 0.3 * y), u_croma);
    vec3 pap = mix(vec3(0.0), paleta(u_tono + 0.5) * 0.12, u_croma);
    return mix(pap, tin, clamp(ink, 0.0, 1.0));
}

// ---------------------------------------------------------------- 9 PARALLAX
// P1 profundidad · P2 foco (la luz que no se mueve) · P3 vaiven · P4 posicion de la camara · P5 separacion de color · P6 capas
// S1 lo oscuro al frente · S2 vertical · S3 cruzar canales
float par_d(vec2 uv) {
    float d = luz(uv);
    if (mod(u_s1, 2.0) > 0.5) d = 1.0 - d;
    float nl = floor(u_p6 * 8.0 + 0.5);
    return nl > 1.5 ? min(floor(d * nl), nl - 1.0) / (nl - 1.0) : d;
}

vec3 parallax(vec2 uv) {
    float cam = (u_p4 - 0.5) * 2.0 + u_p3 * sin(u_fase * 0.35) * (1.0 + 0.5 * u_bass);
    vec2 dir = u_s2 > 0.5 ? vec2(0.0, 1.0) : vec2(1.0, 0.0);
    float k = u_p1 * 0.12 * cam;
    float s = 0.0;
    for (int i = 0; i < 5; i++) s = (par_d(uv - dir * s) - u_p2) * k;
    float sp = u_p5 * 0.02 * (0.3 + abs(cam));
    vec3 col = vec3(fuente(uv - dir * (s + sp)).r, fuente(uv - dir * s).g, fuente(uv - dir * (s - sp)).b);
    if (u_s3 > 0.5) col = col.brg;
    return mix(vec3(lum(col)), col, u_croma * 2.0);
}

// ---------------------------------------------------------------- 10 STIPPLE
// P1 tamano del punto · P2 niveles (2-8) · P3 angulo · P4 contraste · P5 contorno negro · P6 suavidad
// S1 relleno (puntos, plano, lineas) · S2 negativo
vec3 sti_nivel(float i, float n) {
    float v = i / max(n - 1.0, 1.0);
    return mix(vec3(v), paleta(u_tono + u_ciclo * v) * (0.15 + 0.95 * v), u_croma) * step(0.5, i);
}

vec3 stipple(vec2 uv) {
    vec2 px = vec2(u_res.y / u_res.x, 1.0) / 1080.0;
    float y = clamp((luz(uv) - 0.5) * (0.5 + 2.5 * u_p4) * (1.0 + 0.4 * u_bass) + 0.5, 0.0, 1.0);
    if (u_s2 > 0.5) y = 1.0 - y;
    float N = floor(2.0 + 6.0 * u_p2 + 0.5);
    float f = min(y * (N - 1.0), N - 1.001), lo = floor(f), fr = f - lo;
    float a = u_p3 * 1.5708;
    mat2 Rm = mat2(cos(a), -sin(a), sin(a), cos(a));
    vec2 g = Rm * gl_FragCoord.xy / (mix(6.0, 48.0, u_p1) * u_res.y / 1080.0);
    float sv = 0.03 + u_p6 * 0.3;
    int md = int(mod(u_s1, 3.0) + 0.5);
    float m;
    if (md == 1) m = smoothstep(0.5 - sv, 0.5 + sv, fr);
    else if (md == 2) m = 1.0 - smoothstep(fr - sv, fr + sv, abs(fract(g.y) - 0.5) * 2.0);
    else m = 1.0 - smoothstep(sqrt(fr) - sv, sqrt(fr) + sv, length(fract(g) - 0.5) / 0.707);
    vec3 col = mix(sti_nivel(lo, N), sti_nivel(lo + 1.0, N), clamp(m, 0.0, 1.0));
    float e = length(vec2(luz(uv + vec2(2.0 * px.x, 0.0)) - luz(uv - vec2(2.0 * px.x, 0.0)),
                          luz(uv + vec2(0.0, 2.0 * px.y)) - luz(uv - vec2(0.0, 2.0 * px.y))));
    return col * (1.0 - smoothstep(0.08, 0.2, e * u_p5 * 4.0));
}

void main() {
    vec2 uv = vUV.st;
    int g = int(u_programa + 0.5);
    vec3 col;
    if (g == 1) col = stic();
    else if (g == 2) col = glorious(uv);
    else if (g == 3) col = elastica(uv);
    else if (g == 4) col = isotherm(uv);
    else if (g == 5) col = scramble(uv);
    else if (g == 6) col = vhold(uv);
    else if (g == 7) col = decay(uv);
    else if (g == 8) col = grabado(uv);
    else if (g == 9) col = parallax(uv);
    else if (g == 10) col = stipple(uv);
    else col = sabattier(uv);
    col = mix(fuente(uv), col, clamp(u_mezcla, 0.0, 1.0));
    fragColor = TDOutputSwizzle(vec4(col * u_intensity, 1.0));
}
