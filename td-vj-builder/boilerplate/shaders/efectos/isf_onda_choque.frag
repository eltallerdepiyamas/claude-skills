// isf_onda_choque.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Shockwave.fs)
// Pack: tools/isf/pack_inicial.py (Onda de choque) · contrato del rig con envoltorio
// Credito: by VIDVOX
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: -

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float positionVal;
uniform float distortion;
uniform float magnitude;
uniform float background_f;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

void isf_main()
{
	//	do this junk so that the ripple starts from nothing
	vec2 uv = vUV.st.xy;
	vec2 texCoord = uv;
	vec2 mod_center = vec2(0.5, 0.5);
	vec4 color = vec4(0.0);
	float dist = distance(uv, mod_center);
	float adjustedTime = ((uSpeed > 0.0 ? fract(uTime * uSpeed) : positionVal) * uResolution.x/uResolution.y - magnitude)/(1.0 - magnitude);

	if ( (dist <= (adjustedTime + magnitude)) && (dist >= (adjustedTime - magnitude)) ) 	{
		float diff = (dist - adjustedTime); 
		float powDiff = 1.0 - pow(abs(diff*distortion), 
								0.8); 
		float diffTime = diff  * powDiff; 
		vec2 diffUV = normalize(uv - mod_center); 
		texCoord = uv + (diffUV * diffTime);
		color = texture(sTD2DInputs[0], texCoord);
	}
	else if ((background_f > 0.5))	{
		color = texture(sTD2DInputs[0], texCoord);
	}
	fragColor = color;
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
