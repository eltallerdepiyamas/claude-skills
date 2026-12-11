// rutt_etra.glsl — RUTT/ETRA (modulo lzx_rutt_etra): acabado. Las lineas llegan dibujadas del Render TOP rutt_render
// (GLSL MAT con modulos/lzx_rutt_etra/rutt_vert.glsl + rutt_frag.glsl). Aqui solo: fondo (la entrada detras de las
// lineas), estela (feedback con zoom / giro / corrimiento de color, cantidad < 1) y nivel.
// Entradas: 0 = las lineas · 1 = imagen anterior (feedback) · 2 = la entrada (camara / escena / MAINBOW).
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;   // S1 nivel (fader MASTER)
uniform float u_speed;       // S2 velocidad general (scroll y giro solo: se acumulan en el CHOP mov)
uniform float u_relieve;     // S3 relieve (lo usa el GLSL MAT)
uniform float u_tono;        // S4 tono de la paleta (lo usa el GLSL MAT)
uniform float u_lineas;      // S5 numero de lineas (lo usa el Copy SOP)
uniform vec4  u_fb;          // cantidad, zoom, giro, corrimiento de color
uniform vec4  u_post;        // fondo, -, -, -
out vec4 fragColor;

vec2  rot2(vec2 p, float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c) * p; }
float luma(vec3 c)          { return dot(c, vec3(0.299, 0.587, 0.114)); }

void main() {
    vec2 uv = vUV.st;
    vec4 lin = texture(sTD2DInputs[0], uv);
    vec2 q = rot2(uv - 0.5, u_fb.z) / max(u_fb.y, 0.01) + 0.5;
    vec4 prev = texture(sTD2DInputs[1], q);
    vec3 fondo = texture(sTD2DInputs[2], uv).rgb * u_post.x;

    vec3 col = lin.rgb + fondo * (1.0 - lin.a);
    vec3 pr = mix(prev.rgb, prev.gbr, u_fb.w);
    col = col + pr * u_fb.x * (1.0 - clamp(luma(col) * 1.5, 0., 1.));
    // los del contrato que se usan fuera (MAT / SOP / CHOP): se leen aqui en cero para que el GLSL no avise
    col += 0.0 * (u_speed + u_relieve + u_tono + u_lineas + u_bass + u_time + u_res.x + u_color1.r + u_color2.r + u_color3.r);

    fragColor = TDOutputSwizzle(vec4(clamp(col * u_intensity, 0., 1.), 1.0));
}
