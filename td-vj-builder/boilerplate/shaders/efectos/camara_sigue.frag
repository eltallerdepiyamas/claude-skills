// camara_sigue.frag — FX CAMARA QUE SIGUE: un camarografo virtual con la pose de la IA (ia_pose).
// Modo 0 SEGUIR:   zoom al artista que lo mantiene en cuadro (con balanceo y golpe en el kick)
// Modo 1 RECUADRO: la camara normal + la cara del artista en un recuadro (picture in picture)
// Modo 2 DIVIDIDA: mitad el cuerpo siguiendo, mitad la cara en close-up
// Sin pose: la camara tal cual.
//   sTD2DInputs[0] = la camara (retrasada lo que tarda la pose) · sTD2DInputs[1] = puntos de la pose (17x1)
uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform vec3  uColor1;       // paleta: marco del recuadro / linea de la division
uniform float uMezcla;       // 1 intensidad: cuanto efecto
uniform float uSpeed;        // 2 velocidad: balanceo de la camara
uniform float uZoom;         // 3 distorsion: que tan cerca
uniform float uTinte;        // 4 color: grosor / brillo del marco
uniform float uModo;         // 5 firma: 0 seguir · 1 recuadro · 2 dividida
uniform float uGolpe;        // extra: acercamiento en cada golpe del audio
uniform float uBalanceo;     // extra: inclinacion de la camara (dutch)
out vec4 fragColor;

vec3 punto(int i) { return texelFetch(sTD2DInputs[1], ivec2(i, 0), 0).rgb; }

// centro y alto (en uv) de un grupo de puntos [i0, i1]
vec3 caja(int i0, int i1) {
    vec2 lo = vec2(1e9), hi = vec2(-1e9);
    float n = 0.0;
    for (int i = i0; i <= i1; i++) {
        vec3 p = punto(i);
        if (p.z < 0.3) continue;
        lo = min(lo, p.xy); hi = max(hi, p.xy); n += 1.0;
    }
    if (n < 1.0) return vec3(0.5, 0.5, -1.0);
    return vec3((lo + hi) * 0.5, max(hi.y - lo.y, hi.x - lo.x));
}

vec2 rot(vec2 v, float a) { float c = cos(a), s = sin(a); return vec2(c * v.x - s * v.y, s * v.x + c * v.y); }

// lo que ve un camarografo apuntando a 'centro' con un cuadro de alto 'alto' (uv de la camara)
vec3 toma(vec2 uv, vec2 centro, float alto, float ang, vec2 a) {
    vec2 d = rot((uv - 0.5) * a, ang) / a;
    vec2 q = centro + d * alto;
    return texture(sTD2DInputs[0], clamp(q, 0.0, 1.0)).rgb;
}

void main() {
    vec2 uv = vUV.st;
    vec2 a = vec2(uResolution.x / max(uResolution.y, 1.0), 1.0);
    vec4 cam = texture(sTD2DInputs[0], uv);
    vec3 cuerpo = caja(0, 16), cara = caja(0, 4);
    if (cuerpo.z < 0.0) {
        fragColor = TDOutputSwizzle(cam);
        return;
    }
    float e = clamp(uEnergy, 0.0, 1.5);
    float golpe = 1.0 - 0.12 * clamp(uGolpe, 0.0, 1.0) * e;
    float ang = radians(8.0) * clamp(uBalanceo, 0.0, 1.0) * sin(uTime * (0.2 + uSpeed));
    float altoCuerpo = clamp(cuerpo.z * mix(1.6, 1.1, clamp(uZoom, 0.0, 1.0)), 0.25, 1.0) * golpe;
    float altoCara = clamp(max(cara.z, 0.04) * mix(4.0, 2.2, clamp(uZoom, 0.0, 1.0)), 0.08, 0.6) * golpe;
    vec2 cc = cara.z < 0.0 ? cuerpo.xy + vec2(0.0, cuerpo.z * 0.35) : cara.xy;
    int modo = int(floor(clamp(uModo, 0.0, 2.0) + 0.5));
    vec3 col = cam.rgb;
    float marco = mix(0.002, 0.008, clamp(uTinte, 0.0, 1.0));

    if (modo == 0) {
        col = toma(uv, cuerpo.xy, altoCuerpo, ang, a);
    } else if (modo == 1) {
        vec2 c0 = vec2(0.78, 0.74);                                 // recuadro arriba a la derecha
        vec2 b = abs(uv - c0) / vec2(0.18, 0.2);
        float dentro = step(max(b.x, b.y), 1.0);
        float borde = step(max(b.x, b.y), 1.0 + marco * 6.0) - dentro;
        vec2 lu = (uv - c0) / vec2(0.18, 0.2) * 0.5 + 0.5;          // 0-1 dentro del recuadro
        vec3 pip = toma(lu, cc, altoCara, 0.0, vec2(0.18 * a.x / 0.2, 1.0));
        col = mix(col, pip, dentro);
        col = mix(col, uColor1, borde);
    } else {
        float izq = step(uv.x, 0.5);
        vec2 u1 = vec2(uv.x * 2.0, uv.y), u2 = vec2(uv.x * 2.0 - 1.0, uv.y);
        vec2 ah = vec2(a.x * 0.5, 1.0);
        vec3 c1 = toma(u1, cuerpo.xy, altoCuerpo, ang, ah);
        vec3 c2 = toma(u2, cc, altoCara, -ang, ah);
        col = mix(c2, c1, izq);
        col = mix(col, uColor1, 1.0 - smoothstep(marco, marco * 1.6, abs(uv.x - 0.5) * a.x));
    }
    fragColor = TDOutputSwizzle(vec4(mix(cam.rgb, col, clamp(uMezcla, 0.0, 1.0)), cam.a));
}
