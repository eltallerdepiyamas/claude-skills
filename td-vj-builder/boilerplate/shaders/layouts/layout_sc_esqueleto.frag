// layout_sc_esqueleto.frag — ESQUELETO · SINGLE CAM con la POSE de la IA (modulo ia_pose, 2026-12-01, Issue #11)
// El cuerpo del artista dibujado con luz encima de su camara: esqueleto neon, constelacion o aura en las articulaciones,
// con pulsos que corren por los huesos y respiran con el audio. Sin pose lista: la camara normal (nunca negro).
//   sTD2DInputs[0] = camara (SLOT_UNICA) · sTD2DInputs[1] = puntos (/project2/ia_pose/out1: 17x1, r = u, g = v,
//   b = confianza; coordenadas de la CAMARA)
#include </project2/shader_lib/ruido>
#include </project2/shader_lib/formas>

uniform float uTime;
uniform float uPhase;        // reloj acumulado de la velocidad (slider 2, con su audio): no brinca
uniform vec2  uResolution;
uniform int   uCamfit;       // 0 Fill · 1 Fit · 2 Stretch
uniform float uCamAspect;
uniform float uIaPose;       // 1 = hay pose fresca de la IA · 0 = camara normal

uniform float uBrillo;       // 1 intensidad · 0-1   que tanto brilla el cuerpo de luz
uniform float uVel;          // 2 velocidad  · 0-1   pulsos que corren por los huesos
uniform float uOnda;         // 3 distorsion · 0-1   los huesos se ondulan como cuerda
uniform float uTint;         // 4 color      · 0-1   tenir la camara con la paleta
uniform float uModo;         // 5 firma      · 0-2   0 esqueleto neon · 1 constelacion · 2 aura
uniform float uHue;          // extra · color de la luz (paleta)
uniform float uFondo;        // extra · 0-1  cuanto se oscurece la camara detras
uniform float uGrosor;       // extra · grosor de las lineas
uniform float uConf;         // extra · confianza minima (lo lee el modulo: la escena tambien la usa)
uniform float uPoses;        // extra · poses por segundo (lo lee el modulo, no el shader)
uniform float uSuavePose;    // extra · suavizado (lo lee el modulo, no el shader)
uniform float uSincro;       // extra · camara retrasada para empatar (lo lee el modulo, no el shader)
uniform vec3  uColor1;
uniform vec3  uColor2;
uniform vec3  uColor3;
uniform vec3  uColor4;
uniform vec3  uColor5;

out vec4 fragColor;

vec3 pal(float i) {
    i = mod(floor(i), 5.0);
    if (i < 0.5) return uColor1;
    if (i < 1.5) return uColor2;
    if (i < 2.5) return uColor3;
    if (i < 3.5) return uColor4;
    return uColor5;
}
float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
vec3 albumTint(vec3 cam, vec3 pc, float amt) {
    return mix(cam, pc * (0.35 + 1.3 * luma(cam)), clamp(amt, 0.0, 1.0) * 0.75);
}

vec2 applyCamFit(vec2 cellUV, float camAspect, float cellAspect, int fitMode) {
    if (fitMode == 2) return cellUV;
    float sx = 1.0, sy = 1.0;
    float ratio = cellAspect / camAspect;
    if (fitMode == 0) { if (ratio > 1.0) sy = ratio; else sx = 1.0 / ratio; }
    else              { if (ratio > 1.0) sx = 1.0 / ratio; else sy = ratio; }
    vec2 c = cellUV - 0.5;
    c.x /= sx; c.y /= sy;
    return c + 0.5;
}

float aspect;

vec2 camUV(vec2 uv) { return applyCamFit(uv, uCamAspect, aspect, uCamfit); }

float dentro(vec2 cuv) {
    return step(0.0, cuv.x) * step(cuv.x, 1.0) * step(0.0, cuv.y) * step(cuv.y, 1.0);
}

vec3 cam(vec2 uv) {
    vec2 c = camUV(uv);
    return texture(sTD2DInputs[0], clamp(c, 0.0, 1.0)).rgb * dentro(c);
}

// punto i de la pose: xy en coordenadas de la CAMARA, z = confianza
vec3 punto(int i) { return texelFetch(sTD2DInputs[1], ivec2(i, 0), 0).rgb; }

// huesos (pares de los 17 puntos de MoveNet): cara, brazos, torso, piernas
const int NH = 16;
const ivec2 HUESOS[NH] = ivec2[NH](
    ivec2(0, 1), ivec2(0, 2), ivec2(1, 3), ivec2(2, 4),
    ivec2(5, 6), ivec2(5, 7), ivec2(7, 9), ivec2(6, 8), ivec2(8, 10),
    ivec2(5, 11), ivec2(6, 12), ivec2(11, 12),
    ivec2(11, 13), ivec2(13, 15), ivec2(12, 14), ivec2(14, 16));

