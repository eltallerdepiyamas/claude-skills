// manos_de_luz_estela.frag — BUFER DE ESTELA del FX MANOS DE LUZ (builders/efectos_disponibles/setup_base28_manos_de_luz.py)
// Solo la luz (sin camara): el cuadro anterior arrastrado por remolinos y apagandose + los pinceles de la pose.
//   sTD2DInputs[0] = puntos de la pose (/project2/ia_pose/out1: 17x1, r = u, g = v, b = confianza)
//   sTD2DInputs[1] = este mismo bufer, el cuadro anterior (feedback)
#include </project2/shader_lib/ruido>

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform vec3  uColor1;       // paleta: trazo A
uniform vec3  uColor2;       // paleta: trazo B
uniform float uSpeed;        // remolinos
uniform float uRemolino;     // cuanto arrastran
uniform float uTono;         // cruce de paleta
uniform float uEstela;       // largo de la estela
uniform float uGrosor;       // grosor del pincel
uniform float uPinta;        // 0 manos · 1 manos y pies · 2 todo el cuerpo
out vec4 fragColor;

vec3 punto(int i) { return texelFetch(sTD2DInputs[0], ivec2(i, 0), 0).rgb; }

bool pinta(int i, int modo) {
    if (modo >= 2) return true;
    if (i == 9 || i == 10) return true;
    return modo == 1 && (i == 15 || i == 16);
}

void main() {
    vec2 uv = vUV.st;
    vec2 a = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    vec2 q = uv * a * 2.5;
    float t = uTime * (0.05 + uSpeed * 0.35);
    vec2 flujo = vec2(ruido3(vec3(q, t)), ruido3(vec3(q + 5.2, t))) - 0.5;
    vec2 puv = (uv - 0.5) * (1.0 - 0.0015 * uRemolino) + 0.5 + flujo * uRemolino * 0.008 / a;
    vec3 col = texture(sTD2DInputs[1], puv).rgb * mix(0.86, 0.99, clamp(uEstela, 0.0, 1.0));

    int modo = int(floor(clamp(uPinta, 0.0, 2.0) + 0.5));
    float r = mix(0.006, 0.05, clamp(uGrosor, 0.0, 1.0)) * (1.0 + 0.6 * clamp(uEnergy, 0.0, 1.5));
    for (int i = 0; i < 17; i++) {
        if (!pinta(i, modo)) continue;
        vec3 p = punto(i);
        if (p.z < 0.3) continue;
        vec2 d = (uv - p.xy) * a;
        float k = clamp(uTono + 0.35 * sin(float(i) * 1.7 + uTime * 0.4), 0.0, 1.0);
        col += mix(uColor1, uColor2, k) * exp(-dot(d, d) / (r * r)) * 0.9;
    }
    fragColor = vec4(min(col, vec3(1.5)), 1.0);
}
