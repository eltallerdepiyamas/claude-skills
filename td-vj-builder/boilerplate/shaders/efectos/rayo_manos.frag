// rayo_manos.frag — FX RAYO ENTRE MANOS: arcos electricos entre las manos del artista (pose de la IA, ia_pose).
// Modo 0: entre las dos manos · 1: manos y cabeza (triangulo) · 2: de las manos a todo el cuerpo.
// Cuando las manos se juntan, una bola de energia entre ellas. Tiembla con el audio. Sin pose: la camara tal cual.
//   sTD2DInputs[0] = la camara (retrasada lo que tarda la pose) · sTD2DInputs[1] = puntos de la pose (17x1)
#include </project2/shader_lib/ruido>

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform vec3  uColor1;       // paleta: el rayo
uniform vec3  uColor2;       // paleta: el brillo alrededor
uniform float uMezcla;       // 1 intensidad: brillo del rayo
uniform float uSpeed;        // 2 velocidad: que tan rapido parpadea y cambia de forma
uniform float uCaos;         // 3 distorsion: que tanto se tuerce el arco
uniform float uTono;         // 4 color: cruce entre los dos colores de la paleta
uniform float uModo;         // 5 firma: 0 manos · 1 manos y cabeza · 2 manos al cuerpo
uniform float uGrosor;       // extra: grosor del rayo
uniform float uOscuro;       // extra: oscurecer la camara
out vec4 fragColor;

vec3 punto(int i) { return texelFetch(sTD2DInputs[1], ivec2(i, 0), 0).rgb; }

vec2 aspecto;

// un arco: distancia del pixel a una linea de A a B que se tuerce con ruido (dos octavas) y cambia en el tiempo
float arco(vec2 p, vec2 A, vec2 B, float semilla, float t) {
    vec2 ab = B - A;
    float L = max(length(ab), 1e-4);
    vec2 dir = ab / L, nrm = vec2(-dir.y, dir.x);
    float h = clamp(dot(p - A, dir) / L, 0.0, 1.0);
    float envol = sin(3.14159 * h);                   // los extremos quedan pegados a las manos
    float n = (ruido(vec2(h * 6.0 + semilla, t)) - 0.5) + 0.5 * (ruido(vec2(h * 17.0 - semilla, t * 1.7)) - 0.5);
    vec2 q = A + dir * (h * L) + nrm * n * envol * L * 0.35 * uCaos;
    return length(p - q);
}

void main() {
    vec2 uv = vUV.st;
    aspecto = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    vec4 cam = texture(sTD2DInputs[0], uv);
    vec3 mi = punto(9), md = punto(10), cab = punto(0);
    if (mi.z < 0.3 && md.z < 0.3) {
        fragColor = TDOutputSwizzle(cam);
        return;
    }
    vec2 p = uv * aspecto;
    float e = clamp(uEnergy, 0.0, 1.5);
    float t = floor(uTime * (4.0 + uSpeed * 20.0)) * 0.37;    // el rayo cambia a saltos (parpadeo electrico)
    float g = mix(0.0015, 0.008, clamp(uGrosor, 0.0, 1.0)) * (1.0 + e);
    int modo = int(floor(clamp(uModo, 0.0, 2.0) + 0.5));

    float nucleo = 0.0, brillo = 0.0;
    // pares de puntos a unir segun el modo
    for (int k = 0; k < 19; k++) {
        vec3 A, B;
        if (k == 0) { A = mi; B = md; }
        else if (modo == 1 && k <= 2) { A = (k == 1) ? mi : md; B = cab; }
        else if (modo == 2 && k <= 16) {
            int j = (k <= 8) ? k + 4 : k - 4;                // de cada mano a hombros, codos, caderas, rodillas...
            if (j == 9 || j == 10 || j > 16) continue;
            A = (k <= 8) ? mi : md; B = punto(j);
        } else continue;
        if (A.z < 0.3 || B.z < 0.3) continue;
        for (int r = 0; r < 2; r++) {                        // dos arcos por par: se cruzan
            float d = arco(p, A.xy * aspecto, B.xy * aspecto, float(k) * 7.3 + float(r) * 3.1, t + float(r));
            nucleo = max(nucleo, 1.0 - smoothstep(g * 0.4, g, d));
            brillo += exp(-d * d / (g * g * 40.0)) * 0.35;
        }
    }
    // bola de energia cuando las manos estan cerca
    if (mi.z >= 0.3 && md.z >= 0.3) {
        float sep = length((mi.xy - md.xy) * aspecto);
        vec2 c = (mi.xy + md.xy) * 0.5 * aspecto;
        float r = max(sep * 0.45, 0.02);
        float cerca = 1.0 - smoothstep(0.08, 0.3, sep);
        float d = length(p - c);
        brillo += cerca * exp(-d * d / (r * r)) * (1.2 + e);
    }

    vec3 c1 = mix(uColor1, uColor2, clamp(uTono, 0.0, 1.0));
    vec3 base = cam.rgb * (1.0 - 0.75 * clamp(uOscuro, 0.0, 1.0));
    float m = clamp(uMezcla, 0.0, 1.5);
    vec3 col = base + c1 * clamp(brillo, 0.0, 2.0) * m;
    col = mix(col, mix(c1, vec3(1.0), 0.7), clamp(nucleo * m, 0.0, 1.0));
    fragColor = TDOutputSwizzle(vec4(col, cam.a));
}
