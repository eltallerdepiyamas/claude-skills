// slitscan.glsl — SLITSCAN / VORTICE TEMPORAL: cada parte de la pantalla muestra un momento distinto.
// Cableado (lo arma setup.py):
//   camaras / patron propio (slit_fuente.glsl) -> memoria (Texture 3D TOP, 60 cuadros a media resolucion)
//   mapa de tiempo (slit_mapa.glsl: vertical, horizontal, radial con torsion = vortice, reloj, ruido, cuadros)
//   memoria + mapa -> tiempo (Time Machine TOP) -> este shader: saturacion, tinte de la paleta por edad, mezcla
// Idea del slit-scan clasico y del program "Temporal Vortex" de la libreria comunitaria del Videomancer; codigo propio.
uniform vec2  u_res;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel
uniform float u_tono;        // S4 tono de la paleta (para el tinte)
uniform float u_croma;       // saturacion (0.5 = como entra)
uniform float u_tinte;       // cuanto se pinta con la paleta segun la edad
uniform float u_ciclo;
uniform float u_brillo;
uniform float u_mezcla;      // 0 = la fuente sin tocar · 1 = slitscan
out vec4 fragColor;

vec3 paleta(float x) {
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

void main() {
    vec2 uv = vUV.st;
    vec3 wet = texture(sTD2DInputs[0], uv).rgb;
    float edad = 1.0 - texture(sTD2DInputs[1], uv).r;
    vec3 dry = texture(sTD2DInputs[2], uv).rgb;
    float y = dot(wet, vec3(0.299, 0.587, 0.114));
    vec3 col = mix(vec3(y), wet, u_croma * 2.0);
    col = mix(col, y * paleta(u_tono + u_ciclo * edad) * 1.7, u_tinte);
    col = mix(dry, clamp(col * u_brillo, 0.0, 1.5), u_mezcla);
    fragColor = TDOutputSwizzle(vec4(col * u_intensity, 1.0));
}
