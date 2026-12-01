// titulos.frag — titulos y creditos encima de la salida del show.
// Lo monta builders/herramientas/setup_titulos.py (GLSL Multi TOP en /project2/show/titulos).
//
// sTD2DInputs[0] = programa (lo que va a salir)
// sTD2DInputs[1] = bloque A: texto blanco con alpha (renglon de arriba)
// sTD2DInputs[2] = bloque B: renglon de abajo
// sTD2DInputs[3] = roll de creditos (textura alta y angosta)
// sTD2DInputs[4] / [5] = los bloques A y B desenfocados (la sombra)
//
// uEstado = (fase, animacion, fondo, modo)
//     fase       0 = fuera · 0→1 entra · 1 = al aire · 1→2 sale
//     animacion  0 fundido · 1 maquina de escribir · 2 cortina · 3 subir · 4 corte
//     fondo      0..1 cuanto se oscurece la imagen de atras (ya trae su entrada / salida)
//     modo       0 = titulo o carta · 1 = roll de creditos
// uLook   = (r, g, b, sombra)
// uCajaA / uCajaB = caja de cada bloque en UV (x0, y0, x1, y1); x1 <= x0 = bloque vacio
// uRoll   = (x0, y0, ancho, alto) del roll en UV de pantalla
// uPx     = (1 / ancho, 1 / alto, radio de la sombra en fraccion del alto, ancho / alto)

uniform vec4 uEstado;
uniform vec4 uLook;
uniform vec4 uCajaA;
uniform vec4 uCajaB;
uniform vec4 uRoll;
uniform vec4 uPx;

out vec4 fragColor;

float suave(float t)   { t = clamp(t, 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
float frena(float t)   { t = clamp(t, 0.0, 1.0); return 1.0 - pow(1.0 - t, 3.0); }   // llega y se asienta
float arranca(float t) { t = clamp(t, 0.0, 1.0); return t * t * t; }                 // sale despacio y se va

bool vacia(vec4 c) { return c.z <= c.x; }

vec4 unir(vec4 a, vec4 b) {
    if (vacia(a)) return b;
    if (vacia(b)) return a;
    return vec4(min(a.xy, b.xy), max(a.zw, b.zw));
}

float letra(sampler2D t, vec2 uv) {
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) return 0.0;
    return texture(t, uv).a;
}

// alpha de un bloque ya animado. `ret`: 0 = renglon de arriba · 1 = el de abajo (entra un poco despues en "subir")
float bloque(sampler2D t, vec2 uv, vec4 caja, vec4 todo, float ret) {
    if (vacia(caja)) return 0.0;
    float pin  = clamp(uEstado.x, 0.0, 1.0);
    float pout = clamp(uEstado.x - 1.0, 0.0, 1.0);
    int anim = int(uEstado.y + 0.5);
    if (anim == 2) {
        // cortina: un solo borde limpio para los dos renglones; entra y sale en el mismo sentido
        float w  = todo.z - todo.x;
        float e1 = todo.x + w * suave(pin);
        float e0 = todo.x + w * suave(pout);
        float m  = (1.0 - smoothstep(e1 - uPx.x, e1 + uPx.x, uv.x)) * smoothstep(e0 - uPx.x, e0 + uPx.x, uv.x);
        return letra(t, uv) * m * step(0.0005, pin) * step(pout, 0.9995);
    }
    if (anim == 3) {
        // subir: cada renglon sale de su propia linea, enmascarado, y se va por arriba
        float h = caja.w - caja.y;
        float a = frena((pin - 0.18 * ret) / 0.82);
        float b = arranca((pout - 0.18 * ret) / 0.82);
        vec2  p = uv + vec2(0.0, h * (1.0 - a) - h * b);
        return letra(t, p) * step(caja.y, uv.y) * step(uv.y, caja.w);
    }
    if (anim == 1) return letra(t, uv) * (1.0 - suave(pout));      // maquina: el texto se teclea solo; sale con fundido
    return letra(t, uv) * suave(pin) * (1.0 - suave(pout));        // fundido (y corte: la fase salta de golpe)
}

// alpha del texto en un punto de la pantalla
float capa(vec2 uv) {
    if (uEstado.w > 0.5) {
        vec2 r = (uv - uRoll.xy) / max(uRoll.zw, vec2(0.00001));
        if (r.x < 0.0 || r.x > 1.0 || r.y < 0.0 || r.y > 1.0) return 0.0;
        // el roll se desvanece al llegar arriba y al entrar por abajo
        float borde = smoothstep(0.0, 0.12, uv.y) * (1.0 - smoothstep(0.88, 1.0, uv.y));
        return texture(sTD2DInputs[3], r).a * borde * (1.0 - suave(uEstado.x - 1.0));
    }
    vec4 todo = unir(uCajaA, uCajaB);
    return max(bloque(sTD2DInputs[1], uv, uCajaA, todo, 0.0), bloque(sTD2DInputs[2], uv, uCajaB, todo, 1.0));
}

void main() {
    vec2 uv = vUV.st;
    vec4 prog = texture(sTD2DInputs[0], uv);
    vec3 col = prog.rgb * (1.0 - clamp(uEstado.z, 0.0, 1.0));

    // solo se trabaja cerca del texto: el resto de la pantalla es la imagen tal cual
    vec2 r = vec2(uPx.z / max(uPx.w, 0.01), uPx.z);
    bool cerca;
    if (uEstado.w > 0.5) {
        cerca = uv.x > uRoll.x - r.x && uv.x < uRoll.x + uRoll.z + r.x;
    } else {
        vec4 todo = unir(uCajaA, uCajaB);
        cerca = !vacia(todo) && uv.x > todo.x - r.x && uv.x < todo.z + r.x && uv.y > todo.y - r.y && uv.y < todo.w + r.y;
    }

    float a = 0.0;
    if (cerca) {
        a = capa(uv);
        if (uLook.a > 0.001 && uEstado.w < 0.5) {
            // sombra: halo oscuro y suave alrededor de la letra, para que se lea sobre una camara clara.
            // El desenfoque ya viene hecho (entradas 4 y 5, a un cuarto de resolucion): aqui solo se lee,
            // con la misma animacion que la letra. Hacerlo aqui con muchas muestras tiraba los cuadros.
            vec4 todo = unir(uCajaA, uCajaB);
            float h = max(bloque(sTD2DInputs[4], uv, uCajaA, todo, 0.0), bloque(sTD2DInputs[5], uv, uCajaB, todo, 1.0));
            col *= 1.0 - uLook.a * 0.85 * clamp(h * 1.8, 0.0, 1.0);
        }
    }
    col = mix(col, uLook.rgb, a);
    fragColor = TDOutputSwizzle(vec4(col, max(prog.a, a)));
}
