/*{
    "CREDIT": "El Taller de Piyamas (ejemplo para probar tools/isf/isf_a_td.py)",
    "LICENSE": "MIT",
    "DESCRIPTION": "Ondas: desplaza la imagen con ondas y la tine; ejemplo ISF de prueba",
    "CATEGORIES": ["Distortion Effect"],
    "ISFVSN": "2",
    "INPUTS": [
        { "NAME": "inputImage", "TYPE": "image" },
        { "NAME": "amount", "LABEL": "Cantidad", "TYPE": "float", "MIN": 0.0, "MAX": 1.0, "DEFAULT": 0.5 },
        { "NAME": "speed", "LABEL": "Velocidad", "TYPE": "float", "MIN": 0.0, "MAX": 4.0, "DEFAULT": 1.0 },
        { "NAME": "frequency", "LABEL": "Frecuencia", "TYPE": "float", "MIN": 1.0, "MAX": 60.0, "DEFAULT": 12.0 },
        { "NAME": "invert", "LABEL": "Invertir", "TYPE": "bool", "DEFAULT": false },
        { "NAME": "tint", "LABEL": "Tinte", "TYPE": "color", "DEFAULT": [1.0, 0.4, 0.2, 1.0] }
    ]
}*/

void main()
{
    vec2 uv = isf_FragNormCoord;
    float w = sin(uv.y * frequency + TIME * speed) * 0.02 * amount;
    vec4 c = IMG_NORM_PIXEL(inputImage, uv + vec2(w, 0.0));
    vec2 px = 1.0 / RENDERSIZE;
    vec4 borde = abs(IMG_NORM_PIXEL(inputImage, uv + px) - IMG_THIS_PIXEL(inputImage));
    c.rgb = mix(c.rgb, c.rgb * tint.rgb + borde.rgb, amount);
    if (invert)
        c.rgb = 1.0 - c.rgb;
    gl_FragColor = c;
}
