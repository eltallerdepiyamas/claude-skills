// vigilancia.frag — FX VIGILANCIA: efectos de circuito cerrado con las MANOS (21 puntos) y la CARA (478 puntos) de la IA
// (modulo ia_pose). Modo (slider 5):
//   0 VIGILANCIA: reconocimiento facial de CCTV: recuadro con esquinas, malla de puntos, linea que escanea, esqueleto
//     de las manos con su recuadro, lineas de monitor.
//   1 HILOS: cuerdas de luz entre las puntas de los dedos de una mano y la otra (vibran con el audio); con una sola
//     mano, una telarana entre sus dedos.
//   2 MASCARA: los contornos de la cara en neon (ovalo, ojos, cejas, labios, nariz), el iris brilla y, con la boca
//     abierta, salen rayos de la boca.
//   3 CENSURA: la barra negra en los ojos (girada con la linea de los ojos) y la cara pixeleada, como en la tele; con
//     la boca abierta la barra se descompone.
//   4 VENTANA: un marco con los dedos de las dos manos (pulgares e indices): adentro la camara con zoom y tenida,
//     afuera oscuro. Con una sola mano, una lupa en la punta del indice.
// Sin manos ni cara: la camara tal cual (con las lineas de monitor en modo 0).
//   sTD2DInputs[0] = la camara (retrasada lo que tarda la pose)
//   sTD2DInputs[1] = manos 21x2 (renglon 0 = izq, 1 = der): r = u, g = v, b = confianza, a = z
//   sTD2DInputs[2] = cara 478x1 (MediaPipe Face Mesh): r = u, g = v, b = confianza, a = z
#include </project2/shader_lib/formas>
#include </project2/shader_lib/ruido>

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform vec3  uColor1;       // paleta: lineas
uniform vec3  uColor2;       // paleta: segundo color (cruce con el slider 4)
uniform float uMezcla;       // 1 intensidad: brillo de todo lo dibujado
uniform float uSpeed;        // 2 velocidad: escaneo · vibracion de los hilos · pulso de la mascara
uniform float uCaos;         // 3 distorsion: interferencia del monitor · cuanto ondulan los hilos · rayos
uniform float uTono;         // 4 color: cruce entre los dos colores de la paleta
uniform float uModo;         // 5 firma: 0 vigilancia · 1 hilos · 2 mascara · 3 censura · 4 ventana
uniform float uGrosor;       // extra: grosor de las lineas
uniform float uOscuro;       // extra: oscurecer la camara
out vec4 fragColor;

vec2 A;                      // aspecto (x, 1)
float PX;                    // un pixel en unidades de alto

vec4 mano(int k, int i) { return texelFetch(sTD2DInputs[1], ivec2(i, k), 0); }
vec4 cara(int i) { return texelFetch(sTD2DInputs[2], ivec2(i, 0), 0); }
vec2 P(vec4 q) { return q.xy * A; }

// huesos de la mano (MediaPipe Hands)
const int NH = 21;
const ivec2 HUESOS[NH] = ivec2[NH](
    ivec2(0, 1), ivec2(1, 2), ivec2(2, 3), ivec2(3, 4), ivec2(0, 5), ivec2(5, 6), ivec2(6, 7), ivec2(7, 8),
    ivec2(5, 9), ivec2(9, 10), ivec2(10, 11), ivec2(11, 12), ivec2(9, 13), ivec2(13, 14), ivec2(14, 15),
    ivec2(15, 16), ivec2(13, 17), ivec2(0, 17), ivec2(17, 18), ivec2(18, 19), ivec2(19, 20));
const int PUNTAS[5] = int[5](4, 8, 12, 16, 20);

