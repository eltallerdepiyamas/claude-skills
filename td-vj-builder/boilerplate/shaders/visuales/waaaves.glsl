// waaaves.glsl — WAAAVES (modulo lzx_waaaves): el bucle de feedback. La imagen anterior regresa transformada
// (zoom, giro, vortice, desplazamiento, ondas, simetria, pixelar, sangrado), se mezcla con el delay de N cuadros,
// se colorea con la paleta del show, puede invertirse (ganancia negativa) y se multiplica por FEEDBACK (< 1).
// Encima entra la fuente (A / B mezcladas) por donde diga la key. El Nivel va FUERA del bucle (Level TOP "nivel").
// Entradas: 0 = la fuente (A / B ya mezcladas en mezcla_ab, modulos/lzx_waaaves/mezcla_ab.glsl) · 1 = vuelta anterior
// (feedback1) · 2 = vuelta de hace DELAY cuadros (eco_cache, media resolucion).
// Reconstruccion inspirada en VIDEO_WAAAVES / WAAAVE_POOL (Andrei Jay); no es su codigo.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_low;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel (lo aplica el Level TOP fuera del bucle)
uniform float u_speed;       // S2 velocidad general: escala todo lo que cambia por vuelta
uniform float u_warp;        // S3 warp (ondas)
uniform float u_tono;        // S4 tono de la paleta
uniform float u_fbcant;      // S5 feedback: cuanto regresa la vuelta anterior (tope 0.98)
uniform vec4  u_key;         // umbral, suavidad, invertir, cuanto entra la fuente
uniform vec4  u_bucle;       // zoom por vuelta, giro por vuelta, centro x, congelar
uniform vec4  u_mov;         // desplazar x, desplazar y, eco (cuanto del delay), -
uniform vec4  u_col;         // tono por vuelta, imagen / paleta, aberracion RGB, negativo
uniform vec4  u_ondas;       // fase acumulada (CHOP mov), frecuencia, vortice, invertir paleta
uniform vec4  u_sim;         // espejo (0 nada, 1 h, 2 v, 3 cuatro, 4 caleido), segmentos, pixelar, sangrado
uniform vec4  u_aud;         // graves -> zoom, agudos -> giro, golpe -> negativo, audio (todo)
out vec4 fragColor;

const float TAU = 6.28318530718;

float luma(vec3 c)          { return dot(c, vec3(0.299, 0.587, 0.114)); }
vec2  rot2(vec2 p, float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c) * p; }

vec3 paleta(float x) {
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

// simetria y pixelado sobre la coordenada con la que se lee la vuelta anterior
vec2 simetria(vec2 uv, float asp) {
    int m = int(u_sim.x + 0.5);
    vec2 p = uv - 0.5;
    p.x *= asp;
    if (m == 1) p.x = abs(p.x);
    else if (m == 2) p.y = abs(p.y);
    else if (m == 3) p = abs(p);
    else if (m == 4) {
        float n = max(floor(u_sim.y + 0.5), 2.0);
        float seg = TAU / n;
        float a = mod(atan(p.y, p.x), seg);
        a = abs(a - seg * 0.5);
        p = length(p) * vec2(cos(a), sin(a));
    }
    p.x /= asp;
    uv = p + 0.5;
    if (u_sim.z > 0.001) {
        float filas = mix(360.0, 18.0, u_sim.z);
        vec2 g = vec2(filas * asp, filas);
        uv = (floor(uv * g) + 0.5) / g;
    }
    return uv;
}

// la vuelta anterior con aberracion RGB (hacia afuera del centro) y sangrado horizontal (3 tomas)
vec3 vuelta(vec2 uv) {
    vec2 ab = (uv - 0.5) * u_col.z * 0.03;
    vec2 dx = vec2(u_sim.w * 3.0 / max(u_res.x, 1.0), 0.0);
    vec3 c = vec3(0.0);
    for (int i = -1; i <= 1; i++) {
        vec2 q = uv + dx * float(i);
        c += vec3(texture(sTD2DInputs[1], q + ab).r,
                  texture(sTD2DInputs[1], q).g,
                  texture(sTD2DInputs[1], q - ab).b);
    }
    return c / 3.0;
}

void main() {
    vec2 uv = vUV.st;
    float asp = u_res.x / max(u_res.y, 1.0);
    float s = u_speed;
    float aud = u_aud.w;

    // 1 · FUENTE (A / B ya mezcladas)
    vec3 src = texture(sTD2DInputs[0], uv).rgb;

    // 2 · BUCLE: de donde se lee la vuelta anterior
    float zoom = 1.0 + ((u_bucle.x - 1.0) + u_low * u_aud.x * aud * 0.03) * s;
    float giro = (u_bucle.y + u_high * u_aud.y * aud * 0.03) * s;
    vec2 c = vec2(0.5 + u_bucle.z, 0.5);
    vec2 p = uv - c;
    p.x *= asp;
    float r = length(p);
    p = rot2(p, giro + u_ondas.z * s * 0.06 * (1.0 - clamp(r * 1.4, 0.0, 1.0)));   // vortice: gira mas en el centro
    p /= max(zoom, 0.01);
    p.x /= asp;
    vec2 q = p + c - vec2(u_mov.x, u_mov.y) * s * 0.01;
    float f = u_ondas.y * TAU;
    q += u_warp * 0.012 * vec2(sin(q.y * f + u_ondas.x), sin(q.x * f + u_ondas.x * 1.3));
    q = simetria(q, asp);

    vec3 fb = vuelta(q);
    fb = mix(fb, texture(sTD2DInputs[2], q).rgb, u_mov.z);                          // eco: la vuelta de hace N cuadros

    // 3 · COLOR de cada vuelta: la luz de la imagen recorre la paleta (nunca hue libre)
    float L = luma(fb);
    float xp = L + u_tono + u_col.x * s * 0.05;
    if (u_ondas.w > 0.5) xp = -xp;
    vec3 pc = paleta(xp);
    pc *= L / max(luma(pc), 0.05);                    // misma luz que la vuelta: la paleta no suma energia al bucle
    fb = mix(fb, pc, u_col.y);
    // ganancia negativa, con tope 0.4: invertir del todo en cada vuelta parpadea a 15 Hz (estrobo); asi solo alterna
    // suave y se apaga en pocas vueltas
    float neg = clamp(u_col.w + u_kick * u_aud.z * aud, 0.0, 1.0) * 0.4;
    fb = mix(fb, 1.0 - fb, neg);
    fb *= min(u_fbcant, 0.98);

    // 4 · KEY: por donde entra la fuente
    float k = smoothstep(u_key.x - u_key.y - 0.001, u_key.x + u_key.y + 0.001, luma(src));
    if (u_key.z > 0.5) k = 1.0 - k;
    vec3 col = mix(fb, src, k * u_key.w);

    if (u_bucle.w > 0.5) col = texture(sTD2DInputs[1], uv).rgb;                    // congelar: la vuelta tal cual
    // los del contrato que se usan fuera (Level TOP) o no se usan: en cero para que el GLSL no avise
    col += 0.0 * (u_intensity + u_bass + u_time);

    fragColor = TDOutputSwizzle(vec4(clamp(col, 0.0, 1.0), 1.0));
}
