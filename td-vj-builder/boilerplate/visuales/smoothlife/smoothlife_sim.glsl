// smoothlife_sim.glsl — SMOOTHLIFE, la simulacion (360 lineas, con feedback). r = vida · g = estela.
// Juego de la vida CONTINUO (Rafler, 2011): cada celda mira un disco interior (m) y un anillo exterior (n);
// nace o sobrevive segun intervalos suaves. Formulas del articulo; codigo propio.
#include </project2/shader_lib/ruido>
uniform float u_time;
uniform float u_kick;
uniform float u_radio;       // radio exterior en celdas (4-12); el interior es un tercio
uniform float u_nacer;
uniform float u_morir;
uniform float u_filo;
uniform float u_dt;
uniform float u_lluvia;
uniform float u_camara;
uniform float u_haycam;
uniform float u_estela;
out vec4 fragColor;

float sig(float x, float a, float al) { return 1.0 / (1.0 + exp(-(x - a) * 4.0 / al)); }

void main() {
    ivec2 c = ivec2(gl_FragCoord.xy);
    ivec2 sz = textureSize(sTD2DInputs[0], 0);
    float ra = clamp(u_radio, 4.0, 12.0), ri = ra / 3.0;
    float m = 0.0, n = 0.0, wm = 0.0, wn = 0.0;
    for (int dy = -12; dy <= 12; dy++) for (int dx = -12; dx <= 12; dx++) {
        float r = length(vec2(dx, dy));
        if (r > ra + 0.5) continue;
        float v = texelFetch(sTD2DInputs[0], (c + ivec2(dx, dy) + sz) % sz, 0).r;
        float wi = clamp(ri + 0.5 - r, 0.0, 1.0), wo = clamp(ra + 0.5 - r, 0.0, 1.0) - wi;
        m += v * wi; wm += wi; n += v * wo; wn += wo;
    }
    m /= wm; n /= wn;
    float b1 = 0.254 + (u_nacer - 0.5) * 0.06, b2 = 0.312 + (u_nacer - 0.5) * 0.06;      // al centro: el regimen de "gliders" del articulo
    float d1 = 0.340, d2 = 0.518 + (u_morir - 0.5) * 0.2;
    float an = 0.028 * (0.4 + 1.2 * u_filo), am = 0.147;
    float vivo = sig(m, 0.5, am);
    float s = mix(sig(n, b1, an) * (1.0 - sig(n, b2, an)), sig(n, d1, an) * (1.0 - sig(n, d2, an)), vivo);
    vec4 prev = texelFetch(sTD2DInputs[0], c, 0);
    float f = clamp(prev.r + u_dt * (2.0 * s - 1.0), 0.0, 1.0);
    vec2 celda = floor(gl_FragCoord.xy / (ra * 3.0));
    float azar = hash13(vec3(celda, floor(u_time * 8.0)));
    if (azar < u_lluvia * 0.01 * (1.0 + 6.0 * u_kick) && length(gl_FragCoord.xy - (celda + 0.5) * ra * 3.0) < ra) f = 1.0;
    if (u_haycam > 0.5 && u_camara > 0.0) {
        float y = dot(texture(sTD2DInputs[1], vUV.st).rgb, vec3(0.299, 0.587, 0.114));
        f = mix(f, step(0.5, y), u_camara * 0.12);
    }
    float tr = max(f, prev.g * (0.85 + 0.148 * u_estela));
    fragColor = vec4(f, tr, 0.0, 1.0);
}
