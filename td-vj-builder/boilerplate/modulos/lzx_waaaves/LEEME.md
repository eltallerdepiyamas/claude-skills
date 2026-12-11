# lzx_waaaves — WAAAVES

Un **instrumento** de **feedback de video** que se toca con el MIDI Mix entero, como el MAINBOW y el RUTT/ETRA (mismo motor de `lzx_sinte`). Dos entradas (cámara, escena, MAINBOW o RUTT/ETRA) caen en un **bucle**: la imagen anterior regresa con zoom, giro, vórtice, desplazamiento, delay de hasta 30 cuadros, color de la paleta, warp y simetría, y una **key** decide por dónde entra la fuente nueva.

Reconstrucción inspirada en VIDEO_WAAAVES / WAAAVE_POOL de Andrei Jay (feedback de framebuffer). No es su código.

## Instalar

`proyecto.json` → `"modulos": {"lzx_waaaves": true}` y `armar.py`, o a mano:

`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['lzx_waaaves']))`

Toma la primera base de visuales libre y escribe `builders/visuales/setup_baseN_waaaves.py`, así `build_all.py` lo rehace.

## Cómo funciona

| Pieza | Qué hace |
|---|---|
| **FUENTE** | A y B (cámara, escena, MAINBOW o RUTT/ETRA), con su desenfoque, se mezclan en `mezcla_ab`: cruce, B en lo oscuro de A, suma, diferencia o multiplica. |
| **BUCLE** | La vuelta anterior (`feedback1`) regresa con zoom, giro, centro, vórtice (gira más en el centro), desplazamiento, ondas (warp), espejo / caleidoscopio, pixelado, sangrado y aberración RGB. FEEDBACK (< 0.98) es cuánto regresa. |
| **DELAY** | `eco_cache` guarda las últimas 30 vueltas a media resolución; ECO mezcla la de hace DELAY cuadros. Sin eco no graba. |
| **COLOR** | La luz de cada vuelta recorre la **paleta del show** (tono por vuelta, imagen / paleta), con la misma luz para no sumar energía al bucle. |
| **NEGATIVO** | Ganancia negativa (la vuelta se invierte), con tope 0.4: invertir del todo cada vuelta parpadea a 15 Hz como estrobo. |
| **KEY** | La fuente entra donde su luz pasa el UMBRAL (o lo contrario, con invertir key); en lo demás queda la estela. |
| **NIVEL** | Un Level TOP **fuera** del bucle: bajar el nivel no apaga la estela. |

Red de la base: `ent_a` / `ent_b` → `suave_a` / `suave_b` → `mezcla_ab` → `glsl1` (`shaders/visuales/waaaves.glsl`) ← `feedback1` ← `eco_chico` → `eco_cache` · `glsl1` → `nivel` → `bypass` → `out1`.

La mezcla A / B va en su propio shader porque el GLSL TOP no deja conectar una cuarta entrada desde Python en el mismo cuadro.

Los 5 de siempre (página Visual): Nivel · Velocidad general (escala todo lo que cambia por vuelta) · Warp · Tono · Feedback.

Rendimiento en el lab (RTX 2060, 1080p, con eco): unos 2.5 ms de GPU en total.

## MIDI Mix

| Columna | Perilla 1 · 2 · 3 | Fader | MUTE | REC ARM |
|---|---|---|---|---|
| 1 FUENTE | Entrada A · Entrada B · Cómo se mezclan | Mezcla A / B | Cambiar A / B | — |
| 2 KEY | Umbral · Suavidad · Desenfoque | Cuánto entra la fuente | Invertir key | — |
| 3 BUCLE | Zoom · Giro · Centro | Feedback | Congelar | Reset estela |
| 4 MOVER | Desplazar X · Desplazar Y · Delay | Eco | — | — |
| 5 COLOR | Tono por vuelta · Imagen / paleta · Aberración | Negativo | Invertir paleta | — |
| 6 WARP | Ondas: velocidad · Ondas: frecuencia · Vórtice | Warp | — | — |
| 7 ESPEJO | Espejo (nada, H, V, cuatro, caleido) · Segmentos · Pixelar | Sangrado | — | — |
| 8 AUDIO | Graves → zoom · Agudos → giro · Golpe → negativo | Audio (cuánto) | — | — |
| MASTER | | Nivel | | |

**BANK < >** = preset anterior / siguiente · **SOLO** = aleatorio (bucle nuevo; no toca entradas, nivel, colores ni audio).

- Zoom, Giro, Centro, Desplazar, Tono por vuelta, Ondas y Vórtice salen del centro: perilla a la mitad = quieto. Frecuencia y Suavidad son exponenciales (`CURVAS` en `waaaves_ctl.py`).
- **Congelar** (MUTE 3): la imagen se queda tal cual, sin bucle ni fuente.
- Cuándo manda y los faders: igual que el MAINBOW (página Sinte).

## Presets

- **De fábrica** (`modulos/lzx_waaaves/presets.json`): Espiral · Túnel · Caleido · Eco largo · Aguas · Vórtice · Solarizado.
- **Del show**: Nombre + **Guardar** → `control/waaaves_presets.json`.
- Un preset no cambia las entradas A / B.

## Archivos

`waaaves.py` (la base: páginas, red y armado; carga `lzx_sinte/sinte.py` y cambia lo propio) · `waaaves_ctl.py` (columnas, botones, curvas, presets y aleatorio) · `mezcla_ab.glsl` (la fuente) · `shaders/visuales/waaaves.glsl` (el bucle) · `ui.py` (vista MIDI MIX, la de `lzx_sinte`).
