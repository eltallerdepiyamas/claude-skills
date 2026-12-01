// sandin_ip.glsl — recreacion del Sandin Image Processor (Dan Sandin, 1973) como visual generativo.
// Sandin IP: procesador analogico modular, senales 0-1V; su firma es el COLORIZER POR BANDAS DE LUMA
// (keyers encadenados sobre una luma, cada banda recibe una tinta plana, estilo Jones/Paik-Abe).
// Como el boilerplate no tiene camara, la fuente es una seed estilo "video arte 70s":
//   rampa radial → oscilador FM → wavefolder suave → keyer por bandas → colorizer de paleta.
// Receta en el recetario: 35 + 36 + 37 + 38 (nucleo de la seccion G).
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_low;
uniform float u_mid;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;      // fondo
uniform float u_intensity;   // S1: nivel (gain del output)
uniform float u_speed;       // S2: velocidad de scroll de la rampa
uniform float u_fold;        // S3: pliegues del wavefolder (0..6)
uniform float u_tono;        // S4: cruce de paleta
uniform float u_bandas;      // S5 FIRMA: numero de bandas del colorizer (2..8)
uniform float u_softness;    // extra: suavidad del keyer (0.005..0.1)
uniform float u_rotspeed;    // extra: rotacion del campo
uniform float u_warp;        // extra: desplazamiento no lineal
out vec4 fragColor;

#define TAU 6.28318530718

// --- modulos LZX inline (del vsynth_core) ---
float oscSin(float r, float f, float ph){ return 0.5 + 0.5 * sin(TAU * (r * f + ph)); }
float fold(float x, float n){ return abs(fract(x * n * 0.5) * 2.0 - 1.0); }  // wavefolder Stairs
float keySoft(float x, float th, float s){ return smoothstep(th - s, th + s, x); }

// colorizer por bandas estilo Jones/Sandin: N bandas de luma reciben tintas alternas (c1, c2, c1, c2...)
// `cross` corre los umbrales (0.5 = parejo; <0.5 mas banda c2; >0.5 mas banda c1).
vec3 colorizeBands(float lum, float n, vec3 bg, vec3 c1, vec3 c2, float soft, float cross){
    vec3 col = bg;
    // offset de umbrales por el "tono"
    float off = (cross - 0.5) * 0.5;      // -0.25..+0.25
    for (int i = 1; i < 9; i++){
        if (float(i) >= n) break;
        float th = clamp(float(i) / n + off, 0.02, 0.98);
        float k = keySoft(lum, th, soft);
        vec3 tint = (float(i & 1) > 0.5) ? c1 : c2;
        col = mix(col, tint, k);
    }
    return col;
}

void main(){
    vec2 uv = vUV.st;
    float aspect = u_res.x / u_res.y;
    vec2 p = uv - 0.5;
    p.x *= aspect;

    // rotacion lenta del campo (Navigator)
    float a = u_time * u_rotspeed * 0.1;
    mat2 R = mat2(cos(a), -sin(a), sin(a), cos(a));
    p = R * p;

    // rampa radial (Angles) con warp no lineal por u_warp (+ bajos)
    float r = length(p) * 1.41421;
    r += u_warp * sin(TAU * p.x * 2.0 + u_time) * 0.15 * (0.5 + u_low);

    // oscilador FM: frecuencia = 4 + 12 bajos; scrolla con speed
    float t = u_time * u_speed * 0.25;
    float osc = oscSin(r, 4.0 + 12.0 * u_low, t);

    // mezcla rampa + oscilador en una luma
    float lum = clamp(0.5 * (fract(r - t) + osc), 0.0, 1.0);

    // wavefolder Stairs: multiplica el numero de bandas del material
    float nf = clamp(u_fold, 0.0, 6.0);
    lum = mix(lum, fold(lum, 1.0 + nf), smoothstep(0.0, 1.0, nf));

    // kick: sube temporalmente la banda (desplaza umbrales = "salto de banda" Jones)
    lum = clamp(lum + u_kick * 0.08, 0.0, 1.0);

    // gain final (centrado: 1.0 = unidad, controla contraste suave sin saturar)
    lum = clamp(0.5 + (lum - 0.5) * (0.4 + u_intensity), 0.0, 1.0);

    // colorizer por bandas (el corazon Sandin/Jones)
    vec3 col = colorizeBands(lum, clamp(u_bandas, 2.0, 8.0), u_color3, u_color1, u_color2,
                             clamp(u_softness, 0.005, 0.2), clamp(u_tono, 0.05, 0.95));

    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
