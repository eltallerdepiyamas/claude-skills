// slit_mapa.glsl — SLITSCAN, paso 2: el MAPA DE TIEMPO. Blanco = ahora, negro = lo mas viejo de la memoria.
// La Time Machine TOP lee este mapa: cada pixel de la salida viene de un momento distinto.
#include </project2/shader_lib/ruido>
uniform vec2  u_res;
uniform float u_fase;
uniform float u_bass;
uniform float u_mapa;        // 0 vertical · 1 horizontal · 2 radial · 3 reloj · 4 ruido · 5 cuadros
uniform float u_angulo;
uniform float u_torsion;     // en radial = espiral (vortice temporal); en los demas, curva el mapa
uniform float u_repetir;
uniform float u_escalones;   // 1 = liso; mas = el tiempo en pasos
uniform float u_luzmap;      // la luz de la imagen corre el tiempo
uniform float u_onda;
uniform vec2  u_centro;
uniform float u_invertir;
uniform float u_espejo;
out vec4 fragColor;

#define TAU 6.28318530718

void main() {
    vec2 uv = vUV.st;
    float asp = u_res.x / u_res.y;
    vec2 p = (uv - 0.5 - u_centro) * vec2(asp, 1.0);
    float a = u_angulo * TAU;
    vec2 q = mat2(cos(a), -sin(a), sin(a), cos(a)) * p;
    float r = length(p), ang = atan(p.y, p.x) / TAU;
    int k = int(u_mapa + 0.5);
    float m;
    if (k == 1) m = q.x / asp + 0.5;
    else if (k == 2) m = r * 1.15 + u_torsion * ang;
    else if (k == 3) m = fract(ang + u_angulo + 0.5);
    else if (k == 4) m = fbm(q * 2.5 + vec2(0.0, u_fase * 0.05), 4);
    else if (k == 5) m = hash12(floor((q + 4.0) * 6.0));
    else m = q.y + 0.5;
    if (k != 2) m += u_torsion * 0.5 * r;
    m += u_onda * 0.15 * sin(TAU * q.x * 1.5 + u_fase);
    m += u_luzmap * (dot(texture(sTD2DInputs[0], uv).rgb, vec3(0.299, 0.587, 0.114)) - 0.5);
    m *= floor(u_repetir + 0.5) * (1.0 + 0.2 * u_bass);
    if (u_espejo > 0.5) m = abs(fract(m * 0.5) * 2.0 - 1.0);
    else m = (u_repetir > 1.5 || k == 2) ? fract(m) : clamp(m, 0.0, 1.0);
    float n = floor(u_escalones + 0.5);
    if (n > 1.5) m = min(floor(m * n), n - 1.0) / (n - 1.0);
    if (u_invertir > 0.5) m = 1.0 - m;
    fragColor = TDOutputSwizzle(vec4(vec3(1.0 - m), 1.0));
}
