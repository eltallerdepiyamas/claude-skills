// layout_sc_pintura.frag — PINTURA · SINGLE CAM con la camara PINTADA por la IA (modulo ia_pintura, 2026-12-01)
// La camara convertida en pintura por la IA (fast neural style), con un trazo que se mueve, tinta en los bordes y
// tinte de la paleta. Sin IA lista: la camara normal (nunca negro).
//   sTD2DInputs[0] = camara (SLOT_UNICA) · sTD2DInputs[1] = pintura (/project2/ia_pintura/out1, estirada a 640x360:
//   mismas coordenadas que la camara)
#include </project2/shader_lib/ruido>

uniform float uTime;
uniform float uPhase;        // reloj acumulado de la velocidad (slider 2, con su audio): no brinca
uniform vec2  uResolution;
uniform int   uCamfit;       // 0 Fill · 1 Fit · 2 Stretch
uniform float uCamAspect;
uniform float uIaPintura;    // 1 = hay pintura fresca de la IA · 0 = camara normal

uniform float uPintura;      // 1 intensidad · 0-1   cuanto de la pintura sobre la camara
uniform float uVel;          // 2 velocidad  · 0-1   que tan rapido se mueve el trazo
uniform float uTrazo;        // 3 distorsion · 0-1   el trazo que tiembla (pinceladas vivas)
uniform float uTint;         // 4 color      · 0-1   tenir con el color de la paleta
uniform float uTinta;        // 5 firma      · 0-1   tinta oscura en los bordes de la pintura
uniform float uHue;          // extra · color del tinte (paleta)
uniform float uHuetinta;     // extra · color de la tinta (paleta)
uniform float uEstilo;       // extra · estilo de la IA (lo lee el modulo, no el shader)
uniform float uPinturas;     // extra · pinturas por segundo (lo lee el modulo, no el shader)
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

vec3 pintura(vec2 cuv) {
    return texture(sTD2DInputs[1], clamp(cuv, 0.0, 1.0)).rgb * dentro(cuv);
}

void main() {
    vec2 uv = vUV.st;
    aspect = uResolution.x / max(uResolution.y, 1.0);
    vec3 tc = pal(clamp(uHue, 0.0, 0.999) * 5.0);
    vec3 ic = pal(clamp(uHuetinta, 0.0, 0.999) * 5.0);
    vec3 c = cam(uv);

    if (uIaPintura < 0.5) {                            // sin IA lista: la camara normal (nunca negro)
        fragColor = TDOutputSwizzle(vec4(albumTint(c, tc, uTint), 1.0));
        return;
    }

    // TRAZO: la pintura se lee un poco movida con ruido lento, como pinceladas que respiran
    vec2 cuv = camUV(uv);
    vec2 q = uv * vec2(aspect, 1.0) * 5.0;
    float t = uPhase * 0.6;
    vec2 w = vec2(ruido3(vec3(q, t)), ruido3(vec3(q + 17.3, t))) - 0.5;
    cuv += w * clamp(uTrazo, 0.0, 1.0) * 0.025;
    vec3 p = pintura(cuv);

    // TINTA: bordes de la pintura (diferencia de luma con los vecinos) en el color de la tinta
    vec2 px = 1.5 / vec2(640.0, 360.0);
    float l0 = luma(p);
    float e = abs(luma(pintura(cuv + vec2(px.x, 0.0))) - l0) + abs(luma(pintura(cuv - vec2(px.x, 0.0))) - l0)
            + abs(luma(pintura(cuv + vec2(0.0, px.y))) - l0) + abs(luma(pintura(cuv - vec2(0.0, px.y))) - l0);
    float tinta = smoothstep(0.12, 0.45, e) * clamp(uTinta, 0.0, 1.0);
    p = mix(p, ic * 0.35, tinta);

    vec3 col = mix(c, p, clamp(uPintura, 0.0, 1.0));
    col = albumTint(col, tc, uTint);
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
