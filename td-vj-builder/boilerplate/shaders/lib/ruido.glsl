// ruido.glsl — LIBRERIA DE SHADERS de la plantilla (Issue #17). Uso en un shader:
//     #include </project2/shader_lib/ruido>
// Hash sin seno (Dave Hoskins, "Hash without Sine", MIT): con fract(sin(dot(...)) * 43758.5) el ruido salia en
// CUADROS en la RTX 2060 (2026-12-01). Todo devuelve 0-1 salvo lo que diga lo contrario.

#ifndef TDVJ_RUIDO
#define TDVJ_RUIDO

float hash12(vec2 p)
{
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

vec2 hash22(vec2 p)
{
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

float hash13(vec3 p3)
{
    p3 = fract(p3 * 0.1031);
    p3 += dot(p3, p3.zyx + 31.32);
    return fract((p3.x + p3.y) * p3.z);
}

// ruido de valor 2D suave
float ruido(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x),
               mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}

// ruido de valor 3D (p.z = tiempo: anima sin "deslizar")
float ruido3(vec3 p)
{
    vec3 i = floor(p), f = fract(p);
    vec3 u = f * f * (3.0 - 2.0 * f);
    float a = mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), u.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), u.x), u.y);
    float b = mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), u.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), u.x), u.y);
    return mix(a, b, u.z);
}

// fbm: varias octavas de ruido (octavas 1-8)
float fbm(vec2 p, int octavas)
{
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 8; i++) {
        if (i >= octavas) break;
        v += a * ruido(p);
        p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.1;
        a *= 0.5;
    }
    return v;
}

// voronoi: x = distancia a la celda mas cercana (F1), y = segunda (F2). Busca 5x5 vecinos (con 3x3 F2 se corta en franjas).
vec2 voronoi(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    float d1 = 8.0, d2 = 8.0;
    for (int y = -2; y <= 2; y++)
        for (int x = -2; x <= 2; x++) {
            vec2 g = vec2(x, y);
            float d = length(g + hash22(i + g) - f);
            if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
        }
    return vec2(d1, d2);
}

#endif
