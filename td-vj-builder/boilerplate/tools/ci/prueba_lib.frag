// prueba_lib.frag — no es un visual: el CI lo compila para comprobar que la libreria shaders/lib/ compila y se
// puede usar junta (Issue #17). Si agregas una funcion a la libreria, usala aqui.
#include </project2/shader_lib/ruido>
#include </project2/shader_lib/formas>
#include </project2/shader_lib/color>
#include </project2/shader_lib/ruido>

uniform vec3 uColor1;
uniform vec3 uColor2;
uniform vec3 uColor3;
uniform vec3 uColor4;
uniform vec3 uColor5;
out vec4 fragColor;

void main()
{
    vec2 p = vUV.st - 0.5;
    float n = fbm(p * 4.0, 5) + ruido3(vec3(p * 3.0, 0.5)) + voronoi(p * 6.0).x + hash12(p) + hash22(p).x;
    float d = opUnionSuave(sdCirculo(p, 0.2), sdCaja(rot(0.3) * p, vec2(0.15)), 0.05);
    d = opRestaSuave(d, sdTriangulo(p, 0.1), 0.02);
    d = opInterseccionSuave(d, sdHexagono(opRepetir(p, vec2(0.2)), 0.08), 0.02);
    d = min(d, min(sdAnillo(p, 0.3, 0.01), min(sdSegmento(p, vec2(-0.3), vec2(0.3)), sdCajaRedonda(p, vec2(0.1), 0.02))));
    vec3 c = paleta5Suave(n, uColor1, uColor2, uColor3, uColor4, uColor5);
    c = tenir(texture(sTD2DInputs[0], vUV.st).rgb, c, 0.5);
    c = mix(c, duotono(c, uColor4, uColor1), relleno(d, 0.002) + contorno(d, 0.01, 0.002));
    c *= luma(paleta5(n * 5.0, uColor1, uColor2, uColor3, uColor4, uColor5));
    fragColor = TDOutputSwizzle(vec4(c, 1.0));
}
