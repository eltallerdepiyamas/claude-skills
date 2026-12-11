// slit_fuente.glsl — SLITSCAN, paso 1: lo que entra a la memoria (las CAMARAS o un patron propio que se mueve).
uniform vec2  u_res;
uniform float u_fase;
uniform float u_haycam;
uniform float u_fuente;      // 0 patron propio · 1 camaras
uniform float u_detalle;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
out vec4 fragColor;

void main() {
    vec2 uv = vUV.st;
    vec3 col;
    if (u_fuente > 0.5 && u_haycam > 0.5) col = texture(sTD2DInputs[0], uv).rgb;
    else {
        vec2 p = (uv - 0.5) * vec2(u_res.x / u_res.y, 1.0);
        float t = u_fase;
        float n = 2.0 + floor(u_detalle * 10.0);
        float barras = step(0.5, fract(p.x * n * 0.5 + 0.15 * t));
        col = u_color3 * 0.18 * barras;
        vec2 c = vec2(0.6 * sin(t * 0.7), 0.32 * sin(t * 1.13));
        col = mix(col, u_color1, smoothstep(0.24, 0.22, length(p - c)));
        float a = t * 0.5;
        vec2 q = mat2(cos(a), -sin(a), sin(a), cos(a)) * p;
        col = mix(col, u_color2, smoothstep(0.035, 0.025, abs(q.y)) * step(abs(q.x), 0.7));
        vec2 c2 = vec2(0.75 * cos(t * 0.43), 0.38 * sin(t * 0.9 + 1.0));
        vec2 d = abs(p - c2);
        col = mix(col, vec3(1.0), step(max(d.x, d.y), 0.07));
    }
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
