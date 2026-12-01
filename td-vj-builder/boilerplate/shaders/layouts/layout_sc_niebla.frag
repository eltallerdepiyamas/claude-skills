// layout_sc_niebla.frag — NIEBLA · SINGLE CAM con la PROFUNDIDAD de la IA (modulo ia_profundidad, 2026-12-01)
// Lo lejano se pierde en una niebla del color de la paleta y lo cercano (el artista) queda limpio; la toma
// se mueve en relieve (2.5D) segun la profundidad. Modos: niebla · curvas de nivel · corte (solo lo cercano).
// La profundidad (~10 por segundo) va atrasada cuando el artista se mueve rapido (dejaba una silueta fantasma):
// el RECORTE (mas rapido) protege al artista, la niebla nunca le cae encima. Sin IA lista: la camara normal.
//   sTD2DInputs[0] = camara (SLOT_UNICA) · [1] = mascara (/project2/ia_recorte/out1, blanco = persona)
//   · [2] = profundidad (/project2/ia_profundidad/out1, blanco = cerca)

uniform float uTime;
uniform float uPhase;        // reloj acumulado de la velocidad (slider 2, con su audio): no brinca
uniform vec2  uResolution;
uniform int   uCamfit;       // 0 Fill · 1 Fit · 2 Stretch
uniform float uCamAspect;
uniform float uIaProf;       // 1 = hay profundidad fresca de la IA · 0 = no
uniform float uIaMascara;    // 1 = hay mascara fresca de la IA · 0 = no (sin las dos: camara normal)

uniform float uNiebla;       // 1 intensidad · 0-1   cuanta niebla en lo lejano
uniform float uVel;          // 2 velocidad  · 0-1   la niebla corre y el relieve se mece
uniform float uRelieve;      // 3 distorsion · 0-1   relieve 2.5D (lo cercano se mueve distinto que lo lejano)
uniform float uTint;         // 4 color      · 0-1   tenir la toma con el color de la niebla
uniform float uModo;         // 5 firma      · 0-2   0 niebla · 1 curvas de nivel · 2 corte (solo lo cercano)
uniform float uHue;          // extra · color de la niebla / las lineas (paleta)
uniform float uCerca;        // extra · 0-1  donde empieza lo cercano
uniform float uLineas;       // extra · 4-40 cuantas curvas de nivel
uniform float uContraste;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uSuaveprof;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uInvertirprof;   // extra de la IA (lo lee el modulo, no el shader)
uniform float uDureza;   // extra de la IA (lo lee el modulo, no el shader)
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

// hash sin seno (Dave Hoskins): con fract(sin(...)) el ruido salia en CUADROS en la RTX 2060 (2026-12-01)
float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; }
    return v;
}

void main() {
    vec2 uv = vUV.st;
    float aspect = uResolution.x / max(uResolution.y, 1.0);
    vec3 fc = pal(clamp(uHue, 0.0, 0.999) * 5.0);
    vec2 cuv = applyCamFit(uv, uCamAspect, aspect, uCamfit);
    float t = uPhase;

    bool hayProf = uIaProf > 0.5;
    bool hayMasc = uIaMascara > 0.5;
    if (!hayProf && !hayMasc) {                        // sin IA lista: la camara normal (nunca negro)
        vec3 c0 = texture(sTD2DInputs[0], clamp(cuv, 0.0, 1.0)).rgb;
        fragColor = TDOutputSwizzle(vec4(albumTint(c0, fc, uTint), 1.0));
        return;
    }

    // RELIEVE 2.5D: lo cercano se desplaza mas que lo lejano (como mover la camara un poco)
    float m0 = hayMasc ? texture(sTD2DInputs[1], clamp(cuv, 0.0, 1.0)).r : 0.0;
    float d0 = hayProf ? texture(sTD2DInputs[2], clamp(cuv, 0.0, 1.0)).r : m0;
    vec2 meneo = vec2(sin(t * 0.6), cos(t * 0.45)) * clamp(uRelieve, 0.0, 1.0) * 0.035;
    vec2 uv2 = clamp(cuv + (max(d0, m0) - 0.5) * meneo, 0.0, 1.0);
    vec3 c = texture(sTD2DInputs[0], uv2).rgb;
    float m = hayMasc ? smoothstep(0.3, 0.7, texture(sTD2DInputs[1], uv2).r) : 0.0;
    float d = hayProf ? texture(sTD2DInputs[2], uv2).r : 0.3 + 0.7 * m;
    c = albumTint(c, fc, uTint);

    int modo = int(floor(clamp(uModo, 0.0, 2.0) + 0.5));
    float cerca = clamp(uCerca, 0.05, 0.95);
    // con recorte, LO CERCANO lo decide el recorte y la profundidad solo gradua el fondo: la profundidad atrasada
    // ya no deja huecos donde estaba el brazo (silueta fantasma)
    float dCruda = d;                  // las curvas de nivel usan toda la profundidad
    if (hayMasc)
        d = max(min(d, cerca - 0.12), m);
    vec3 col;
    if (modo == 1) {
        // CURVAS DE NIVEL: lineas de la paleta sobre la toma oscura; lo cercano queda mas visible
        float k = dCruda * uLineas - t * 0.25;
        float f = fract(k);
        float w = fwidth(k);                           // donde la profundidad cambia de golpe las curvas se amontonan:
        float linea = (1.0 - smoothstep(0.0, max(0.07, 1.5 * w), min(f, 1.0 - f)))
                      * (1.0 - smoothstep(0.25, 0.6, w));   // ahi se desvanecen en vez de hacer rayitas
        vec3 lc = pal(floor(k) + floor(clamp(uHue, 0.0, 0.999) * 5.0));
        float near = max(smoothstep(cerca - 0.1, cerca + 0.1, d), m);
        col = mix(mix(c * 0.15, c, near), lc, linea * (1.0 - m) * (0.35 + 0.65 * clamp(uNiebla, 0.0, 1.0)));
    } else if (modo == 2) {
        // CORTE: solo lo cercano; el resto negro con lineas finas del color que corren hacia atras
        float near = max(smoothstep(cerca - 0.04, cerca + 0.04, d), m);
        float scan = 0.5 + 0.5 * sin((uv.y * 140.0) + t * 2.0);
        vec3 bg = fc * 0.18 * scan * clamp(uNiebla, 0.0, 1.0) * (1.0 - d);
        col = mix(bg, c, near);
    } else {
        // NIEBLA: lo lejano en la niebla del color, que se mueve; lo cercano limpio
        float n = fbm(uv * vec2(aspect, 1.0) * 2.5 + vec2(t * 0.12, t * 0.05));
        float lejos = 1.0 - smoothstep(cerca - 0.35, cerca + 0.05, d);
        float cant = clamp(lejos * (1.0 - m) * clamp(uNiebla, 0.0, 1.0) * (0.55 + 0.6 * n), 0.0, 1.0);
        vec3 niebla = fc * (0.45 + 0.7 * n);
        col = mix(c, niebla, cant);
    }
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
