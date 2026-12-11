# lzx_hypno — HYPNO

Un **instrumento** de **dos osciladores de formas** que se toca con el MIDI Mix entero (o tocando el mapa en la UI), como el MAINBOW, el RUTT/ETRA y el WAAAVES (mismo motor de `lzx_sinte`). Vive en una base de visuales: cuando está **AL AIRE**, el MIDI Mix deja el rig y toca el HYPNO.

Reconstrucción inspirada en el Hypno de Sleepy Circuits (dos osciladores de formas + feedback). No es su firmware.

## Instalar

`proyecto.json` → `"modulos": {"lzx_hypno": true}` y `armar.py`, o a mano:

`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['lzx_hypno']))`

Toma la primera base de visuales libre y escribe `builders/visuales/setup_baseN_hypno.py`, así `build_all.py` lo rehace.

## Cómo funciona

| Pieza | Qué hace |
|---|---|
| **OSC A / OSC B** | Cada uno dibuja una forma: barras, círculos, polígono, ráfaga (rayos), cuadrícula o espiral; con su frecuencia, su giro (gira solo, acumulado: mover la perilla no brinca), su ganancia y borde duro. |
| **MODULACIÓN** | FM cruzada: B mueve la fase de A y A la de B. LADOS = lados del polígono / brazos de la espiral. **HYPER**: la imagen anterior (feedback) también mueve la fase. |
| **MEZCLA** | Suma, multiplica, diferencia, max o *B recorta a A*, con balance A / B; deriva (corre la fase), pliegue, contraste, invertir. |
| **COLOR** | Colorizer con la **paleta del show** (Color1-3); TONO DE B = cuánto corre B la paleta (dos tintas que se persiguen). Nunca arcoíris. |
| **FEEDBACK** | La imagen anterior con zoom, giro y corrimiento de color. Tope 0.98. |
| **FORMA** | Espejo (horizontal, vertical, cuatro, caleidoscopio), escalones, brillo. |
| **AUDIO** | Graves → frecuencia · agudos → giro · golpe → destello. |

Los 5 de siempre (página Visual): Nivel · Velocidad general · Pliegue · Tono · Escala.

## MIDI Mix

| Columna | Perilla 1 · 2 · 3 | Fader | MUTE | REC ARM |
|---|---|---|---|---|
| 1 OSC A | Forma · Frecuencia · Giro | Ganancia | Borde duro | — |
| 2 OSC B | Forma · Frecuencia · Giro | Ganancia | Borde duro | — |
| 3 MODULA | FM B > A · FM A > B · Lados | Pliegue | Hyper | — |
| 4 MEZCLA | Modo · Balance · Deriva | Contraste | Invertir | — |
| 5 COLOR | Tono · Tono de B · Ciclo | Color (vs luma) | Invertir paleta | — |
| 6 FEEDBACK | Zoom · Giro · Corrimiento | Cantidad | — | Reset feedback |
| 7 FORMA | Espejo · Segmentos · Escalones | Brillo | — | — |
| 8 AUDIO | Graves · Agudos · Golpe | Audio | — | — |
| MASTER | | Nivel | | |

**BANK < >** = preset · **SOLO** = aleatorio. Giro, deriva, zoom y giro del feedback: perilla a la mitad = quieto.

## Presets de fábrica

Ojo · Moiré · Panal · Túnel · Galaxia · Tablero · Hyper (`presets.json`). Los del show: `control/hypno_presets.json`.

## Archivos

`hypno.py` (páginas, red y armado; carga `lzx_sinte/sinte.py`) · `hypno_ctl.py` (columnas, botones, curvas, presets y aleatorio) · `shaders/visuales/hypno.glsl` · `ui.py` (vista MIDI MIX, la de `lzx_sinte`).

Probado en SINTES_LAB (2026-12-10): 32 controles responden desde el mapa, ~0.2 ms de GPU a 1920x1080. Falta probarlo con el MIDI Mix físico.

## Ideas del Hypno 2 (2026-12-10)

Del manual del Hypno 2 (dos canales que pueden ser video, ganancias que restan, key en el feedback):

- **RESTA** (REC 1 / REC 2): ese oscilador le quita al otro (en *Suma*); en los demás modos entra invertido.
- **KEY del feedback** (MUTE 6: nada → luces → tapa): *luces* = solo regresa lo claro de la imagen anterior (estela limpia); *tapa* = la imagen anterior cubre a la nueva donde es clara y se va apagando (capas). Umbral en la página Bucle.
- **Forma CÁMARAS**: la séptima forma de los osciladores es la luz de las cámaras del rig (`/project2/base17/switch1`); Frecuencia = zoom, y la FM del otro oscilador la tuerce. Sin cámaras da negro.
- Presets nuevos: Resta · Llave · Camara. Lo que NO está: cargar clips o shaders por canal y el sampler que graba la salida.
