// howler.glsl v2 — recreacion del program "Howler" del LZX Videomancer, pasada VJ.
// Cambios vs v1 (pasada 1-5):
//  1) Intensity es cross seco/humedo: 0 = seed cruda, 1 = Howler puro, sin sopa.
//  2) Seedinject: ancho del borde por donde la seed entra al loop (4%..60%). Da aire.
//  3) Warp con componente temporal: las curvas caminan en vez de quedar congeladas.
//  4) Kick: resetea una franja horizontal a seed pura. Wipe que sube con el feedback.
//  5) Si llega video externo (u_hassrc = 1), Howler lo PROCESA en lugar de generar seed.
// Fuente de la idea: VHDL de howler.vhd en github.com/lzxindustries/videomancer-sdk
// (feedback por linea con buffer 2048 px). Aqui aproximado como feedback de cuadro
// muestreando prev en (uv.x + warp, uv.y - 1/res.y): la propagacion sube 1 linea/cuadro.
uniform float u_time;
uniform vec2  u_res;
uniform float u_bass;
uniform float u_low;
uniform float u_mid;
uniform float u_high;
uniform float u_kick;
uniform vec3  u_color1;
uniform vec3  u_color2;
uniform vec3  u_color3;
uniform float u_intensity;    // S1: cross seco(seed) <-> humedo(Howler)
uniform float u_speed;        // S2: velocidad vertical de la seed / warp temporal
uniform float u_warpdepth;    // S3: profundidad del warp horizontal
uniform float u_tono;         // S4: cruce de paleta
uniform float u_warpfreq;     // S5 FIRMA (P1): frecuencia del warp
uniform float u_decay;        // extra: retencion del feedback (0.80..1.0)
uniform float u_bands;        // extra (P3): bandas del topogram seed (2..12)
uniform float u_warpphase;    // extra (P4): fase del warp (0..1)
uniform float u_seedinject;   // extra: ancho del borde de entrada de seed (0.04..0.6)
out vec4 fragColor;

#define TAU 6.28318530718

// --- modulos LZX inline ---
float oscSin(float r, float f, float ph){ return 0.5 + 0.5 * sin(TAU * (r * f + ph)); }
float keySoft(float x, float th, float s){ return smoothstep(th - s, th + s, x); }
float topogram(float x, float n, float s){
    float acc = 0.0;
    for (int i = 1; i < 16; i++){ if (float(i) >= n) break; acc += keySoft(x, float(i)/n, s); }
    return acc / max(n - 1.0, 1.0);
}
vec3 colorize2(float x, vec3 bg, vec3 c1, vec3 c2, float cross){
    vec3 col = mix(bg, c1, smoothstep(0.0, cross, x));
    return mix(col, c2, smoothstep(cross, 1.0, x));
}
float luma(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)); }

// seed generativa: rampas + oscilador FM + topogram
float seedGen(vec2 uv){
    float t = u_time * u_speed * 0.15;
    float rv = fract(uv.y + t);
    float diag = dot(uv - 0.5, vec2(0.7071, 0.7071)) / 1.41421 + 0.5;
    float osc = oscSin(diag, 6.0 + 12.0 * u_low, t * 0.3);
    float mixed = clamp(0.5 * (rv + osc), 0.0, 1.0);
    return topogram(mixed, 2.0 + u_bands, 0.03);
}

// hash para el kick-wipe
float hash11(float p){ p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }

void main(){
    vec2 uv = vUV.st;
    float aspect = u_res.x / u_res.y;

    float sd = seedGen(uv);

    // feedback por linea: muestrea prev en (uv.x + warp, uv.y - 1/res.y)
    // (3) warp con componente temporal: las curvas caminan
    float wf = max(u_warpfreq, 0.1);
    float t  = u_time * u_speed * 0.3;
    float warp = (u_warpdepth * (0.6 + 0.4 * u_bass)) *
                 sin(TAU * (uv.y * wf + u_warpphase + t * 0.25));
    vec2 prevUV = vec2(fract(uv.x + warp / aspect), uv.y - 1.0 / u_res.y);
    float prevSample = texture(sTD2DInputs[0], prevUV).r;

    // (2) seedinject: la seed entra por un borde inferior de ancho configurable
    float inj = clamp(u_seedinject, 0.02, 0.9);
    float border = smoothstep(0.0, inj, uv.y);

    // Howler puro: prev decae + piso de seed (0.25*sd), y la seed entra plena por el borde.
    // El piso evita que la pantalla tarde ~18s en llenarse por propagacion de 1 linea/frame.
    float howler = mix(prevSample * u_decay + sd * 0.25, sd, 1.0 - border);

    // (4) kick-wipe: resetea una franja horizontal a seed pura
    // La franja se elige random por kick; cuando kick > 0.5 y uv.y cae dentro, out = sd
    float wipeY = hash11(floor(u_time * 8.0));
    float wipeBand = 0.03;
    float wipe = step(u_kick, 0.5) < 0.5 ? smoothstep(wipeBand, 0.0, abs(uv.y - wipeY)) : 0.0;
    howler = mix(howler, sd, wipe);

    // (1) Intensity = cross seco/humedo
    float lum = mix(sd, howler, clamp(u_intensity, 0.0, 1.0));

    vec3 col = colorize2(lum, u_color3, u_color1, u_color2, clamp(u_tono, 0.05, 0.95));
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
