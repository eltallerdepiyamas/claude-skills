// midimix.frag — dibujo del MIDI Mix para el mapa del SINTE (modulo lzx_sinte). Las etiquetas van encima (Text TOP).
// Medidas en pixeles (iguales a mapa.py): 9 columnas de 180 px (8 + MASTER), perillas en y 690/545/400,
// MUTE y 290, REC ARM y 245, fader de y 70 a 200 (2026-12-02: mas aire para letras mas grandes). Valor = arco de la perilla / llenado del fader.
uniform vec2  u_res;
uniform vec4  u_k0; uniform vec4 u_k1; uniform vec4 u_k2; uniform vec4 u_k3;
uniform vec4  u_k4; uniform vec4 u_k5; uniform vec4 u_k6; uniform vec4 u_k7;   // perilla 1-3 + fader (0..1)
uniform vec4  u_m0; uniform vec4 u_m1;      // MUTE prendido, columnas 1-4 / 5-8
uniform vec4  u_r0; uniform vec4 u_r1;      // REC ARM prendido
uniform float u_master;
uniform float u_activo;                     // 1 = el MIDI Mix manda al SINTE ahora
uniform vec4  u_ult;                        // columna, fila (0-2 perilla, 3 fader, 4 mute, 5 rec), segundos desde que se movio
out vec4 fragColor;

#define PI 3.14159265
const vec3 BG   = vec3(0.051, 0.051, 0.059);
const vec3 SUP  = vec3(0.102, 0.102, 0.114);
const vec3 CTRL = vec3(0.20, 0.20, 0.22);
const vec3 ACC  = vec3(0.655, 0.482, 1.0);     // morado de VISUAL

vec4 colk(int c) {
    if (c == 0) return u_k0; if (c == 1) return u_k1; if (c == 2) return u_k2; if (c == 3) return u_k3;
    if (c == 4) return u_k4; if (c == 5) return u_k5; if (c == 6) return u_k6; return u_k7;
}
float pick(vec4 a, vec4 b, int c) { return c < 4 ? a[c] : b[c - 4]; }
float rbox(vec2 p, vec2 c, vec2 h, float r) { vec2 q = abs(p - c) - h + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
float fill(float d) { return clamp(0.5 - d, 0., 1.); }

void main() {
    vec2 p = vUV.st * u_res;
    vec3 acc = mix(vec3(0.55), ACC, u_activo);
    vec3 col = BG;
    int c = int(floor((p.x - 20.0) / 180.0));
    float cx = 20.0 + 90.0 + float(c) * 180.0;
    bool hay = c >= 0 && c <= 8;
    if (hay) {
        float ult = (int(u_ult.x + 0.5) == c) ? clamp(1.0 - u_ult.z / 1.2, 0., 1.) : 0.0;
        int ufila = int(u_ult.y + 0.5);
        // panel de la columna
        col = mix(col, SUP, fill(rbox(p, vec2(cx, 410.0), vec2(82.0, 390.0), 14.0)));
        if (c < 8) {
            vec4 k = colk(c);
            for (int f = 0; f < 3; f++) {
                vec2 kc = vec2(cx, 690.0 - 145.0 * float(f));
                float d = length(p - kc);
                float a = atan(p.x - kc.x, p.y - kc.y);               // 0 arriba, + a la derecha
                float v = k[f];
                float aro = fill(abs(d - 34.0) - 4.0);
                if (v < -0.5) { col = mix(col, CTRL * 0.45, aro); continue; }     // control sin uso: solo el aro, apagado
                col = mix(col, CTRL, aro);
                if (a >= -0.75 * PI && a <= -0.75 * PI + v * 1.5 * PI) col = mix(col, acc, aro);
                col = mix(col, vec3(0.16), fill(d - 24.0));
                vec2 dir = vec2(sin(-0.75 * PI + v * 1.5 * PI), cos(-0.75 * PI + v * 1.5 * PI));
                float t = clamp(dot(p - kc, dir), 6.0, 22.0);
                col = mix(col, vec3(0.92), fill(length(p - kc - dir * t) - 2.5));
                if (ufila == f) col += acc * 0.5 * ult * fill(abs(d - 44.0) - 2.0);
            }
            // botones MUTE / REC ARM
            for (int b = 0; b < 2; b++) {
                vec2 bc = vec2(cx, b == 0 ? 290.0 : 245.0);
                float on = b == 0 ? pick(u_m0, u_m1, c) : pick(u_r0, u_r1, c);
                float dbox = rbox(p, bc, vec2(78.0, 19.0), 9.0);
                col = mix(col, mix(CTRL, acc * 0.75, on), fill(dbox));
                if (ufila == 4 + b) col += acc * 0.4 * ult * fill(abs(dbox) - 1.5);
            }
            // fader
            float fv = k.w;
            col = mix(col, vec3(0.08), fill(rbox(p, vec2(cx, 135.0), vec2(7.0, 65.0), 7.0)));
            if (fv > -0.5) {                                                       // fader sin uso: solo el riel
                col = mix(col, acc, fill(rbox(p, vec2(cx, 70.0 + fv * 65.0), vec2(7.0, max(fv * 65.0, 0.5)), 7.0)));
                float dcap = rbox(p, vec2(cx, 70.0 + fv * 130.0), vec2(26.0, 7.0), 4.0);
                col = mix(col, vec3(0.85), fill(dcap));
                if (ufila == 3) col += acc * 0.5 * ult * fill(abs(dcap) - 2.0);
            }
        } else {
            // MASTER
            float fv = u_master;
            col = mix(col, vec3(0.08), fill(rbox(p, vec2(cx, 135.0), vec2(7.0, 65.0), 7.0)));
            col = mix(col, acc, fill(rbox(p, vec2(cx, 70.0 + fv * 65.0), vec2(7.0, max(fv * 65.0, 0.5)), 7.0)));
            col = mix(col, vec3(0.85), fill(rbox(p, vec2(cx, 70.0 + fv * 130.0), vec2(26.0, 7.0), 4.0)));
        }
    }
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
