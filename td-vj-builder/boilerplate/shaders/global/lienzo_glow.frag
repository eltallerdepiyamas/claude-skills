// lienzo_glow.frag — glow animado del TEST PATTERN encima de una imagen que ya es la salida completa (pixel map del
// venue a 3840x2160). El glow va SOLO dentro del rectangulo de la pantalla (uRect, en pixeles, origen arriba-izq),
// igual que en test_pantallas.frag; lo de fuera (leyenda) queda limpio.
// uGlowforma: 0 linea diagonal · 1 circulo · 2 barra horizontal · 3 barra vertical

uniform vec2  uLienzo;      // salida (px)
uniform vec4  uRect;        // x, y (desde arriba), w, h de la pantalla (px)
uniform float uTime;
uniform float uGlowforma;
uniform float uGlowvel;
uniform float uGlowon;

out vec4 fragColor;

void main() {
    vec2 uv = vUV.st;
    vec3 col = textureLod(sTD2DInputs[0], uv, 0.0).rgb;
    vec2 px = vec2(uv.x, 1.0 - uv.y) * uLienzo;              // pixeles desde arriba-izq
    vec2 l = (px - uRect.xy) / max(uRect.zw, vec2(1.0));      // 0-1 dentro de la pantalla (y hacia abajo)
    if (uGlowon < 0.5 || l.x < 0.0 || l.y < 0.0 || l.x > 1.0 || l.y > 1.0) {
        fragColor = TDOutputSwizzle(vec4(col, 1.0));
        return;
    }
    vec2 p0 = vec2(l.x, 1.0 - l.y);                           // como vUV del test pattern
    float asp = uRect.z / max(uRect.w, 1.0);
    int forma = int(uGlowforma + 0.5);
    float t = uTime * clamp(uGlowvel, 0.0, 4.0);
    float dist;
    if (forma == 0) {
        float ang = 0.55;
        float cs = cos(ang), sn = sin(ang);
        float d = p0.x * asp * cs + p0.y * sn;
        float totalD = asp * cs + sn;
        dist = d - (fract(t * 0.18) * (totalD + 0.6) - 0.3);
    } else if (forma == 1) {
        vec2 p = (p0 - 0.5) * vec2(asp, 1.0);
        float maxR = sqrt(asp * asp * 0.25 + 0.25) + 0.1;
        dist = length(p) - fract(t * 0.18) * (maxR + 0.2);
    } else if (forma == 2) {
        dist = p0.y - fract(t * 0.15);
    } else {
        dist = p0.x - fract(t * 0.15);
    }
    float core  = exp(-abs(dist) * 60.0);
    float halo  = exp(-abs(dist) * 6.0);
    float trail = smoothstep(0.0, 0.25, -dist) * exp(dist * 2.8);
    float pulse = 0.7 + 0.3 * sin(t * 2.6);
    col += vec3(0.60, 0.35, 1.00) * halo * 0.40 * pulse;
    col += vec3(1.00, 0.55, 0.92) * trail * 0.50;
    col += vec3(1.00, 0.98, 1.00) * core * 1.40;
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
