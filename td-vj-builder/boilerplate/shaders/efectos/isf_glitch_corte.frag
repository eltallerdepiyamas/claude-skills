// isf_glitch_corte.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Glitch Shifter.fs)
// Pack: tools/isf/pack_inicial.py (Glitch de cortes) · contrato del rig con envoltorio
// Credito: by VIDVOX
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: -

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float glitch_size;
uniform float glitch_horizontal;
uniform float glitch_vertical;
uniform float randomize_size_f;
uniform float randomize_zoom_f;
uniform float use_alt_image_f;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

float rand(vec2 co){
    return fract(sin(dot(co.xy ,vec2(12.9898,78.233))) * 43758.5453);
}

void isf_main()
{
	vec2 xy;
	vec4 returnMe;
	bool shifted = false;
	xy.x = vUV.st[0];
	xy.y = vUV.st[1];
	
	//	quantize the xy to the glitch_amount size
	//xy = floor(xy / glitch_size) * glitch_size;
	vec2 random;

	float local_glitch_size = glitch_size;
	float random_offset = 0.0;
	
	if ((randomize_size_f > 0.5))	{
		random_offset = mod(rand(vec2((uTime * uSpeed),(uTime * uSpeed))), 1.0);
		local_glitch_size = random_offset * glitch_size;
	}
	
	if (local_glitch_size > 0.0)	{
		random.x = rand(vec2(floor(random_offset + xy.y / local_glitch_size) * local_glitch_size, (uTime * uSpeed)));
		random.y = rand(vec2(floor(random_offset + xy.x / local_glitch_size) * local_glitch_size, (uTime * uSpeed)));
	}
	else	{
		random.x = rand(vec2(xy.x, (uTime * uSpeed)));
		random.y = rand(vec2(xy.y, (uTime * uSpeed)));
	}
	
	if ((randomize_zoom_f > 0.5))	{
		if ((random.x < glitch_horizontal)&&(random.y < glitch_vertical))	{
			float level = rand(vec2(random.x, random.y)) / 5.0 + 0.90;
			xy = (xy - vec2(0.5))*(1.0/level) + vec2(0.5);
		}
		else if (random.x < glitch_horizontal)	{
			float level = (random.x) + 0.98;
			xy = (xy - vec2(0.5))*(1.0/level) + vec2(0.5);
		}
		else if (random.y < glitch_vertical)	{
			float level = (random.y) + 0.98;
			xy = (xy - vec2(0.5))*(1.0/level) + vec2(0.5);
		}
	}
	
	//	if doing a horizontal glitch do a random shift
	if ((random.x < glitch_horizontal)&&(random.y < glitch_vertical))	{
		vec2 shift = (vec2(0.0, 0.0) - 0.5);
		shift = shift * rand(shift + random);
		xy.x = mod(xy.x + random.x, 1.0);
		xy.y = mod(xy.y + random.y, 1.0);
		xy = xy + shift;
		shifted = true;
	}
	else if (random.x < glitch_horizontal)	{
		vec2 shift = (vec2(0.0, 0.0) - 0.5);
		shift = shift * rand(shift + random);
		xy = mod(xy + vec2(0.0, random.x) + shift, 1.0);
		shifted = true;
	}
	else if (random.y < glitch_vertical)	{
		vec2 shift = (vec2(0.0, 0.0) - 0.5);
		shift = shift * rand(shift + random);
		xy = mod(xy + vec2(random.y, 0.0) + shift, 1.0);
		shifted = true;
	}
	
	if ((shifted) && ((use_alt_image_f > 0.5)) && (rand(vec2((uTime * uSpeed), xy.x)) < 0.5))
		returnMe = texture(sTD2DInputs[0], xy);
	else
		returnMe = texture(sTD2DInputs[0], xy);
	
	fragColor = returnMe;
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
