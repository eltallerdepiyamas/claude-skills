// estela_cuerpo.glsl — ESTELA DEL CUERPO: el artista PINTA CON LUZ. Sus manos (y pies, o todo el cuerpo) dejan
// trazos en los colores de la paleta que se quedan como estela y se mueven en remolinos. Usa la POSE de la IA
// (modulo ia_pose, Issue #11). Sin pose: la estela se apaga sola y queda un fondo suave de la paleta (nunca negro).
//   sTD2DInputs[0] = puntos de la pose (/project2/ia_pose/out1: 17x1, r = u, g = v, b = confianza)
//   sTD2DInputs[1] = el cuadro anterior (feedback de la base)
#include </project2/shader_lib/ruido>
#include </project2/shader_lib/formas>

uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;        // Energy (pagina Audio)
uniform vec3  u_color1;      // paleta: trazo A
uniform vec3  u_color2;      // paleta: trazo B
uniform vec3  u_color3;      // paleta: fondo
uniform float u_intensity;   // 1 intensidad: brillo de los trazos
uniform float u_speed;       // 2 velocidad: que tan rapido se mueven los remolinos
uniform float u_remolino;    // 3 distorsion: cuanto arrastran los remolinos la estela
uniform float u_tono;        // 4 color: cruce entre los dos colores de la paleta
uniform float u_estela;      // 5 firma: que tan larga es la estela (0 corta, 1 casi no se borra)
uniform float u_grosor;      // extra: grosor del pincel
uniform float u_pinta;       // extra: 0 manos · 1 manos y pies · 2 todo el cuerpo
uniform float u_huesos;      // extra: esqueleto encima (deja estela: 0 = sin esqueleto)
uniform float u_pose;        // 1 = hay pose fresca (ia_pose.listo())
out vec4 fragColor;

vec3 punto(int i) { return texelFetch(sTD2DInputs[0], ivec2(i, 0), 0).rgb; }

bool pinta(int i, int modo) {
    if (modo >= 2) return true;
    if (i == 9 || i == 10) return true;                // munecas
    return modo == 1 && (i == 15 || i == 16);          // tobillos
}

const int NH = 12;
const ivec2 HUESOS[NH] = ivec2[NH](
    ivec2(5, 6), ivec2(5, 7), ivec2(7, 9), ivec2(6, 8), ivec2(8, 10), ivec2(5, 11),
    ivec2(6, 12), ivec2(11, 12), ivec2(11, 13), ivec2(13, 15), ivec2(12, 14), ivec2(14, 16));

void main() {
    vec2 uv = vUV.st;
    float asp = u_res.x / max(u_res.y, 1.0);
    vec2 a = vec2(asp, 1.0);

    // ESTELA: el cuadro anterior arrastrado por un campo de ruido lento (remolinos) y apagandose
    vec2 q = uv * a * 2.5;
    float t = u_time * (0.05 + u_speed * 0.35);
    vec2 flujo = vec2(ruido3(vec3(q, t)), ruido3(vec3(q + 5.2, t))) - 0.5;
    vec2 puv = (uv - 0.5) * (1.0 - 0.0015 * u_remolino) + 0.5 + flujo * u_remolino * 0.008 / a;
    float guarda = mix(0.86, 0.99, clamp(u_estela, 0.0, 1.0));
    vec3 col = texture(sTD2DInputs[1], puv).rgb * guarda;

    // PINCELES: cada punto que pinta deja luz; el color cruza entre los dos de la paleta
    int modo = int(floor(clamp(u_pinta, 0.0, 2.0) + 0.5));
    float r = mix(0.006, 0.05, clamp(u_grosor, 0.0, 1.0)) * (1.0 + 0.6 * clamp(u_bass, 0.0, 1.5));
    for (int i = 0; i < 17; i++) {
        if (!pinta(i, modo)) continue;
        vec3 p = punto(i);
        if (p.z < 0.3) continue;
        vec2 d = (uv - p.xy) * a;
        float g = exp(-dot(d, d) / (r * r));
        float k = clamp(u_tono + 0.35 * sin(float(i) * 1.7 + u_time * 0.4), 0.0, 1.0);
        col += mix(u_color1, u_color2, k) * g * u_intensity * 1.1;
    }

    // ESQUELETO encima: tambien entra a la estela (la base hace feedback de su salida): deja una jaula de luz
    float hueso = 0.0;
    if (u_huesos > 0.001) {
        for (int k = 0; k < NH; k++) {
            vec3 pa = punto(HUESOS[k].x), pb = punto(HUESOS[k].y);
            if (pa.z < 0.3 || pb.z < 0.3) continue;
            float dd = sdSegmento(uv * a, pa.xy * a, pb.xy * a);
            hueso = max(hueso, 1.0 - smoothstep(0.002, 0.004, dd));
        }
    }

    // sin pose: un fondo suave de la paleta que respira (nunca negro)
    float amb = (1.0 - clamp(u_pose, 0.0, 1.0)) * 0.08 * ruido3(vec3(uv * a * 1.5, u_time * 0.1));
    col = max(col, u_color3 * 0.15 + u_color2 * amb);
    col = min(col, vec3(1.6));                         // tope: la estela no se quema a blanco
    vec3 sal = mix(col, mix(u_color2, vec3(1.0), 0.5), hueso * u_huesos * 0.6);
    fragColor = TDOutputSwizzle(vec4(sal, 1.0));
}