void main() {
    vec2 uv = vUV.st;
    aspect = uResolution.x / max(uResolution.y, 1.0);
    vec3 luz = pal(clamp(uHue, 0.0, 0.999) * 5.0);
    vec3 c = cam(uv);

    if (uIaPose < 0.5) {                               // sin pose lista: la camara normal (nunca negro)
        fragColor = TDOutputSwizzle(vec4(albumTint(c, luz, uTint), 1.0));
        return;
    }

    vec2 cuv = camUV(uv);
    vec2 p = cuv * vec2(uCamAspect, 1.0);              // distancias sin deformar (espacio de la camara)
    float px = 1.5 / uResolution.y;
    float g = mix(0.002, 0.02, clamp(uGrosor, 0.0, 1.0));
    float conf = clamp(uConf, 0.0, 1.0);
    int modo = int(floor(clamp(uModo, 0.0, 2.0) + 0.5));
    float t = uPhase;

    float lineas = 0.0, halo = 0.0;
    if (modo != 2) {
        for (int k = 0; k < NH; k++) {
            vec3 a = punto(HUESOS[k].x), b = punto(HUESOS[k].y);
            float ok = step(conf, a.z) * step(conf, b.z);
            if (ok < 0.5) continue;
            vec2 pa = a.xy * vec2(uCamAspect, 1.0), pb = b.xy * vec2(uCamAspect, 1.0);
            // ONDA: el punto se mueve perpendicular al hueso con ruido lento (cuerda que vibra)
            vec2 ab = pb - pa;
            float h = clamp(dot(p - pa, ab) / max(dot(ab, ab), 1e-6), 0.0, 1.0);
            vec2 nrm = normalize(vec2(-ab.y, ab.x) + 1e-6);
            float w = (ruido(vec2(h * 4.0 + float(k) * 7.1, t * 0.8)) - 0.5) * uOnda * 0.06 * sin(3.14159 * h);
            float d = sdSegmento(p - nrm * w, pa, pb);
            lineas = max(lineas, 1.0 - smoothstep(g, g + px * 2.0, d));
            halo += exp(-d * d / (g * g * 18.0)) * 0.35;
            // PULSOS que corren del centro del cuerpo hacia afuera
            float pul = smoothstep(0.85, 1.0, sin((h - t * 0.9 + float(k) * 0.37) * 6.2832) * 0.5 + 0.5);
            lineas = max(lineas, pul * (1.0 - smoothstep(g * 2.5, g * 2.5 + px * 3.0, d)) * 0.9);
        }
    }
    if (modo == 1) {                                   // CONSTELACION: cada punto se une con los cercanos
        for (int i = 0; i < 17; i++) {
            vec3 a = punto(i);
            if (a.z < conf) continue;
            for (int j = i + 1; j < 17; j++) {
                vec3 b = punto(j);
                if (b.z < conf) continue;
                vec2 pa = a.xy * vec2(uCamAspect, 1.0), pb = b.xy * vec2(uCamAspect, 1.0);
                float l = length(pb - pa);
                float d = sdSegmento(p, pa, pb);
                lineas = max(lineas, (1.0 - smoothstep(g * 0.4, g * 0.4 + px * 2.0, d)) * smoothstep(0.45, 0.1, l) * 0.6);
            }
        }
    }
    // ARTICULACIONES: puntos de luz; en modo AURA, halos grandes que respiran (manos y pies mas grandes)
    for (int i = 0; i < 17; i++) {
        vec3 a = punto(i);
        if (a.z < conf) continue;
        float d = length(p - a.xy * vec2(uCamAspect, 1.0));
        float extremo = (i == 9 || i == 10 || i == 15 || i == 16) ? 1.0 : 0.0;
        if (modo == 2) {
            float r = (0.03 + 0.05 * extremo) * (1.0 + 0.25 * sin(t * 2.0 + float(i)));
            halo += exp(-d * d / (r * r)) * (0.7 + 0.6 * extremo);
            lineas = max(lineas, contorno(sdCirculo(p - a.xy * vec2(uCamAspect, 1.0), r * 0.8), g * 0.5, px));
        } else {
            lineas = max(lineas, 1.0 - smoothstep(g * 1.8, g * 1.8 + px * 2.0, d));
        }
    }

    vec3 fondo = albumTint(c, luz, uTint) * (1.0 - 0.85 * clamp(uFondo, 0.0, 1.0));
    float br = clamp(uBrillo, 0.0, 1.0);
    vec3 col = fondo + luz * clamp(halo, 0.0, 1.5) * br * 0.8;
    col = mix(col, mix(luz, vec3(1.0), 0.45), clamp(lineas * (0.3 + 0.9 * br), 0.0, 1.0));
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
