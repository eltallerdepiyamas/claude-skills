// rutt_vert.glsl — RUTT/ETRA (modulo lzx_rutt_etra), vertex shader del GLSL MAT rutt_mat.
// Cada linea de barrido es una cinta delgada (grid de 2 filas x N puntos, copiada una vez por linea).
// El brillo de la entrada LEVANTA la linea: plano (sube en la pantalla, como el aparato de 1973) o hacia la camara (3D).
// El ancho va en pixeles de pantalla: TD no da ancho de linea a un GLSL MAT, asi que la cinta se abre aqui,
// perpendicular a la linea ya proyectada. Reconstruccion inspirada en el Rutt/Etra Scan Processor; no es el circuito.
#include </project2/shader_lib/ruido>

uniform sampler2D sEntrada;
uniform vec4 uRel;    // relieve (con graves), umbral, curva, ruido de deflexion (con agudos)
uniform vec4 uLin;    // grosor (px), profundidad (0 plano .. 1 hacia la camara), scroll (fase acumulada), vertical
uniform vec4 uImg;    // escala de la entrada, espejo, invertir relieve, aspecto de la salida
uniform vec4 uCol;    // tono, ciclo, color de la imagen (0 paleta .. 1 imagen), brillo
uniform vec4 uPal;    // invertir paleta, tiempo (para el ruido), lineas visibles, lineas armadas (MAX_LINEAS)
uniform vec3 uColor1;
uniform vec3 uColor2;
uniform vec3 uColor3;
uniform vec2 uRes;
uniform float uFit;   // el Relieve sin audio: con el se ENCUADRA (ver lugar)

out vec4 vCol;
out float vLado;

float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

vec3 paleta(float x) {
    x = fract(x) * 3.0;
    if (x < 1.0) return mix(uColor1, uColor2, x);
    if (x < 2.0) return mix(uColor2, uColor3, x - 1.0);
    return mix(uColor3, uColor1, x - 2.0);
}

// q.x = a lo largo de la linea (-1..1) · q.y = que linea (-1..1). Devuelve la posicion local; src / h de salida.
vec3 lugar(vec2 q, out vec3 src, out float h) {
    bool vert = uLin.w > 0.5;
    vec2 iuv = (vert ? vec2(q.y, q.x) : q) * 0.5 + 0.5;
    if (vert) iuv.x = fract(iuv.x + uLin.z); else iuv.y = fract(iuv.y + uLin.z);    // scroll: la imagen pasa por las lineas
    iuv = (iuv - 0.5) / max(uImg.x, 0.05) + 0.5;
    if (uImg.y > 0.5) iuv.x = 1.0 - iuv.x;
    src = textureLod(sEntrada, iuv, 0.0).rgb;
    float L = luma(src);
    if (uImg.z > 0.5) L = 1.0 - L;
    h = clamp((L - uRel.y) / max(1.0 - uRel.y, 0.001), 0.0, 1.0);       // umbral: lo oscuro no se levanta
    h = pow(h, uRel.z);                                                  // curva
    vec2 b = vert ? vec2(q.y * uImg.w, q.x) : vec2(q.x * uImg.w, q.y);
    float n = (hash12(vec2(floor(q.y * 997.0), floor(uPal.y * 24.0))) - 0.5) * uRel.w * 0.08;   // deflexion
    if (vert) b.y += n; else b.x += n;
    float d = h * uRel.x;
    vec2 arriba = vert ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
    // ENCUADRE (2026-12-10; el usuario: "como que le hace un zoom a la imagen"). Antes el relieve empujaba las lineas
    // HACIA la camara (la perspectiva las agrandaba y la imagen se salia del cuadro) o hacia arriba (se cortaba el
    // techo). Ahora lo mas brillante queda EN el plano de la pantalla y lo oscuro se va al fondo, y en plano la imagen
    // se encoge lo justo para que la linea mas alta quepa: con Zoom 1 y sin giro nunca se corta. El audio no
    // encuadra (uFit es el Relieve sin graves): solo empuja.
    float m = uFit * 0.5 * (1.0 - uLin.y);
    float s = 1.0 / (1.0 + 0.5 * m);
    return vec3((b + arriba * (d * 0.5 * (1.0 - uLin.y) - 0.5 * m)) * s, (d - uFit) * uLin.y);
}

void main() {
    // la geometria trae MAX_LINEAS lineas fijas: se reparten las primeras N y las demas salen de cuadro
    float i = floor((P.y * 0.5 + 0.5) * (uPal.w - 1.0) + 0.5);
    float N = max(uPal.z, 2.0);
    if (i >= N) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); vCol = vec4(0.0); vLado = 0.0; return; }
    vec2 q = vec2(P.x, -1.0 + 2.0 * i / (N - 1.0));
    vLado = uv[0].y;
    vec3 src, s1;
    float h, h1;
    vec3 p0 = lugar(q, src, h);
    vec3 p1 = lugar(q + vec2(0.01, 0.0), s1, h1);
    vec4 c0 = TDWorldToProj(TDDeform(p0));
    vec4 c1 = TDWorldToProj(TDDeform(p1));
    vec2 d = (c1.xy / max(c1.w, 1e-4) - c0.xy / max(c0.w, 1e-4)) * uRes;
    vec2 dir = length(d) > 1e-5 ? normalize(d) : vec2(1.0, 0.0);
    vec2 perp = vec2(-dir.y, dir.x);
    c0.xy += perp * (vLado * 2.0 - 1.0) * uLin.x / uRes * c0.w;          // medio grosor a cada lado
    gl_Position = c0;

    float x = h * uCol.y + uCol.x;
    if (uPal.x > 0.5) x = -x;
    vec3 col = mix(paleta(x), src, uCol.z);
    vCol = vec4(col * uCol.w * mix(0.65, 1.0, luma(src)), 1.0);
}
