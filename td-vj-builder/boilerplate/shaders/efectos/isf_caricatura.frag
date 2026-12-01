// isf_caricatura.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Toon.fs)
// Pack: tools/isf/pack_inicial.py (Caricatura) · contrato del rig con envoltorio
// Credito: by VIDVOX
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: -

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float normalEdgeThreshold;
uniform float qLevel;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

//	with help from https://github.com/neilmendoza/ofxPostProcessing/blob/master/src/ToonPass.cpp


vec3 getNormal(vec2 st){
	vec2 texcoord = clamp(st, 0.001, 0.999);
	return texture(sTD2DInputs[0],texcoord).rgb;
}

void isf_main(){
	float dxtex = 1.0 / uResolution.x;
	float dytex = 1.0 / uResolution.y;

	vec2 st = vec2(vUV.st[0],vUV.st[1]);
	// access center pixel and 4 surrounded pixel
	vec3 center = getNormal(st).rgb;
	vec3 left = getNormal(st + vec2(dxtex, 0.0)).rgb;
	vec3 right = getNormal(st + vec2(-dxtex, 0.0)).rgb;
	vec3 up = getNormal(st + vec2(0.0, -dytex)).rgb;
	vec3 down = getNormal(st + vec2(0.0, dytex)).rgb;

	// discrete Laplace operator
	vec3 laplace = abs(-4.0*center + left + right + up + down);
	// if one rgb-component of convolution result is over threshold => edge
	vec4 line = texture(sTD2DInputs[0], st);
	if(laplace.r > normalEdgeThreshold
	|| laplace.g > normalEdgeThreshold
	|| laplace.b > normalEdgeThreshold){
		line = vec4(0.0, 0.0, 0.0, 1.0); // => color the pixel green
	} else {
		line = vec4(1.0, 1.0, 1.0, 1.0); // black
	}

	//end Line;
	//fragColor = line;
	
	vec4 color = texture(sTD2DInputs[0], vUV.st);

	// store previous alpha value
	float alpha = color.a;
	// quantize process: multiply by factor, round and divde by factor
	color = floor(((qLevel * (1.0 + 0.5 * sin(uTime * uSpeed * 6.2832))) * color)) / (qLevel * (1.0 + 0.5 * sin(uTime * uSpeed * 6.2832)));
	// set fragment/pixel color
	color.a = alpha;

	fragColor = color * line;
	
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
