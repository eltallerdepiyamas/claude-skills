// panel.frag — panel de parametros de la UI de perform dibujado por shader (builders/herramientas/ui_panel_gl.py).
// Una pasada por columna: fondo, pestanas, sliders (con el empuje del audio), switches, pastillas y menus.
// El TEMA (Apple / Google / propio) son solo los uniforms de color y forma: el layout es el mismo.
//
// Entradas:
//   sTD2DInputs[0]  datos: 1 texel por fila (N x 1). r = tipo · g = valor 0-1 / indice · b = empuje del audio 0-1 · a = opciones
//                   tipo: 0 nada · 1 titulo · 2 slider · 3 switch · 4 boton (pulse) · 5 menu · 6 pestanas
//   sTD2DInputs[1]  textos empacados (Reorder TOP; cada canal = la cobertura de un Text TOP):
//                   r etiquetas · g valores · b titulos de seccion · a texto sobre lo ACTIVO (segmento / pestana)

uniform vec2  uRes;        // ancho, alto del panel en pixeles
uniform float uN;          // filas en la textura de datos
uniform float uRow;        // alto de fila (px)
uniform float uPadTop;     // margen de arriba (px)
uniform float uPad;        // margen de los lados (px)
uniform float uTX0;        // donde empieza el control (px desde la izquierda)
uniform float uTX1;        // donde termina el control (px)
uniform float uTime;
uniform float uRadio;      // 0-1: que tan redondas (1 = pildora, estilo Apple / Google)
uniform float uTrackH;     // grosor del riel del slider (px): 6 Apple · 16 Google
uniform vec3  uBg;         // fondo de la tarjeta del panel
uniform vec3  uPagina;     // fondo de la UI alrededor de la tarjeta
uniform float uMargen;     // aire entre la tarjeta y el borde (px)
uniform float uCardR;      // radio de las esquinas de la tarjeta (px)
uniform vec3  uCtrl;       // rieles y controles en reposo
uniform vec3  uAcento;     // color de la columna (lo activo)
uniform vec3  uAudio;      // empuje del audio (acento claro)
uniform vec3  uKnob;       // tirador
uniform vec3  uTxt;        // etiquetas
uniform vec3  uTxt2;       // valores
uniform vec3  uTxt3;       // titulos de seccion
uniform vec3  uSobre;      // texto sobre el acento / sobre el relleno tonal
uniform float uEstilo;     // 0 Apple · 1 Google (Material 3): cambia FORMAS, no solo colores
uniform vec3  uLinea;      // contornos (Material 3: outline)
uniform vec3  uTonal;      // relleno tonal (Material 3: secondary container; botones y segmento elegido)

out vec4 fragColor;

