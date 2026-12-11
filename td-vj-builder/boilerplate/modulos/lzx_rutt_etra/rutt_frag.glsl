// rutt_frag.glsl — RUTT/ETRA (modulo lzx_rutt_etra), pixel shader del GLSL MAT rutt_mat: la cinta con borde suave.
in vec4 vCol;
in float vLado;
layout(location = 0) out vec4 fragColor;

void main() {
    TDCheckDiscard();
    float borde = 1.0 - smoothstep(0.7, 1.0, abs(vLado * 2.0 - 1.0));
    fragColor = TDOutputSwizzle(vec4(vCol.rgb * borde, borde));
}
