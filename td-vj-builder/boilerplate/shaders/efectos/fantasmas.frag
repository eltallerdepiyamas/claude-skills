// fantasmas.frag — FX FANTASMAS (feedback, 2026-12-01): el cuerpo del artista deja una estela de video que se
// desvanece, flota y se tuerce, tenida con la paleta. Solo el CUERPO entra al loop (silueta de la pose de la IA,
// ia_pose): el fondo queda quieto y el artista de ahora siempre encima. Sin pose: la camara tal cual.
// El loop lo hace fantasmas_estela.frag (Feedback TOP 'fb' de la base); aqui solo se compone.
//   sTD2DInputs[0] = la camara de ahora (retrasada lo que tarda la pose) · [1] pose 17x1 · [2] la estela (rgba)
#include </project2/shader_lib/formas>

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float uMezcla;       // 1 intensidad: que tan visible es la estela
uniform float uGrosor;       // extra: grosor de la silueta (el artista de ahora encima)
uniform float uOscuro;       // extra: oscurecer el fondo
out vec4 fragColor;

const int NH = 13;
const ivec2 HUESOS[NH] = ivec2[NH](
    ivec2(0, 0), ivec2(5, 6), ivec2(5, 7), ivec2(7, 9), ivec2(6, 8), ivec2(8, 10), ivec2(5, 11),
    ivec2(6, 12), ivec2(11, 12), ivec2(11, 13), ivec2(13, 15), ivec2(12, 14), ivec2(14, 16));

vec2 a;

vec3 pt(int i) { return texelFetch(sTD2DInputs[1], ivec2(i, 0), 0).rgb; }

float cuerpo(vec2 uv) {
    vec2 p = uv * a;
    float r = mix(0.02, 0.07, clamp(uGrosor, 0.0, 1.0));
    float d = 1e9;
    for (int k = 0; k < NH; k++) {
        vec3 A = pt(HUESOS[k].x), B = pt(HUESOS[k].y);
        if (A.z < 0.25 || B.z < 0.25) continue;
        d = min(d, sdSegmento(p, A.xy * a, B.xy * a) - ((k == 0) ? r * 1.8 : r));
    }
    return 1.0 - smoothstep(-0.01, 0.02, d);
}

void main() {
    vec2 uv = vUV.st;
    a = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    vec4 ahora = texture(sTD2DInputs[0], uv);
    vec4 est = texture(sTD2DInputs[2], uv);
    float mAhora = cuerpo(uv);
    float vis = clamp(uMezcla, 0.0, 1.5) * (1.0 + 0.3 * clamp(uEnergy, 0.0, 1.0));
    // fondo (mas oscuro donde no esta el artista) + estela encima (sumada: brilla como feedback) + el artista de ahora
    vec3 col = ahora.rgb * (1.0 - 0.7 * clamp(uOscuro, 0.0, 1.0));
    // la estela se desvanece por dentro (premultiplicada): se compensa x1.8 para que brille como un feedback
    col = mix(col, col * (1.0 - est.a * 0.7) + est.rgb * 1.8, clamp(vis, 0.0, 1.0)) + est.rgb * 1.8 * max(vis - 1.0, 0.0);
    col = mix(col, ahora.rgb, mAhora);
    fragColor = TDOutputSwizzle(vec4(col, ahora.a));
}
