// isf_aberracion.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Chromatic Aberration.fs)
// Pack: tools/isf/pack_inicial.py (Aberracion cromatica) · contrato del rig con envoltorio
// Credito: by VIDVOX
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: Radial lens-style chromatic aberration: red and blue channels are displaced along the line from a chromatic center.

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float amount;
uniform float falloff;
uniform float balance;
uniform float direction_f;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

void isf_main()	{
	vec2 uv         = vUV.st;
	vec2 fromCenter = uv - vec2(0.5, 0.5);
	
	//	Radius from chromatic vec2(0.5, 0.5), normalized so the vertical edge midpoint
	//	sits at scale = 1; corners of wide-aspect frames intentionally exceed
	//	1.0, which matches how real lenses behave (more fringing in corners).
	float r     = length(fromCenter);
	float scale = pow(r * 2.0, falloff);
	
	//	Per-channel displacement.
	//	balance > 0  →  red moves more than blue
	//	balance < 0  →  blue moves more than red
	//	balance = 0  →  symmetric
	float redAmt  = (amount * (1.0 + 0.6 * sin(uTime * uSpeed * 6.2832))) * (1.0 + balance);
	float blueAmt = (amount * (1.0 + 0.6 * sin(uTime * uSpeed * 6.2832))) * (1.0 - balance);
	
	//	Outward (default): red samples farther from vec2(0.5, 0.5), blue samples closer.
	//	Inward: swap, for a stylized "inverse lens" look.
	float dirSign = (int(direction_f + 0.5) == 0) ? 1.0 : -1.0;
	
	vec2 redOffset  = fromCenter * ( scale * redAmt  * dirSign);
	vec2 blueOffset = fromCenter * (-scale * blueAmt * dirSign);
	
	vec2 redUV   = uv + redOffset;
	vec2 greenUV = uv;
	vec2 blueUV  = uv + blueOffset;
	
	//	Three independent samples, one per channel.
	vec4 greenSample = texture(sTD2DInputs[0], greenUV);
	float r_chan = texture(sTD2DInputs[0], redUV ).r;
	float g_chan = greenSample.g;
	float b_chan = texture(sTD2DInputs[0], blueUV).b;
	
	fragColor = vec4(r_chan, g_chan, b_chan, greenSample.a);
}

// --- envoltorio del rig (tools/isf/pack_inicial.py): Mezcla (intensidad) y Tinte (color de la paleta) ---
void main()
{
    vec4 src = texture(sTD2DInputs[0], vUV.st);
    isf_main();
    vec4 fx = fragColor;
    float l = dot(fx.rgb, vec3(0.299, 0.587, 0.114));
    fx.rgb = mix(fx.rgb, l * uTinta * 1.4, uColor);
    fragColor = TDOutputSwizzle(mix(src, fx, uMezcla));
}
