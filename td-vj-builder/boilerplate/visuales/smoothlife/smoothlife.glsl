// smoothlife.glsl — SMOOTHLIFE: organismos que nacen, se mueven y se dividen (juego de la vida continuo).
// Cableado (lo arma setup.py):
//   semilla (manchas) -> feedback1 <-> vida (smoothlife_sim.glsl, 360 lineas: r = vida, g = estela)
//   vida -> este shader: borde suave, relieve con luz falsa, estela y color de la PALETA
uniform vec2  u_res;
uniform float u_bass;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel
uniform float u_tono;        // S4 tono de la paleta
uniform float u_ciclo;
uniform float u_estela;
uniform float u_relieve;
uniform float u_borde;
out vec4 fragColor;

vec3 paleta(float x) {
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(u_color1, u_color2, x);
    if (x < 2.0) return mix(u_color2, u_color3, x - 1.0);
    return mix(u_color3, u_color1, x - 2.0);
}

void main() {
    vec2 uv = vUV.st;
    vec2 px = 1.0 / vec2(textureSize(sTD2DInputs[0], 0));
    vec2 t = texture(sTD2DInputs[0], uv).rg;
    float f = t.r;
    vec2 g = vec2(texture(sTD2DInputs[0], uv + vec2(px.x, 0.0)).r - texture(sTD2DInputs[0], uv - vec2(px.x, 0.0)).r,
                  texture(sTD2DInputs[0], uv + vec2(0.0, px.y)).r - texture(sTD2DInputs[0], uv - vec2(0.0, px.y)).r);
    float v = smoothstep(0.3, 0.6, f);
    vec3 nrm = normalize(vec3(-g * (1.0 + 10.0 * u_relieve), 1.0));
    float luz = clamp(dot(nrm, normalize(vec3(-0.5, 0.6, 0.6))), 0.0, 1.0);
    vec3 col = paleta(u_tono + u_ciclo * 0.5 * f) * v * mix(1.0, 0.35 + 1.1 * luz, u_relieve) * (1.0 + 0.4 * u_bass);
    col += paleta(u_tono + 0.33 + u_ciclo * 0.3 * t.g) * 0.45 * u_estela * clamp(t.g - v, 0.0, 1.0);
    col += vec3(1.0) * u_borde * smoothstep(0.08, 0.3, length(g)) * v;
    fragColor = TDOutputSwizzle(vec4(col * u_intensity, 1.0));
}
