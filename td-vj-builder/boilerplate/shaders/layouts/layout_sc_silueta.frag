// layout_sc_silueta.frag — SILUETA · SINGLE CAM con el RECORTE de la IA (modulo ia_recorte, 2026-12-01)
// El artista recortado sin pantalla verde sobre un fondo de la paleta, con contorno de luz y ECOS de color
// (copias de su silueta que se mueven detras, estilo serigrafia). Sin IA lista: la camara normal.
//   sTD2DInputs[0] = camara (SLOT_UNICA) · sTD2DInputs[1] = mascara (/project2/ia_recorte/out1, blanco = persona)

uniform float uTime;
uniform float uPhase;        // reloj acumulado de la velocidad (slider 2, con su audio): no brinca
uniform vec2  uResolution;
uniform int   uCamfit;       // 0 Fill · 1 Fit · 2 Stretch
uniform float uCamAspect;
uniform float uIaMascara;    // 1 = hay mascara fresca de la IA · 0 = camara normal

uniform float uContorno;     // 1 intensidad · 0-1   contorno de luz alrededor del artista
uniform float uVel;          // 2 velocidad  · 0-1   movimiento de ecos y fondo
uniform float uEcos;         // 3 distorsion · 0-1   que tan lejos se van los ecos de color
uniform float uTint;         // 4 color      · 0-1   tenir al artista con el color del contorno
uniform float uFondo;        // 5 firma      · 0-3   0 color plano · 1 bandas · 2 trama de puntos · 3 camara oscura
uniform float uHue;          // extra · color del contorno (paleta)
uniform float uHuefondo;     // extra · color del fondo (paleta)
uniform float uOscuro;       // extra · 0-1  cuanto se oscurece el fondo en el modo camara oscura
uniform float uDureza;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uSuave;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uInvertir;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uRecortes;   // extra de la IA (lo lee el modulo, no el shader)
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

float mascara(vec2 uv) {
    vec2 c = camUV(uv);
    return texture(sTD2DInputs[1], clamp(c, 0.0, 1.0)).r * dentro(c);
}

vec3 fondo(vec2 uv, vec3 bc, vec3 fc) {
    int modo = int(floor(clamp(uFondo, 0.0, 3.0) + 0.5));
    float t = uPhase;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);
    if (modo == 1) {                                   // bandas diagonales que avanzan
        float b = fract((p.x + p.y) * 6.0 - t * 0.35);
        return mix(bc, bc * 0.55, smoothstep(0.48, 0.52, b));
    }
    if (modo == 2) {                                   // trama de puntos (halftone) que respira
        vec2 g = p * 28.0;
        vec2 f = fract(g) - 0.5;
        float r = 0.18 + 0.12 * sin(t * 0.6 + floor(g.x) * 0.35 + floor(g.y) * 0.22);
        return mix(bc, fc * 0.85, 1.0 - smoothstep(r - 0.04, r + 0.04, length(f)));
    }
    if (modo == 3) {                                   // la camara del fondo oscura y en el color del fondo
        vec3 c = cam(uv);
        return mix(c, bc * (0.25 + luma(c)), 0.7) * (1.0 - 0.85 * clamp(uOscuro, 0.0, 1.0));
    }
    return bc;                                         // color plano
}

void main() {
    vec2 uv = vUV.st;
    aspect = uResolution.x / max(uResolution.y, 1.0);
    vec3 fc = pal(clamp(uHue, 0.0, 0.999) * 5.0);
    vec3 bc = pal(clamp(uHuefondo, 0.0, 0.999) * 5.0);
    vec3 c = cam(uv);

    if (uIaMascara < 0.5) {                            // sin IA lista: la camara normal (nunca negro)
        fragColor = TDOutputSwizzle(vec4(albumTint(c, fc, uTint), 1.0));
        return;
    }

    float t = uPhase;
    vec3 col = fondo(uv, bc, fc);

    // ECOS: tres copias de la silueta en colores de la paleta, de la mas lejana a la mas cercana
    float alcance = clamp(uEcos, 0.0, 1.0) * 0.07;
    for (int k = 3; k >= 1; k--) {
        float fk = float(k);
        vec2 o = vec2(sin(t * 0.7 + fk * 2.1), cos(t * 0.53 + fk * 1.3)) * alcance * fk / vec2(aspect, 1.0);
        float mk = mascara(uv - o);
        col = mix(col, pal(fk + floor(clamp(uHue, 0.0, 0.999) * 5.0)), smoothstep(0.35, 0.65, mk) * step(0.001, alcance));
    }

    // CONTORNO: la mascara "inflada" menos la mascara = borde; dos radios para que brille
    float m = mascara(uv);
    float r = (0.002 + clamp(uContorno, 0.0, 1.0) * 0.012);
    float dil1 = 0.0, dil2 = 0.0;
    for (int i = 0; i < 12; i++) {
        float a = 6.2831853 * float(i) / 12.0;
        vec2 d = vec2(cos(a), sin(a)) / vec2(aspect, 1.0);
        dil1 = max(dil1, mascara(uv + d * r));
        dil2 = max(dil2, mascara(uv + d * r * 2.6));
    }
    float borde = clamp(dil1 - m, 0.0, 1.0) + 0.45 * clamp(dil2 - dil1, 0.0, 1.0);
    col = mix(col, fc, clamp(borde * (0.3 + 1.4 * uContorno), 0.0, 1.0) * step(0.001, uContorno));

    // el artista encima
    col = mix(col, albumTint(c, fc, uTint), smoothstep(0.3, 0.7, m));
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