// contornos de la cara (MediaPipe Face Mesh) como lineas; -1 corta la linea
const int NC = 157;
const int CONTORNO[NC] = int[NC](
    // ovalo (cerrado)
    10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
    150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109, 10, -1,
    // ojo izquierdo del artista
    263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466, 263, -1,
    // ojo derecho
    33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246, 33, -1,
    // labios por fuera
    61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 61, -1,
    // labios por dentro
    78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191, 78, -1,
    // cejas
    276, 283, 282, 295, 285, -1, 300, 293, 334, 296, 336, -1, 46, 53, 52, 65, 55, -1, 70, 63, 105, 66, 107, -1,
    // nariz
    168, 6, 197, 195, 5, 4, 1, -1, 98, 97, 2, 326, 327, -1, -1);

float linea(float d, float g) { return 1.0 - smoothstep(g * 0.5, g * 0.5 + PX * 1.5, d); }
float brillo(float d, float g) { return exp(-d * d / (g * g * 30.0)); }

// esquinas de un recuadro (lo, hi en unidades de aspecto)
float esquinas(vec2 p, vec2 lo, vec2 hi, float g) {
    vec2 c = (lo + hi) * 0.5, h = (hi - lo) * 0.5;
    float caja = abs(sdCaja(p - c, h));
    vec2 q = abs(p - c) - h;                               // cerca de una esquina: los dos ejes cerca del borde
    float largo = min(h.x, h.y) * 0.35;
    float enEsq = step(-largo, q.x) * step(-largo, q.y);
    return linea(caja, g) * enEsq;
}

// caja de los puntos visibles de una mano (en aspecto); z < 0 si no hay mano
vec4 cajaMano(int k) {
    vec2 lo = vec2(1e9), hi = vec2(-1e9);
    if (mano(k, 0).b <= 0.0) return vec4(0.0, 0.0, -1.0, -1.0);
    for (int i = 0; i < 21; i++) { vec2 p = P(mano(k, i)); lo = min(lo, p); hi = max(hi, p); }
    return vec4(lo, hi);
}

