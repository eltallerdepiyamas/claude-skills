// fantasmas_estela.frag — el LOOP DE FEEDBACK de FANTASMAS (Feedback TOP 'fb' -> este -> 'fb'), 2026-12-01.
// Cada cuadro: lo de antes se desvanece, flota y se tuerce (Caos), y encima se vuelve a meter el CUERPO del artista
// (silueta de la pose de la IA, ia_pose) con los colores de la camara cruzados con la paleta. Con Estrobo el cuerpo
// entra cada N cuadros: copias separadas en lugar de una estela continua. Lo que envejece se va al color 2.
//   sTD2DInputs[0] = la camara (retrasada lo que tarda la pose) · [1] pose 17x1 · [2] el cuadro anterior (fb)
// Salida rgba16float: rgb = la estela (premultiplicada), a = cuanto hay.
#include </project2/shader_lib/formas>
#include </project2/shader_lib/ruido>
#include </project2/shader_lib/color>

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float uCuadro;       // absTime.frame (para el estrobo)
uniform vec3  uColor1;       // paleta: lo recien entrado
uniform vec3  uColor2;       // paleta: lo viejo
uniform float uEstrobo;      // 2 velocidad: 0 estela continua · 1 una copia cada 12 cuadros
uniform float uCaos;         // 3 distorsion: deriva, zoom, giro y ruido del feedback
uniform float uTono;         // 4 color: 0 colores de la camara · 1 la paleta
uniform float uLargo;        // 5 firma: cuanto dura la estela
uniform float uGrosor;       // extra: grosor de la silueta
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
    return 1.0 - smoothstep(-0.01, 0.03, d);
}

// centro del cuerpo (hombros y caderas que se vean); sin pose, el centro de la pantalla
vec2 centro() {
    vec2 s = vec2(0.0);
    float n = 0.0;
    for (int i = 5; i <= 12; i++) {
        if (i > 6 && i < 11) continue;
        vec3 q = pt(i);
        if (q.z >= 0.25) { s += q.xy; n += 1.0; }
    }
    return n > 0.0 ? s / n : vec2(0.5);
}

void main() {
    vec2 uv = vUV.st;
    a = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    float caos = clamp(uCaos, 0.0, 1.0);
    float e = clamp(uEnergy, 0.0, 1.0);

    // 1 · lo de antes: zoom hacia afuera desde el cuerpo, giro leve, sube como humo y se tuerce con ruido
    vec2 c = centro();
    vec2 q = (uv - c) * a;
    q = rot(0.012 * caos * sin(uTime * 0.3)) * q;
    q *= 1.0 - (0.004 + 0.018 * caos) * (1.0 + e);
    vec2 uvAntes = c + q / a;
    uvAntes.y -= 0.0015 + 0.004 * caos;
    vec2 n = vec2(ruido(uv * 4.0 + uTime * 0.4), ruido(uv * 4.0 - uTime * 0.37 + 7.3)) - 0.5;
    uvAntes += n * 0.012 * caos;
    vec4 antes = texture(sTD2DInputs[2], uvAntes);
    if (any(lessThan(uvAntes, vec2(0.0))) || any(greaterThan(uvAntes, vec2(1.0)))) antes = vec4(0.0);

    // se desvanece; lo viejo se corre al color 2 de la paleta
    float dura = mix(0.86, 0.985, clamp(uLargo, 0.0, 1.0));
    antes *= dura;
    vec3 viejo = uColor2 * luma(antes.rgb) * 1.4;
    antes.rgb = mix(antes.rgb, viejo, 0.06 * clamp(uTono, 0.0, 1.0));

    // 2 · el cuerpo de ahora entra al loop (cada cuadro, o cada N con Estrobo)
    float cada = floor(mix(1.0, 12.0, clamp(uEstrobo, 0.0, 1.0)) + 0.5);
    float toca = (mod(uCuadro, cada) < 0.5) ? 1.0 : 0.0;
    float m = cuerpo(uv) * toca;
    vec3 cam = texture(sTD2DInputs[0], uv).rgb;
    vec3 tinta = uColor1 * (0.35 + 1.3 * luma(cam));
    vec3 nuevo = mix(cam, tinta, clamp(uTono, 0.0, 1.0)) * (0.55 + 0.45 * e);
    float k = m * mix(0.35, 1.0, step(1.5, cada));    // continuo: entra suave (si no, se queda pegado); estrobo: completo
    vec4 sal = mix(antes, vec4(nuevo, 1.0), k);
    fragColor = vec4(min(sal.rgb, vec3(4.0)), clamp(sal.a, 0.0, 1.0));
}
