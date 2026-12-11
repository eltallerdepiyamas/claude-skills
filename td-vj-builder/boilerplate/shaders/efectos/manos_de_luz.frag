// manos_de_luz.frag — FX MANOS DE LUZ: el artista pinta con luz ENCIMA DE SU CAMARA (pose de la IA, modulo ia_pose).
// Sus manos (o pies, o todo el cuerpo) dejan estelas en los colores de la paleta que se arremolinan; la camara
// se puede oscurecer detras para que la luz mande. Sin pose: la camara tal cual (la estela se apaga sola).
//   sTD2DInputs[0] = la camara (fuente del FX) · sTD2DInputs[1] = el bufer de estela (glsl 'estela' de la base)
uniform float uMezcla;       // 1 intensidad: cuanta luz sobre la camara
uniform float uSpeed;        // 2 velocidad (la usa el bufer)
uniform float uRemolino;     // 3 distorsion (la usa el bufer)
uniform float uTono;         // 4 color (la usa el bufer)
uniform float uEstela;       // 5 firma (la usa el bufer)
uniform float uOscuro;       // extra: oscurecer la camara detras de la luz
out vec4 fragColor;

void main() {
    vec4 cam = texture(sTD2DInputs[0], vUV.st);
    vec3 luz = texture(sTD2DInputs[1], vUV.st).rgb * clamp(uMezcla, 0.0, 1.5);
    float l = clamp(max(luz.r, max(luz.g, luz.b)), 0.0, 1.0);
    vec3 base = cam.rgb * (1.0 - 0.8 * clamp(uOscuro, 0.0, 1.0) * (1.0 - l));
    vec3 col = 1.0 - (1.0 - base) * (1.0 - clamp(luz, 0.0, 1.0));     // pantalla: la luz suma sin quemar
    fragColor = TDOutputSwizzle(vec4(col, cam.a));
}
