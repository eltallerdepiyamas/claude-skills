// color.glsl — LIBRERIA DE SHADERS de la plantilla (Issue #17): utilidades de color que respetan la regla del rig
// (el color sale de la PALETA del show, nunca hue ni RGB a mano).
//     #include </project2/shader_lib/color>
// La paleta llega como uniforms uColor1..5 (layout_core / tdvj_core la ponen); aqui se pasan como argumentos.

#ifndef TDVJ_COLOR
#define TDVJ_COLOR

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

// color i (0-4, da la vuelta) de una paleta de 5
vec3 paleta5(float i, vec3 c1, vec3 c2, vec3 c3, vec3 c4, vec3 c5)
{
    i = mod(floor(i), 5.0);
    if (i < 0.5) return c1;
    if (i < 1.5) return c2;
    if (i < 2.5) return c3;
    if (i < 3.5) return c4;
    return c5;
}

// recorrido continuo por la paleta (t 0-1 da la vuelta completa, sin saltos)
vec3 paleta5Suave(float t, vec3 c1, vec3 c2, vec3 c3, vec3 c4, vec3 c5)
{
    float x = fract(t) * 5.0;
    float i = floor(x);
    return mix(paleta5(i, c1, c2, c3, c4, c5), paleta5(i + 1.0, c1, c2, c3, c4, c5), smoothstep(0.0, 1.0, fract(x)));
}

// tenir una imagen con un color de la paleta segun su luz (el "tinte del album" de las escenas)
vec3 tenir(vec3 img, vec3 color, float cuanto)
{
    return mix(img, color * (0.35 + 1.3 * luma(img)), clamp(cuanto, 0.0, 1.0) * 0.75);
}

// mapa de gradiente: la luz de la imagen recorre dos colores (sombra -> luz)
vec3 duotono(vec3 img, vec3 sombra, vec3 luz) { return mix(sombra, luz, smoothstep(0.05, 0.95, luma(img))); }

#endif
