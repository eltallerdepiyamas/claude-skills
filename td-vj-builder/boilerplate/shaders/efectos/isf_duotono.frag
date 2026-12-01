// isf_duotono.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Duotone.fs)
// Pack: tools/isf/pack_inicial.py (Duotono) · contrato del rig con envoltorio
// Credito: by zoidberg
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: -

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float threshold;
uniform float softness;
uniform vec3  brightColor_rgb;
uniform vec3  darkColor_rgb;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

//const vec4		lumcoeff = vec4(0.299, 0.587, 0.114, 0.0);
const vec4 	lumcoeff = vec4(0.2126, 0.7152, 0.0722, 0.0);

void isf_main() {
	vec4		srcPixel = texture(sTD2DInputs[0], vUV.st);
	float		luminance = dot(srcPixel,lumcoeff);
	//fragColor = (luminance>=(threshold + 0.25 * sin(uTime * uSpeed * 6.2832))) ? (vec4(brightColor_rgb, 1.0)) : (vec4(darkColor_rgb, 1.0));
	
	//	if i'm doing hard edges, it's either one color or the other
	if (softness<=0.0)	{
		fragColor = (luminance>=(threshold + 0.25 * sin(uTime * uSpeed * 6.2832))) ? vec4(vec4(brightColor_rgb, 1.0).rgb, srcPixel.a) : vec4(vec4(darkColor_rgb, 1.0).rgb, srcPixel.a);
	}
	//	else i'm doing soft edges...
	else	{
		//	'softness' is normalized proportion of luminance on either side of (threshold + 0.25 * sin(uTime * uSpeed * 6.2832)) to be interpolated
		//	e.g.: 'softness' is 0.5 and '(threshold + 0.25 * sin(uTime * uSpeed * 6.2832))' is 0.5: vals < 0.25 are "dark", vals from 0.25-0.75 are "interpolated", and vals > 0.75 are "light"
		vec4		midColor = (vec4(brightColor_rgb, 1.0)+vec4(darkColor_rgb, 1.0))/vec4(2.0);
		vec4		dstPixel;
		if (luminance>=(threshold + 0.25 * sin(uTime * uSpeed * 6.2832)))	{
			fragColor = mix(midColor, vec4(brightColor_rgb, 1.0), smoothstep((threshold + 0.25 * sin(uTime * uSpeed * 6.2832)), (threshold + 0.25 * sin(uTime * uSpeed * 6.2832))+((1.0-(threshold + 0.25 * sin(uTime * uSpeed * 6.2832)))*softness), luminance));
		}
		else	{
			fragColor = mix(vec4(darkColor_rgb, 1.0), midColor, smoothstep((threshold + 0.25 * sin(uTime * uSpeed * 6.2832))-((1.0-(threshold + 0.25 * sin(uTime * uSpeed * 6.2832)))*softness), (threshold + 0.25 * sin(uTime * uSpeed * 6.2832)), luminance));
		}
		
		/*
		//	'softness' is the absolute width (in luminance) on either side of the (threshold + 0.25 * sin(uTime * uSpeed * 6.2832)) to be interpolated
		//	e.g.: if softness is 0.25 and (threshold + 0.25 * sin(uTime * uSpeed * 6.2832)) is 0.5, vals < 0.25 are "dark", vals from 0.25-0.75 are "smoothed", and vals > 0.75 are "light"
		vec4		midColor = (vec4(brightColor_rgb, 1.0)+vec4(darkColor_rgb, 1.0))/vec4(2.0);
		vec4		dstPixel;
		if (luminance>=(threshold + 0.25 * sin(uTime * uSpeed * 6.2832)))	{
			fragColor = mix(midColor, vec4(brightColor_rgb, 1.0), smoothstep((threshold + 0.25 * sin(uTime * uSpeed * 6.2832)), (threshold + 0.25 * sin(uTime * uSpeed * 6.2832))+softness, luminance));
		}
		else	{
			fragColor = mix(vec4(darkColor_rgb, 1.0), midColor, smoothstep((threshold + 0.25 * sin(uTime * uSpeed * 6.2832))-softness, (threshold + 0.25 * sin(uTime * uSpeed * 6.2832)), luminance));
		}
		*/
	}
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