float caja(vec2 p, vec2 c, vec2 medio, float r) {          // SDF de rectangulo (redondeado segun uRadio)
    r = min(r * uRadio, min(medio.x, medio.y));             // uRadio 0 = TODO recto (como el resto de la UI)
    vec2 q = abs(p - c) - medio + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

float punto(vec2 p, vec2 c, float r) {                      // tirador / punto: circulo, o cuadro si uRadio = 0
    return caja(p, c, vec2(r), r);
}

vec3 pinta(vec3 base, vec3 col, float d) {                  // relleno con antialias de 1 px
    return mix(base, col, clamp(0.5 - d, 0.0, 1.0));
}

void main() {
    vec2 px = vUV.st * uRes;
    float desdeArriba = uRes.y - px.y;
    // tarjeta: el panel es un bloque un poco mas claro que la pagina, con esquinas redondas y aire alrededor,
    // para que VISUAL / ESCENA / FX no se lean como una sola mancha
    vec3 col = pinta(uPagina, uBg, caja(px, uRes * 0.5, uRes * 0.5 - uMargen, uCardR));

    float i = floor((desdeArriba - uPadTop) / uRow);
    if (i >= 0.0 && i < uN && desdeArriba >= uPadTop) {
        vec4 d = texture(sTD2DInputs[0], vec2((i + 0.5) / uN, 0.5));
        float tipo = floor(d.r + 0.5);
        float cy = uRes.y - (uPadTop + i * uRow + uRow * 0.5);   // centro de la fila
        float L = uTX1 - uTX0;

        bool pl = uEstilo > 1.5;                                 // 2 PLANO: el estilo propio de la UI (como MEZCLA)
        bool g = uEstilo > 0.5 && !pl;                           // 0 Apple · 1 Google (Material 3)
        if (tipo == 1.0 && i > 1.0) {                            // SEPARADOR antes de cada seccion (menos la primera)
            float yl = uRes.y - (uPadTop + i * uRow) - 2.0;      // justo DENTRO del borde de arriba de la fila del titulo
            float dl = max(abs(px.y - yl) - 0.6, max(uPad - px.x, px.x - (uRes.x - uPad)));
            col = pinta(col, mix(uCtrl, uLinea, g ? 0.55 : 0.35), dl);
        }
        float hb = uRow * 0.5 - 3.0;                             // PLANO: medio alto del bloque (3 px de aire arriba y abajo)
        float px0 = uPad, px1 = uRes.x - uPad;                   // PLANO: bloque a todo lo ancho
        if (pl && tipo == 2.0) {                                 // PLANO · SLIDER: barra llena, nombre y valor van adentro
            float Lp = px1 - px0;
            float xv = px0 + clamp(d.g, 0.0, 1.0) * Lp;
            col = pinta(col, uCtrl, caja(px, vec2((px0 + px1) * 0.5, cy), vec2(Lp * 0.5, hb), 0.0));
            if (xv - px0 > 0.5)
                col = pinta(col, uTonal, caja(px, vec2((px0 + xv) * 0.5, cy), vec2((xv - px0) * 0.5, hb), 0.0));
            float ea = clamp(d.b, 0.0, 1.0 - clamp(d.g, 0.0, 1.0)) * Lp;    // lo que suma el audio
            if (ea > 0.5)
                col = pinta(col, uAudio, caja(px, vec2(xv + ea * 0.5, cy), vec2(ea * 0.5, hb), 0.0));
        } else if (pl && (tipo == 3.0 || tipo == 4.0)) {         // PLANO · SWITCH / BOTON: bloque; prendido = acento
            vec3 c3 = (tipo == 3.0 && d.g > 0.5) ? uAcento : uCtrl;
            col = pinta(col, c3, caja(px, vec2((px0 + px1) * 0.5, cy), vec2((px1 - px0) * 0.5, hb), 0.0));
        } else if (pl && (tipo == 5.0 || tipo == 6.0)) {         // PLANO · MENU / PESTANAS: botones rectos, elegido en color
            float x0 = tipo == 6.0 ? px0 : uTX0;
            float x1 = tipo == 6.0 ? px1 : uTX1;
            float n = max(d.a, 1.0);
            float w = (x1 - x0) / n;
            float k = floor(d.g + 0.5);
            float j = clamp(floor((px.x - x0) / w), 0.0, n - 1.0);   // segmento bajo este pixel
            col = pinta(col, j == k ? uAcento : uCtrl, caja(px, vec2(x0 + w * (j + 0.5), cy), vec2(w * 0.5 - 2.0, hb), 0.0));
        } else if (tipo == 2.0) {                                // SLIDER
            float h = uTrackH * 0.5;
            float r = h;
            float xv = uTX0 + clamp(d.g, 0.0, 1.0) * L;
            float ea = clamp(d.b, 0.0, 1.0 - clamp(d.g, 0.0, 1.0)) * L;   // lo que suma el audio, encima del valor
            if (!g) {
                // Apple: riel delgado, relleno del acento, tirador circular blanco
                col = pinta(col, uCtrl, caja(px, vec2(uTX0 + L * 0.5, cy), vec2(L * 0.5, h), r));
                float ancho = max(xv - uTX0, 0.0);
                if (ancho > 0.5)
                    col = pinta(col, uAcento, caja(px, vec2(uTX0 + ancho * 0.5, cy), vec2(ancho * 0.5, h), r));
                if (ea > 0.5)
                    col = pinta(col, uAudio, caja(px, vec2(xv + ea * 0.5, cy), vec2(ea * 0.5, h), r));
                col = pinta(col, uKnob, punto(px, vec2(xv, cy), 8.0));
            } else {
                // Material 3: riel grueso partido alrededor del tirador (barra vertical), puntas redondas por fuera
                float hueco = 6.0;
                float a0 = uTX0, a1 = xv - hueco;               // parte activa
                float b0 = xv + hueco, b1 = uTX1;               // parte inactiva
                if (b1 - b0 > 1.0)
                    col = pinta(col, uCtrl, caja(px, vec2((b0 + b1) * 0.5, cy), vec2((b1 - b0) * 0.5, h), 2.0));
                if (b1 - b0 > 1.0)                               // punta derecha redonda
                    col = pinta(col, uCtrl, caja(px, vec2(b1 - h, cy), vec2(h, h), h));
                if (a1 - a0 > 1.0) {
                    col = pinta(col, uAcento, caja(px, vec2((a0 + a1) * 0.5, cy), vec2((a1 - a0) * 0.5, h), 2.0));
                    col = pinta(col, uAcento, caja(px, vec2(a0 + min(h, (a1 - a0) * 0.5), cy), vec2(min(h, (a1 - a0) * 0.5), h), min(h, (a1 - a0) * 0.5)));
                }
                if (ea > 0.5)                                    // empuje del audio: sobre la parte inactiva, tono claro
                    col = pinta(col, uAudio, caja(px, vec2(b0 + min(ea, b1 - b0) * 0.5, cy), vec2(min(ea, b1 - b0) * 0.5, h), 2.0));
                col = pinta(col, uAcento, caja(px, vec2(xv, cy), vec2(2.0, h + 6.0), 2.0));   // tirador: barra vertical
            }
        } else if (tipo == 3.0) {                                // SWITCH
            float on = step(0.5, d.g);
            if (!g) {
                vec2 c = vec2(uTX0 + 17.0, cy);
                col = pinta(col, mix(uCtrl, uAcento, on), caja(px, c, vec2(17.0, 10.0), 10.0));
                col = pinta(col, uKnob, punto(px, c + vec2(mix(-7.0, 7.0, on), 0.0), 8.0));
            } else {
                // Material 3: 52 x 32; apagado = contorno con punto chico, prendido = relleno con punto grande
                vec2 c = vec2(uTX0 + 26.0, cy);
                float dc = caja(px, c, vec2(26.0, 15.0), 15.0);
                col = pinta(col, mix(uCtrl, uAcento, on), dc);
                if (on < 0.5)
                    col = pinta(col, uLinea, abs(dc + 1.0) - 1.0);           // contorno de 2 px
                vec2 k = c + vec2(mix(-11.0, 11.0, on), 0.0);
                col = pinta(col, on > 0.5 ? uKnob : uLinea, punto(px, k, mix(7.0, 11.0, on)));
            }
        } else if (tipo == 4.0) {                                // BOTON (pulse): pastilla / boton tonal
            col = pinta(col, g ? uTonal : uCtrl, caja(px, vec2(uTX0 + 60.0, cy), vec2(60.0, g ? 13.0 : 10.0), g ? 13.0 : 10.0));
        } else if (tipo == 5.0 || tipo == 6.0) {                 // MENU / PESTANAS
            float x0 = tipo == 6.0 ? uPad : uTX0;
            float x1 = tipo == 6.0 ? uRes.x - uPad : uTX1;
            float n = max(d.a, 1.0);
            float w = (x1 - x0) / n;
            float k = floor(d.g + 0.5);
            if (!g) {                                            // Apple: segmented control (fondo gris, elegido lleno)
                float alto = tipo == 6.0 ? 12.0 : 10.0;
                col = pinta(col, uCtrl, caja(px, vec2((x0 + x1) * 0.5, cy), vec2((x1 - x0) * 0.5, alto), 7.0));
                col = pinta(col, uAcento, caja(px, vec2(x0 + w * (k + 0.5), cy), vec2(w * 0.5 - 2.0, alto - 2.0), 5.0));
            } else {                                             // Material 3: botones segmentados con contorno
                float alto = 14.0;
                float dd = caja(px, vec2((x0 + x1) * 0.5, cy), vec2((x1 - x0) * 0.5, alto), alto);
                float enK = step(x0 + w * k, px.x) * step(px.x, x0 + w * (k + 1.0));
                if (dd < 0.5)
                    col = mix(col, uTonal, enK * clamp(0.5 - dd, 0.0, 1.0));
                col = pinta(col, uLinea, abs(dd + 0.5) - 0.5);                // contorno de 1 px
                for (float j = 1.0; j < 6.0; j++) {                           // divisiones entre segmentos
                    if (j >= n) break;
                    col = pinta(col, uLinea, max(abs(px.x - (x0 + w * j)) - 0.5, abs(px.y - cy) - alto));
                }
            }
        }
    }

    // texto encima (los Text TOP salen blancos sobre transparente: el alfa es la cobertura)
    vec2 uv = vUV.st;
    vec4 t = texture(sTD2DInputs[1], uv);
    col = mix(col, uTxt3, t.b);
    col = mix(col, uTxt, t.r);
    col = mix(col, uTxt2, t.g);
    col = mix(col, uSobre, t.a);
    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
