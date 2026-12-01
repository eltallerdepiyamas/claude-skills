// formas.glsl — LIBRERIA DE SHADERS de la plantilla (Issue #17): campos de distancia 2D (SDF) y operadores.
//     #include </project2/shader_lib/formas>
// Formulas clasicas de Inigo Quilez (iquilezles.org/articles/distfunctions2d, MIT) escritas aqui.
// Convencion: p centrado en 0, distancia negativa = adentro. Para dibujar: 1.0 - smoothstep(-px, px, d).

#ifndef TDVJ_FORMAS
#define TDVJ_FORMAS

mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }

float sdCirculo(vec2 p, float r) { return length(p) - r; }

float sdCaja(vec2 p, vec2 b)
{
    vec2 d = abs(p) - b;
    return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}

float sdCajaRedonda(vec2 p, vec2 b, float r) { return sdCaja(p, b - r) - r; }

float sdSegmento(vec2 p, vec2 a, vec2 b)
{
    vec2 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h);
}

float sdTriangulo(vec2 p, float r)          // equilatero
{
    const float k = 1.7320508;
    p.x = abs(p.x) - r;
    p.y = p.y + r / k;
    if (p.x + k * p.y > 0.0) p = vec2(p.x - k * p.y, -k * p.x - p.y) / 2.0;
    p.x -= clamp(p.x, -2.0 * r, 0.0);
    return -length(p) * sign(p.y);
}

float sdHexagono(vec2 p, float r)
{
    const vec3 k = vec3(-0.866025404, 0.5, 0.577350269);
    p = abs(p);
    p -= 2.0 * min(dot(k.xy, p), 0.0) * k.xy;
    p -= vec2(clamp(p.x, -k.z * r, k.z * r), r);
    return length(p) * sign(p.y);
}

float sdAnillo(vec2 p, float r, float grosor) { return abs(length(p) - r) - grosor; }

// operadores booleanos suaves (k = suavidad en unidades de distancia)
float opUnionSuave(float a, float b, float k)
{
    float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
    return mix(b, a, h) - k * h * (1.0 - h);
}

float opRestaSuave(float a, float b, float k)        // a menos b
{
    float h = clamp(0.5 - 0.5 * (a + b) / k, 0.0, 1.0);
    return mix(a, -b, h) + k * h * (1.0 - h);
}

float opInterseccionSuave(float a, float b, float k)
{
    float h = clamp(0.5 - 0.5 * (b - a) / k, 0.0, 1.0);
    return mix(b, a, h) + k * h * (1.0 - h);
}

// repetir el espacio cada 'c' (rejillas de formas sin loops)
vec2 opRepetir(vec2 p, vec2 c) { return p - c * floor(p / c + 0.5); }

// dibujar una distancia con borde suave de 'px' pixeles (px = 1.0 / alto en pixeles)
float relleno(float d, float px) { return 1.0 - smoothstep(-px, px, d); }
float contorno(float d, float grosor, float px) { return 1.0 - smoothstep(grosor - px, grosor + px, abs(d)); }

#endif
