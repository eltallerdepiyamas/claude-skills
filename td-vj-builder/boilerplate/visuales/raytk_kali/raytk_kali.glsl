// raytk_kali.glsl — acabado del visual RAYTK KALI: el fractal 3D que renderiza RayTK (sTD2DInputs[0]) pasa por
// aqui para tomar la PALETA del show (nunca hue ni RGB), la intensidad y el golpe del audio.
// La forma, el giro y la velocidad viven en la red de RayTK dentro de la base (visuales/raytk_kali/setup.py).
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;        // Energy (pagina Audio)
uniform vec3  u_color1;      // paleta: sombras
uniform vec3  u_color2;      // paleta: luces
uniform float u_intensity;   // 1 intensidad: exposicion
uniform float u_speed;       // 2 velocidad (la usa RayTK: giro acumulado)
uniform float u_twist;       // 3 distorsion (la usa RayTK: torsion)
uniform float u_tono;        // 4 color: 0 = material de RayTK · 1 = todo en la paleta
uniform float u_angulo;      // 5 firma (la usa RayTK: angulo del fractal)
uniform float u_escala;      // extra (la usa RayTK: tamano del fractal)
uniform float u_pasos;       // extra (la usa RayTK: vueltas del fractal)
out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

void main() {
    vec4 r = texture(sTD2DInputs[0], vUV.st);
    float l = clamp(luma(r.rgb), 0.0, 1.0);
    vec3 pal = mix(u_color1, u_color2, smoothstep(0.05, 0.9, l)) * (0.25 + 1.1 * l);
    vec3 col = mix(r.rgb, pal, clamp(u_tono, 0.0, 1.0));
    col *= u_intensity * (1.0 + 0.6 * clamp(u_bass, 0.0, 1.0));
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