void main() {
    vec2 uv = vUV.st;
    A = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    PX = 1.0 / max(uResolution.y, 1.0);
    vec2 p = uv * A;
    float e = clamp(uEnergy, 0.0, 1.5);
    float t = uTime * (0.3 + uSpeed * 2.0);
    int modo = int(floor(clamp(uModo, 0.0, 4.0) + 0.5));
    float g = mix(1.5, 6.0, clamp(uGrosor, 0.0, 1.0)) * PX;
    vec3 c1 = mix(uColor1, uColor2, clamp(uTono, 0.0, 1.0));
    vec3 c2 = mix(uColor2, uColor1, clamp(uTono, 0.0, 1.0));
    float m = clamp(uMezcla, 0.0, 1.5);

    // camara: en VIGILANCIA con interferencia de monitor (la distorsion la sube)
    vec2 uvc = uv;
    float caos = clamp(uCaos, 0.0, 1.0);
    if (modo == 0) {
        float banda = step(0.985 - 0.05 * caos * (0.5 + e), ruido(vec2(floor(uv.y * 90.0), floor(uTime * 12.0))));
        uvc.x += (ruido(vec2(uv.y * 40.0, uTime * 3.0)) - 0.5) * 0.004 * caos + banda * 0.02 * caos;
    }
    vec4 cam = texture(sTD2DInputs[0], uvc);
    vec3 base = cam.rgb * (1.0 - 0.8 * clamp(uOscuro, 0.0, 1.0));
    if (modo == 0)
        base *= 0.85 + 0.15 * sin(uv.y * uResolution.y * 1.5);          // lineas de monitor
    float nucleo = 0.0, halo = 0.0;
    vec3 col2 = vec3(0.0);                                  // lo que va en el segundo color

    bool hayI = mano(0, 0).b > 0.0, hayD = mano(1, 0).b > 0.0, hayC = cara(0).b > 0.0;
    float mm = clamp(m, 0.0, 1.0);

    // ---------------- CENSURA (3) ----------------
    if (modo == 3 && hayC) {
        vec2 lo = min(min(P(cara(10)), P(cara(152))), min(P(cara(234)), P(cara(454))));
        vec2 hi = max(max(P(cara(10)), P(cara(152))), max(P(cara(234)), P(cara(454))));
        vec2 cc = (lo + hi) * 0.5, rr = max((hi - lo) * vec2(0.55, 0.62), vec2(0.01));
        float alto = max(distance(P(cara(10)), P(cara(152))), 1e-3);
        float boca = clamp(distance(P(cara(13)), P(cara(14))) / alto / 0.25, 0.0, 1.0);
        float dentro = 1.0 - smoothstep(0.88, 1.0, length((p - cc) / rr));
        if (dentro > 0.0) {                                               // la cara pixeleada
            float bs = mix(0.008, 0.035, caos) * (1.0 + 0.5 * e);
            vec2 cel = vec2(bs / A.x, bs);
            vec3 pix = texture(sTD2DInputs[0], (floor(uv / cel) + 0.5) * cel).rgb;
            base = mix(base, pix * (1.0 - 0.8 * clamp(uOscuro, 0.0, 1.0)), dentro * mm);
        }
        vec2 oA = P(cara(33)), oB = P(cara(263));                          // la barra en los ojos
        vec2 ej = oB - oA;
        float L = length(ej);
        vec2 d = ej / max(L, 1e-4), n = vec2(-d.y, d.x);
        float tj = floor(uTime * (4.0 + uSpeed * 20.0));
        vec2 jit = (vec2(ruido(vec2(tj, 1.3)), ruido(vec2(tj, 7.1))) - 0.5) * alto * 0.25 * boca;
        vec2 q = p - (oA + oB) * 0.5 - jit;
        float caja = sdCaja(vec2(dot(q, d), dot(q, n)), vec2(L * 0.5 + alto * 0.2, alto * (0.07 + 0.04 * boca)));
        base = mix(base, vec3(0.0), (1.0 - smoothstep(0.0, PX * 1.5, caja)) * mm);
        nucleo = max(nucleo, linea(abs(caja), g * 0.6) * 0.5);
    }

    // ---------------- VENTANA (4) ----------------
    if (modo == 4 && (hayI || hayD)) {
        vec2 c;
        float dc;
        if (hayI && hayD) {                                               // marco con pulgares e indices
            vec2 a0 = P(mano(0, 4)), a1 = P(mano(0, 8)), b0 = P(mano(1, 4)), b1 = P(mano(1, 8));
            vec2 lo = min(min(a0, a1), min(b0, b1)), hi = max(max(a0, a1), max(b0, b1));
            c = (lo + hi) * 0.5;
            dc = sdCaja(p - c, max((hi - lo) * 0.5, vec2(0.02)));
        } else {                                                          // una mano: lupa en el indice
            int k = hayI ? 0 : 1;
            c = P(mano(k, 8));
            dc = length(p - c) - max(distance(P(mano(k, 0)), P(mano(k, 9))) * 0.9, 0.04);
        }
        float zoom = mix(1.4, 3.5, caos);
        vec3 z = texture(sTD2DInputs[0], (c + (p - c) / zoom) / A).rgb;
        z = mix(z, vec3(dot(z, vec3(0.2126, 0.7152, 0.0722))) * c1 * 1.8, 0.45);    // tenida con la paleta
        z += c1 * 0.08 * step(0.5, fract((p.y - uTime * (0.05 + uSpeed * 0.3)) * 60.0));
        float dentro = 1.0 - smoothstep(-PX, PX, dc);
        base = mix(base * mix(1.0, 0.35, mm), z, dentro * mm);
        nucleo = max(nucleo, linea(abs(dc), g));
        halo += brillo(abs(dc), g) * 0.6 * (0.6 + e);
    }

    // ---------------- CARA ----------------
    if (hayC) {
        vec2 lo = min(min(P(cara(10)), P(cara(152))), min(P(cara(234)), P(cara(454))));
        vec2 hi = max(max(P(cara(10)), P(cara(152))), max(P(cara(234)), P(cara(454))));
        vec2 mrg = (hi - lo) * 0.18;
        lo -= mrg; hi += mrg;
        float alto = max(distance(P(cara(10)), P(cara(152))), 1e-3);
        float boca = clamp(distance(P(cara(13)), P(cara(14))) / alto / 0.25, 0.0, 1.0);
        bool cerca = all(greaterThan(p, lo - 0.1)) && all(lessThan(p, hi + 0.1));
        if (modo == 0) {
            nucleo = max(nucleo, esquinas(p, lo, hi, g * 1.3));
            if (all(greaterThan(p, lo)) && all(lessThan(p, hi))) {
                float y = mix(lo.y, hi.y, fract(t * 0.5));               // linea que escanea
                halo += exp(-abs(p.y - y) / (PX * 6.0)) * 0.6;
                float puntos = 0.0;
                for (int i = 0; i < 468; i += 2) {                       // la malla (uno si, uno no)
                    float d = length(p - P(cara(i)));
                    puntos = max(puntos, 1.0 - smoothstep(g * 0.6, g * 0.6 + PX * 1.5, d));
                }
                // los puntos brillan mas cerca de la linea que escanea
                nucleo = max(nucleo, puntos * (0.35 + 0.65 * exp(-abs(p.y - y) / (alto * 0.25))));
                col2 += vec3(0.04) * c2;                                  // velo del recuadro
            }
            // "datos" al lado: barras que suben y bajan (boca, energia, ruido)
            vec2 b0 = vec2(hi.x + alto * 0.08, lo.y);
            for (int k = 0; k < 4; k++) {
                float val = (k == 0) ? boca : (k == 1) ? e : ruido(vec2(float(k) * 3.1, floor(t * 6.0)));
                vec2 bl = b0 + vec2(0.0, float(k) * alto * 0.12);
                vec2 bh = bl + vec2(alto * (0.1 + 0.4 * val), alto * 0.06);
                if (all(greaterThan(p, bl)) && all(lessThan(p, bh))) col2 += c2 * 0.9;
            }
        } else if (modo == 2 && cerca) {
            float dmin = 1e9;
            int prev = -1;
            for (int i = 0; i < NC; i++) {
                int j = CONTORNO[i];
                if (j >= 0 && prev >= 0) dmin = min(dmin, sdSegmento(p, P(cara(prev)), P(cara(j))));
                prev = j;
            }
            float pulso = 0.75 + 0.25 * sin(t * 4.0);
            nucleo = max(nucleo, linea(dmin, g) * pulso);
            halo += brillo(dmin, g) * 0.8 * (0.6 + e);
            for (int k = 0; k < 2; k++) {                                 // iris
                float d = length(p - P(cara(468 + 5 * k)));
                float r = distance(P(cara(469 + 5 * k)), P(cara(471 + 5 * k))) * 0.5 + PX;
                col2 += c2 * (1.0 - smoothstep(r * 0.7, r * 1.1, d)) * 1.5;
                halo += exp(-d * d / (r * r * 6.0)) * 0.6;
            }
        }
        if (modo == 2 && boca > 0.12) {                                   // rayos de la boca
            vec2 bc = (P(cara(13)) + P(cara(14))) * 0.5;
            vec2 dir = normalize(bc - (P(cara(33)) + P(cara(263))) * 0.5);  // de los ojos a la boca = hacia afuera
            vec2 q = p - bc;
            float a = atan(q.y, q.x) - atan(dir.y, dir.x);
            a = abs(mod(a + 3.14159, 6.28318) - 3.14159);
            float cono = 1.0 - smoothstep(0.25 + 0.5 * boca, 0.35 + 0.6 * boca, a);
            float rayos = 0.5 + 0.5 * sin(atan(q.y, q.x) * (14.0 + 20.0 * caos) + t * 6.0);
            float largo = exp(-length(q) / (alto * (0.6 + 1.5 * boca * (0.5 + e))));
            col2 += c2 * cono * rayos * largo * (boca - 0.12) * 3.0;
        }
    }

    // ---------------- MANOS ----------------
    if (modo == 0 || modo == 2) {
        for (int k = 0; k < 2; k++) {
            if (mano(k, 0).b <= 0.0) continue;
            vec4 cj = cajaMano(k);
            if (p.x < cj.x - 0.15 || p.x > cj.z + 0.15 || p.y < cj.y - 0.15 || p.y > cj.w + 0.15) continue;
            if (modo == 0) {
                float dm = 1e9;
                for (int h = 0; h < NH; h++) dm = min(dm, sdSegmento(p, P(mano(k, HUESOS[h].x)), P(mano(k, HUESOS[h].y))));
                nucleo = max(nucleo, linea(dm, g * 0.8) * 0.8);
                for (int i = 0; i < 21; i++)
                    nucleo = max(nucleo, 1.0 - smoothstep(g * 1.2, g * 1.2 + PX * 1.5, length(p - P(mano(k, i)))));
                vec2 mrg = (cj.zw - cj.xy) * 0.15 + 0.01;
                nucleo = max(nucleo, esquinas(p, cj.xy - mrg, cj.zw + mrg, g));
            } else {
                for (int f = 0; f < 5; f++) {                              // puntas que brillan
                    float d = length(p - P(mano(k, PUNTAS[f])));
                    halo += exp(-d * d / (g * g * 60.0)) * (0.8 + e);
                }
            }
        }
    }
    if (modo == 1) {
        if (hayI && hayD) {                                               // de una mano a la otra, dedo con dedo
            for (int f = 0; f < 5; f++) {
                vec2 a = P(mano(0, PUNTAS[f])), b = P(mano(1, PUNTAS[f]));
                vec2 ab = b - a;
                float L = max(length(ab), 1e-4);
                vec2 dir = ab / L, nrm = vec2(-dir.y, dir.x);
                float h = clamp(dot(p - a, dir) / L, 0.0, 1.0);
                // cuerda que vibra: modo fundamental + armonico, amplitud con el audio
                float amp = L * (0.02 + 0.12 * caos) * (0.3 + e);
                float onda = sin(3.14159 * h) * sin(t * 9.0 + float(f) * 1.7) + 0.4 * sin(6.28318 * h) * sin(t * 13.0 + float(f));
                float d = length(p - (a + dir * h * L + nrm * onda * amp));
                float lado = mix(0.0, 1.0, float(f) / 4.0);
                nucleo = max(nucleo, linea(d, g) * (1.0 - lado * 0.3));
                halo += brillo(d, g) * 0.5;
                col2 += c2 * linea(d, g * 2.5) * lado * 0.6;
            }
        } else {                                                          // una mano: telarana entre sus dedos
            int k = hayI ? 0 : 1;
            if (hayI || hayD) {
                for (int f = 0; f < 5; f++) {
                    for (int f2 = f + 1; f2 < 5; f2++) {
                        vec2 a = P(mano(k, PUNTAS[f])), b = P(mano(k, PUNTAS[f2]));
                        float wob = (ruido(vec2(float(f * 5 + f2), t * 2.0)) - 0.5) * caos * 0.02;
                        float d = sdSegmento(p, a, b + wob);
                        nucleo = max(nucleo, linea(d, g * 0.7) * 0.8);
                        halo += brillo(d, g) * 0.25;
                    }
                }
            }
        }
        for (int k = 0; k < 2; k++) {
            if (mano(k, 0).b <= 0.0) continue;
            for (int f = 0; f < 5; f++) {
                float d = length(p - P(mano(k, PUNTAS[f])));
                halo += exp(-d * d / (g * g * 40.0)) * (1.0 + e);
            }
        }
    }

    vec3 col = base + c1 * clamp(halo, 0.0, 2.0) * m + col2 * m;
    col = mix(col, mix(c1, vec3(1.0), 0.6), clamp(nucleo * m, 0.0, 1.0));
    fragColor = TDOutputSwizzle(vec4(col, cam.a));
}
