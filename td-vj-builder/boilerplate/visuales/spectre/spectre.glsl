// spectre.glsl — SPECTRE: imagen hecha con LOGICA, sin dibujar nada (idea del EMS Spectre / Spectron de 1974: contadores
// de video, osciladores enganchados y compuertas, y un colorizador que usa las salidas logicas como bits de color).
// Cableado:
//   CONTADOR H / V   barras binarias: floor(x * 2^bits) mod 2, con corrimiento e inclinacion
//   OSCILADORES      A y B: ondas cuadradas con ancho de pulso (A sobre x o radial, B sobre y o diagonal)
//   FORMA            rombo -> circulo -> cuadro (norma p), repetida en mosaico; los graves la inflan
//   LOGICA           L1 = H op1 V · L2 = L1 op2 (A op3 B)
//   COLOR            4 bits (L1, osciladores, forma, L2) = 16 colores sacados de la PALETA del show
// Reconstruccion libre a partir de como se describe el aparato (research/panorama_sintesis_video_2026.md); no es su circuito.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel de salida (fader MASTER)
uniform float u_speed;       // S2 velocidad general (multiplica las tres fases)
uniform float u_freca;       // S3 frecuencia del oscilador A
uniform float u_tono;        // S4 tono de la paleta
uniform float u_hbits;       // S5 firma: bits del contador H (1-7)
uniform float u_vbits;
uniform float u_hinc;        // inclinacion de las barras H
uniform float u_vinc;
uniform float u_frecb;
uniform float u_pulso;       // ancho de pulso de los osciladores
uniform float u_tamano;      // tamano de la forma
uniform float u_norma;       // 0 rombo · 0.5 circulo · 1 cuadro
uniform float u_repetir;     // mosaico de la forma (1-8)
uniform float u_op1;         // H op V: 0 AND, 1 OR, 2 XOR, 3 NAND
uniform float u_op2;         // L1 op osciladores
uniform float u_op3;         // A op B
uniform float u_aradial;     // oscilador A sobre el radio
uniform float u_bdiag;       // oscilador B en diagonal
uniform float u_invh;
uniform float u_invv;
uniform float u_formaon;
uniform float u_ciclo;       // vueltas de la paleta sobre los 16 colores
uniform float u_brillo;
uniform float u_invpal;
uniform float u_fh;          // fases acumuladas (CHOP): corrimiento H, corrimiento V, deriva de los osciladores
uniform float u_fv;
uniform float u_fd;
out vec4 fragColor;

#define TAU 6.28318530718

vec3 paleta(float x) {                    // Color1 -> Color2 -> Color3 -> Color1
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

float contador(float x, float bits) { return mod(floor(fract(x) * exp2(floor(bits + 0.5))), 2.0); }

float logica(float a, float b, float o) {
    int k = int(o + 0.5);
    if (k == 1) return max(a, b);                 // OR
    if (k == 2) return abs(a - b);                // XOR
    if (k == 3) return 1.0 - a * b;               // NAND
    return a * b;                                 // AND
}

float cuadrada(float ph) { return step(fract(ph), clamp(u_pulso, 0.03, 0.97)); }

void main() {
    vec2 uv = vUV.st;
    vec2 p = (uv - 0.5) * vec2(u_res.x / u_res.y, 1.0);

    float h = contador(uv.x + u_hinc * (uv.y - 0.5) + u_fh, u_hbits);
    float v = contador(uv.y + u_vinc * (uv.x - 0.5) + u_fv, u_vbits);
    if (u_invh > 0.5) h = 1.0 - h;
    if (u_invv > 0.5) v = 1.0 - v;

    float fa = floor(u_freca + 0.5), fb = floor(u_frecb + 0.5);      // enganchados: ciclos enteros por pantalla
    float a = cuadrada((u_aradial > 0.5 ? length(p) : uv.x) * fa + u_fd);
    float b = cuadrada((u_bdiag > 0.5 ? uv.y + uv.x : uv.y) * fb - u_fd * 0.618);
    float osc = logica(a, b, u_op3);

    float n = max(1.0, floor(u_repetir + 0.5));
    vec2 q = abs(fract(p * n + 0.5) - 0.5) * 2.0;                    // 0 centro .. 1 orilla de cada mosaico
    float e = mix(1.0, 8.0, u_norma * u_norma);                      // norma p: 1 rombo, 2 circulo, alto = cuadro
    float d = pow(pow(q.x, e) + pow(q.y, e), 1.0 / e);
    float forma = u_formaon > 0.5 ? step(d, u_tamano * (1.0 + 0.6 * u_bass)) : 0.0;

    float l1 = logica(h, v, u_op1);
    float l2 = logica(l1, osc, u_op2);

    float idx = l1 + 2.0 * osc + 4.0 * forma + 8.0 * l2 + step(0.5, u_kick);     // el kick corre los colores un lugar
    idx = mod(idx, 16.0);
    if (u_invpal > 0.5) idx = 15.0 - idx;
    float luz = (l1 + osc + forma + l2) * 0.25;                       // cuantas senales estan arriba
    vec3 col = idx < 0.5 ? vec3(0.0) : paleta(u_tono + u_ciclo * idx / 16.0) * (0.3 + 0.9 * luz);
    col = mix(col, vec3(1.0), step(14.5, idx) * 0.6);                 // todo arriba: casi blanco
    fragColor = TDOutputSwizzle(vec4(col * u_brillo * u_intensity, 1.0));
}
