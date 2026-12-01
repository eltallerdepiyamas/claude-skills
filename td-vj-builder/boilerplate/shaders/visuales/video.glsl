// video.glsl: el video del artista como visual. Lo llena a 16:9, lo acerca, sube contraste y lo tine con la paleta.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform vec3  u_color1;      // naranja
uniform vec3  u_color2;      // ocre
uniform vec3  u_color3;      // magenta
uniform vec3  u_color4;      // morado
uniform float u_intensity;   // 1 brillo
uniform float u_zoom;        // 3 acercamiento
uniform float u_tinte;       // 4 0 = color original, 1 = paleta del show
uniform float u_contraste;   // 5
uniform float u_grano;       // extra
uniform float u_mid;         // medios (audio)
uniform float u_golpe;       // kick suavizado (sube seco, baja ~0.25 s)
uniform float u_a_golpe;     // AUDIO: el kick abre la luz
uniform float u_a_empuje;    // AUDIO: el kick acerca la imagen
uniform float u_a_pulso;     // AUDIO: en el golpe brinca hacia la paleta
uniform float u_a_calor;     // AUDIO: los medios ondulan la imagen
out vec4 fragColor;
float hash21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main() {
    vec2 uv = vUV.st;
    vec2 src = uTD2DInfos[0].res.zw;
    float a = (u_res.x / u_res.y) / max(src.x / max(src.y, 1.0), 0.01);       // llenar el cuadro, sin barras
    vec2 s = uv - 0.5;
    float g = clamp(u_golpe, 0.0, 1.5);
    s = (a > 1.0 ? vec2(s.x, s.y / a) : vec2(s.x * a, s.y)) / (max(u_zoom, 1.0) * (1.0 + 0.09 * u_a_empuje * g)) + 0.5;
    s.x += sin(s.y * 18.0 + u_time * 2.3) * 0.006 * u_a_calor * (0.3 + u_mid);       // aire caliente con los medios
    s.y += sin(s.x * 11.0 - u_time * 1.7) * 0.004 * u_a_calor * (0.3 + u_mid);
    vec3 c = texture(sTD2DInputs[0], clamp(s, 0.001, 0.999)).rgb;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    c = mix(c, c * c * (3.0 - 2.0 * c), u_contraste);
    l = mix(l, l * l * (3.0 - 2.0 * l), u_contraste);
    vec3 p = mix(vec3(0.0), u_color4, smoothstep(0.02, 0.25, l));
    p = mix(p, u_color3 * 0.9, smoothstep(0.22, 0.48, l));
    p = mix(p, u_color1, smoothstep(0.45, 0.70, l));
    p = mix(p, u_color2 * 1.1, smoothstep(0.68, 0.92, l));
    c = mix(c, p, clamp(u_tinte + u_a_pulso * g, 0.0, 1.0));
    c = max(c * u_intensity * (1.0 + 0.06 * u_bass), 0.0);
    float k = 1.2 * u_a_golpe * min(g, 1.0);
    c = c * (1.0 + k) / (1.0 + k * c);                    // golpe: abre sombras y medios, las luces no se queman
    c += (hash21(gl_FragCoord.xy + fract(u_time) * 311.0) - 0.5) * 0.10 * u_grano;
    fragColor = TDOutputSwizzle(vec4(max(c, 0.0), 1.0));
}
