// ejemplo_ondas.frag — FX traducido de ISF con tools/isf/isf_a_td.py (ejemplo_ondas.fs)
// Credito: El Taller de Piyamas (ejemplo para probar tools/isf/isf_a_td.py)
// Licencia: MIT
// Descripcion: Ondas: desplaza la imagen con ondas y la tine; ejemplo ISF de prueba

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float amount;
uniform float speed;
uniform float frequency;
uniform float invert_f;
uniform vec3  tint_rgb;
uniform float uLibre1;   // slot sin uso (el ISF tenia menos de 5 numericos)
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

void main()
{
    vec2 uv = vUV.st;
    float w = sin(uv.y * frequency + uTime * speed) * 0.02 * amount;
    vec4 c = texture(sTD2DInputs[0], uv + vec2(w, 0.0));
    vec2 px = 1.0 / uResolution;
    vec4 borde = abs(texture(sTD2DInputs[0], uv + px) - texture(sTD2DInputs[0], vUV.st));
    c.rgb = mix(c.rgb, c.rgb * vec4(tint_rgb, 1.0).rgb + borde.rgb, amount);
    if ((invert_f > 0.5))
        c.rgb = 1.0 - c.rgb;
    fragColor = c;
}
