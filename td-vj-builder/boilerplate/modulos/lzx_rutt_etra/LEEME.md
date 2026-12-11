# lzx_rutt_etra — RUTT/ETRA

Un **instrumento** de video que se toca con el MIDI Mix entero, como el MAINBOW (`lzx_sinte`), pero en vez de generar la imagen **la procesa**: la entrada (cámara, escena o el MAINBOW) se vuelve un barrido de **líneas** que el brillo levanta, en plano (como el aparato de 1973) o en 3D hacia la cámara, con giro, perspectiva, estela y audio.

Reconstrucción inspirada en el Rutt/Etra Scan Processor (Steve Rutt y Bill Etra, 1972). No es su circuito.

## Instalar

`proyecto.json` → `"modulos": {"lzx_rutt_etra": true}` y `armar.py`, o a mano:

`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['lzx_rutt_etra']))`

Toma la primera base de visuales libre y escribe `builders/visuales/setup_baseN_rutt_etra.py`, así `build_all.py` lo rehace. Usa el motor de `lzx_sinte`: el MIDI Mix, el mapa, los presets y la vista MIDI MIX son los mismos, solo cambian los controles.

## Cómo funciona

| Pieza | Qué hace |
|---|---|
| **ENTRADA** | Dos fuentes, A y B (cámara, escena o MAINBOW), con una MEZCLA A / B, un suavizado (blur) y la escala. |
| **LÍNEAS** | Geometría fija de 300 cintas de 360 puntos; el shader enseña solo las que pide LINEAS, así que mover esa perilla no recalcula nada. El grosor va en pixeles de pantalla: la cinta se abre en el vertex shader. |
| **RELIEVE** | El brillo de la entrada levanta la línea. UMBRAL hace que lo oscuro no se levante, CURVA da la forma y RUIDO la deflexión. Con PROFUNDIDAD = 0 el relieve sube en la pantalla; con 1 va hacia la cámara. |
| **GIRO / CÁMARA** | Giro X / Y / Z, zoom (el golpe da zoom), perspectiva y scroll. *Gira solo* y *Scroll* se acumulan en el CHOP `mov`, así no brincan al mover la velocidad. |
| **COLOR** | Paleta del show (tono, ciclo) o el color de la imagen (COLOR IMG), brillo, y FONDO (la entrada detrás de las líneas). |
| **ESTELA** | Feedback con zoom, giro, corrimiento de color y cantidad. |

Red de la base: `ent_a` / `ent_b` → `ent_mezcla` → `ent_suave` → GLSL MAT `rutt_mat` (`rutt_vert.glsl` + `rutt_frag.glsl`) en `rutt_geo` → `rutt_render` → `glsl1` (`shaders/visuales/rutt_etra.glsl`: fondo, estela y nivel).

Los 5 de siempre (página Visual): Nivel · Velocidad general · Relieve · Tono · Líneas.

Rendimiento en el lab (RTX 2060, 1080p): render 0.5 ms y acabado 0.2 ms de GPU.

## MIDI Mix

| Columna | Perilla 1 · 2 · 3 | Fader | MUTE | REC ARM |
|---|---|---|---|---|
| 1 LINEAS | Líneas · Grosor · Suavizado | Brillo | Verticales | — |
| 2 RELIEVE | Umbral · Curva · Ruido | Relieve | Invertir relieve | — |
| 3 GIRO | Giro X · Giro Y · Giro Z | Zoom | Gira solo | CENTRAR |
| 4 CAMARA | Velocidad · Scroll · Perspectiva | 3D (profundidad) | — | — |
| 5 ENTRADA | Entrada A · Entrada B · Escala | Mezcla A / B | Espejo | — |
| 6 COLOR | Tono · Ciclo · Color de la imagen | Fondo | Invertir paleta | — |
| 7 ESTELA | Zoom · Giro · Corrimiento | Cantidad | — | Reset estela |
| 8 AUDIO | Graves → relieve · Agudos → ruido · Golpe → zoom | Audio (cuánto) | — | — |
| MASTER | | Nivel | | |

**BANK < >** = preset anterior / siguiente · **SOLO** = aleatorio (relieve nuevo; no toca entradas, nivel, colores ni audio).

- **CENTRAR** (REC 3, o página Camara): de frente, sin giro, y *gira solo* de regreso a 0.
- ENCUADRE (2026-12-10): el Relieve ya no agranda ni corta la imagen. Antes levantaba las lineas HACIA la camara (la perspectiva hacia un zoom) o hacia arriba (se cortaba el techo); ahora lo mas brillante queda en el plano de la pantalla y lo oscuro se va al fondo, y en plano la imagen se encoge lo justo para caber. El Zoom sigue siendo la perilla 3-fila 2; los presets se ven un poco mas chicos que antes.
- Giros, Scroll, Zoom y Giro / Zoom de la estela salen del centro: perilla a la mitad = quieto. Líneas, Grosor, Curva, Escala y Ciclo son exponenciales (`CURVAS` en `rutt_ctl.py`).
- Cuándo manda y los faders: igual que el MAINBOW (página Sinte).

## Presets

- **De fábrica** (`modulos/lzx_rutt_etra/presets.json`): Clásico 1973 · Paisaje · Cortina · Fantasma · Holograma.
- **Del show**: Nombre + **Guardar** → `control/rutt_etra_presets.json`.
- Un preset no cambia las entradas A / B: la imagen sigue viniendo de donde la pusiste.

## Archivos

`rutt.py` (la base: páginas, red y armado; carga `lzx_sinte/sinte.py` y cambia lo propio) · `rutt_ctl.py` (columnas, botones, curvas, presets y aleatorio; se pega al final de `sinte_ctl.py`) · `rutt_vert.glsl` / `rutt_frag.glsl` (GLSL MAT) · `shaders/visuales/rutt_etra.glsl` (acabado) · `ui.py` (vista MIDI MIX, la misma de `lzx_sinte`).
