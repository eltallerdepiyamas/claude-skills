// isf_caleidoscopio.frag — FX traducido de ISF con tools/isf/isf_a_td.py (Kaleidoscope.fs)
// Pack: tools/isf/pack_inicial.py (Caleidoscopio) · contrato del rig con envoltorio
// Credito: by VIDVOX
// Licencia: MIT (pack Vidvox/ISF-Files)
// Descripcion: -

uniform float uTime;
uniform vec2  uResolution;
uniform float uEnergy;
uniform float sides;
uniform float angle;
uniform float slidex;
uniform float slidey;
uniform float uMezcla;
uniform float uColor;
uniform vec3  uTinta;
uniform float uSpeed;
out vec4 fragColor;
vec4 isf_px(sampler2D s, vec2 p) { return texture(s, p / vec2(textureSize(s, 0))); }

const float tau = 6.28318530718;




void isf_main() {
  // normalize to the vec2(0.5, 0.5)
	vec2 loc = uResolution * vec2(vUV.st[0],vUV.st[1]);
	float r = distance(vec2(0.5, 0.5)*uResolution, loc);
	float a = atan ((loc.y-vec2(0.5, 0.5).y*uResolution.y),(loc.x-vec2(0.5, 0.5).x*uResolution.x));
	
	// kaleidoscope
	a = mod(a, tau/sides);
	a = abs(a - tau/sides/2.);
	
	loc.x = r * cos(a + tau * (angle + uTime * uSpeed));
	loc.y = r * sin(a + tau * (angle + uTime * uSpeed));
	
	loc = (vec2(0.5, 0.5)*uResolution + loc) / uResolution;
	
	loc.x = mod(loc.x + slidex, 1.0);
	loc.y = mod(loc.y + slidey, 1.0);

	// sample the image
	if (loc.x < 0.0)	{
		loc.x = mod(abs(loc.x), 1.0);
	}
	if (loc.y < 0.0)	{
		loc.y = mod(abs(loc.y),1.0);
	}
	if (loc.x > 1.0)	{
		loc.x = mod(abs(1.0-loc.x),1.0);
	}
	if(loc.y > 1.0)	{
		loc.y = mod(abs(1.0-loc.y),1.0);	
	}
	fragColor = texture(sTD2DInputs[0], loc);;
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
