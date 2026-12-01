// howler_fx.frag — Howler como FX: entra video externo, sale "tejido" por feedback por linea.
// Entradas: sTD2DInputs[0] = source (lo que procesa), sTD2DInputs[1] = feedback (cuadro anterior).
// Idea: la LUMA del source es la seed; el patch de feedback+warp (como el Howler visual) teje una
// mascara de luminancia sobre esa seed; la salida mezcla el source original con el source modulado
// por esa mascara. Asi se conserva el color (uTinte = 0) o se vira a la tinta del album (uTinte = 1).
uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float uMezcla;       // 1 intensidad · seco <-> tejido
uniform float uSpeed;        // 2 velocidad  · warp temporal
uniform float uWarpdepth;    // 3 distorsion · profundidad del warp
uniform float uTinte;        // 4 color      · 0 color del source · 1 tinta del album
uniform float uWarpfreq;     // 5 firma      · frecuencia del warp
uniform float uDecay;        // extra · retencion del feedback
uniform float uWarpphase;    // extra · fase del warp
uniform float uSeedinject;   // extra · ancho de entrada de seed (bordes verticales)
uniform vec3  uTinta;
uniform vec3  uPapel;
out vec4 fragColor;

#define TAU 6.28318530718

float luma(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)); }

void main(){
    vec2 uv = vUV.st;
    float asp = uResolution.x / max(uResolution.y, 1.0);

    // SEED = luma del video externo (posterizada muy suave para que el feedback agarre bordes)
    vec4 src = texture(sTD2DInputs[0], uv);
    float sd = luma(src.rgb);

    // Feedback por linea: muestrea el cuadro anterior en (uv.x + warp, uv.y - 1/res.y)
    float wf = max(uWarpfreq, 0.1);
    float t  = uTime * uSpeed * 0.3;
    float warp = (uWarpdepth * (0.6 + 0.4 * uEnergy)) *
                 sin(TAU * (uv.y * wf + uWarpphase + t * 0.25));
    vec2 prevUV = vec2(fract(uv.x + warp / asp), uv.y - 1.0 / uResolution.y);
    float prev = texture(sTD2DInputs[1], prevUV).r;   // la mascara se guarda en R

    // Howler puro: prev decae + piso de seed (evita que tarde ~18s en llenarse)
    // La seed entra por el borde inferior de ancho uSeedinject.
    float inj = clamp(uSeedinject, 0.02, 0.9);
    float border = smoothstep(0.0, inj, uv.y);
    float mask = mix(prev * uDecay + sd * 0.25, sd, 1.0 - border);

    // Salida en color: mezcla seco (src) con source modulado por la mascara.
    // uTinte = 0: preserva color del source (modula brillo); uTinte = 1: vira hacia uTinta del album.
    vec3 tejido_src = src.rgb * (0.3 + 0.7 * mask);                 // source tejido
    vec3 tejido_alb = mix(uPapel, uTinta, mask);                     // paleta del album
    vec3 tejido = mix(tejido_src, tejido_alb, clamp(uTinte, 0.0, 1.0));
    vec3 col = mix(src.rgb, tejido, clamp(uMezcla, 0.0, 1.0));

    // El feedback guarda la mascara en R para la siguiente iteracion.
    fragColor = TDOutputSwizzle(vec4(col, mask));
}
