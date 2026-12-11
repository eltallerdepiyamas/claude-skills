// golpe_mano.frag — GOLPES DE MANO del MIDI Mix (2026-12-02): una etapa ligera en cada capa, antes de la MEZCLA
// (/project1/mano_visual y /project1/mano_cctv, los arma builders/herramientas/setup_midimix_botones.py).
// Apretado = se ve; al soltar se quita; doble toque = se queda. En 0 deja pasar la imagen tal cual.
//   uGlitch  0-1  bloques corridos + separacion de canales + cortes de linea (cambia unas 12 veces por segundo)
//   uInvert  0/1  invertir la capa
//   uEstrobo 0/1  la capa parpadea a negro (uVel = destellos por segundo)
//   sTD2DInputs[0] = la capa (visual o CCTV)
#include </project2/shader_lib/ruido>

uniform float uTime;
uniform float uGlitch;
uniform float uInvert;
uniform float uEstrobo;
uniform float uVel;
out vec4 fragColor;

void main() {
    vec2 uv = vUV.st;
    vec4 col;
    if (uGlitch > 0.001) {
        float paso = floor(uTime * 12.0);                       // el patron salta, no se arrastra
        float filas = mix(6.0, 40.0, hash12(vec2(paso, 3.1)));
        float fila = floor(uv.y * filas);
        float r = hash12(vec2(fila, paso));
        float corre = step(1.0 - uGlitch * 0.6, r) * (hash12(vec2(fila, paso + 7.0)) - 0.5) * 0.35 * uGlitch;
        // bloques: una rejilla gruesa donde algunos cuadros toman pixeles de otro lado
        vec2 celda = floor(uv * vec2(16.0, 9.0));
        float b = hash12(celda + paso * 1.7);
        vec2 salto = (hash22(celda + paso) - 0.5) * 0.12 * step(1.0 - uGlitch * 0.35, b);
        vec2 q = vec2(fract(uv.x + corre), uv.y) + salto;
        float sep = 0.012 * uGlitch * (0.5 + hash12(vec2(paso, fila)));
        col = texture(sTD2DInputs[0], q);
        col.r = texture(sTD2DInputs[0], q + vec2(sep, 0.0)).r;
        col.b = texture(sTD2DInputs[0], q - vec2(sep, 0.0)).b;
        // cortes de linea finos
        float linea = step(0.985 - 0.04 * uGlitch, hash12(vec2(floor(uv.y * 270.0), paso)));
        col.rgb = mix(col.rgb, col.rgb * 0.15, linea * uGlitch);
    } else {
        col = texture(sTD2DInputs[0], uv);
    }
    if (uInvert > 0.5) {
        col.rgb = vec3(1.0) - col.rgb;
    }
    if (uEstrobo > 0.5) {
        float on = step(0.5, fract(uTime * max(uVel, 0.5)));
        col.rgb *= on;
    }
    fragColor = TDOutputSwizzle(col);
}
