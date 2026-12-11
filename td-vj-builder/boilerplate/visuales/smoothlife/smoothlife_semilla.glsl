// smoothlife_semilla.glsl — manchas al azar para SEMBRAR la simulacion (entra al Feedback TOP al dar reset).
#include </project2/shader_lib/ruido>
uniform float u_time;
uniform float u_radio;
out vec4 fragColor;

void main() {
    float paso = u_radio * 3.0;                         // discos del tamano de un organismo, en una de cada tres celdas
    vec2 celda = floor(gl_FragCoord.xy / paso);
    vec2 h = hash22(celda + floor(fract(u_time * 0.137) * 400.0));
    vec2 centro = (celda + 0.3 + 0.4 * h) * paso;
    float v = step(h.x + h.y, 0.75) * step(length(gl_FragCoord.xy - centro), u_radio);
    fragColor = TDOutputSwizzle(vec4(v, v, 0.0, 1.0));
}
