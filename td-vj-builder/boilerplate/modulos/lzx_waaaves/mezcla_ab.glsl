// mezcla_ab.glsl — WAAAVES (modulo lzx_waaaves): la FUENTE. Mezcla la entrada A y la B antes del bucle.
// Entradas: 0 = A (desenfocada) · 1 = B (desenfocada). Sale a la entrada 0 del bucle (glsl1, waaaves.glsl).
uniform vec4 u_mez;          // modo (0 cruce, 1 B en lo oscuro de A, 2 suma, 3 diferencia, 4 multiplica), mezcla, cambiar A/B, -
out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

void main() {
    vec2 uv = vUV.st;
    vec3 a = texture(sTD2DInputs[0], uv).rgb;
    vec3 b = texture(sTD2DInputs[1], uv).rgb;
    if (u_mez.z > 0.5) { vec3 t = a; a = b; b = t; }
    int modo = int(u_mez.x + 0.5);
    float x = u_mez.y;
    vec3 src;
    if (modo == 1)      src = mix(a, b, x * (1.0 - smoothstep(0.25, 0.5, luma(a))));
    else if (modo == 2) src = a + b * x;
    else if (modo == 3) src = abs(a - b * x);
    else if (modo == 4) src = a * mix(vec3(1.0), b, x);
    else                src = mix(a, b, x);
    fragColor = TDOutputSwizzle(vec4(clamp(src, 0.0, 1.0), 1.0));
}
