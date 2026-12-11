// calibrar_ia.frag — VER PUNTOS (show > Pose > CALIBRAR): lo que ve la IA (modulo ia_pose) encima de la SALIDA, para
// calibrar en el venue. Vista tecnica, colores fijos (no es un visual): cuerpo amarillo con huesos, mano izquierda verde,
// mano derecha azul, cara magenta; cruz al centro y marco para ver escala y espejo.
// Los puntos ya traen la calibracion (mover, escala, espejo) que aplica ia_lib: si caen encima del artista, quedo.
//   sTD2DInputs[0] = la salida (color_final) · [1] pose 17x1 · [2] manos 21x2 · [3] cara 478x1  (r = u, g = v, b = confianza)
#include </project2/shader_lib/formas>

uniform vec2 uResolution;
out vec4 fragColor;

const int NH = 13;
const ivec2 CUERPO[NH] = ivec2[NH](
    ivec2(5, 6), ivec2(5, 7), ivec2(7, 9), ivec2(6, 8), ivec2(8, 10), ivec2(5, 11), ivec2(6, 12), ivec2(11, 12),
    ivec2(11, 13), ivec2(13, 15), ivec2(12, 14), ivec2(14, 16), ivec2(0, 0));
const int NM = 21;
const ivec2 MANO[NM] = ivec2[NM](
    ivec2(0, 1), ivec2(1, 2), ivec2(2, 3), ivec2(3, 4), ivec2(0, 5), ivec2(5, 6), ivec2(6, 7), ivec2(7, 8),
    ivec2(5, 9), ivec2(9, 10), ivec2(10, 11), ivec2(11, 12), ivec2(9, 13), ivec2(13, 14), ivec2(14, 15),
    ivec2(15, 16), ivec2(13, 17), ivec2(0, 17), ivec2(17, 18), ivec2(18, 19), ivec2(19, 20));

vec2 A;
float PX;

vec4 pose(int i) { return texelFetch(sTD2DInputs[1], ivec2(i, 0), 0); }
vec4 mano(int k, int i) { return texelFetch(sTD2DInputs[2], ivec2(i, k), 0); }
vec4 cara(int i) { return texelFetch(sTD2DInputs[3], ivec2(i, 0), 0); }

float trazo(float d, float g) { return 1.0 - smoothstep(g, g + PX * 1.5, d); }

void main() {
    vec2 uv = vUV.st;
    A = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    PX = 1.0 / max(uResolution.y, 1.0);
    vec2 p = uv * A;
    vec3 col = texture(sTD2DInputs[0], uv).rgb * 0.75;

    // guia: cruz al centro y marco (para ver escala y espejo)
    vec2 c = abs(uv - 0.5) * A;
    float guia = max(trazo(min(c.x, c.y), PX * 0.5) * step(max(c.x, c.y), 0.04),
                     trazo(abs(sdCaja(p - 0.5 * A, 0.5 * A - 0.01)), PX * 0.5));
    col = mix(col, vec3(1.0), guia * 0.6);

    // cuerpo
    float d = 1e9, pt = 1e9;
    for (int k = 0; k < NH - 1; k++) {
        vec4 a = pose(CUERPO[k].x), b = pose(CUERPO[k].y);
        if (a.b > 0.2 && b.b > 0.2) d = min(d, sdSegmento(p, a.xy * A, b.xy * A));
    }
    for (int i = 0; i < 17; i++)
        if (pose(i).b > 0.2) pt = min(pt, length(p - pose(i).xy * A));
    col = mix(col, vec3(1.0, 0.9, 0.1), max(trazo(d, PX * 1.5) * 0.8, trazo(pt, PX * 6.0)));

    // manos
    for (int k = 0; k < 2; k++) {
        if (mano(k, 0).b <= 0.0) continue;
        vec3 cm = (k == 0) ? vec3(0.2, 1.0, 0.3) : vec3(0.2, 0.6, 1.0);
        float dm = 1e9, pm = 1e9;
        for (int h = 0; h < NM; h++) dm = min(dm, sdSegmento(p, mano(k, MANO[h].x).xy * A, mano(k, MANO[h].y).xy * A));
        for (int i = 0; i < 21; i++) pm = min(pm, length(p - mano(k, i).xy * A));
        col = mix(col, cm, max(trazo(dm, PX), trazo(pm, PX * 3.0)));
    }

    // cara (malla, uno si uno no; solo cerca de la cara)
    if (cara(0).b > 0.0) {
        vec2 lo = min(min(cara(10).xy, cara(152).xy), min(cara(234).xy, cara(454).xy)) * A - 0.05;
        vec2 hi = max(max(cara(10).xy, cara(152).xy), max(cara(234).xy, cara(454).xy)) * A + 0.05;
        if (all(greaterThan(p, lo)) && all(lessThan(p, hi))) {
            float pc = 1e9;
            for (int i = 0; i < 468; i += 2) pc = min(pc, length(p - cara(i).xy * A));
            col = mix(col, vec3(1.0, 0.2, 1.0), trazo(pc, PX * 1.5));
        }
    }
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
