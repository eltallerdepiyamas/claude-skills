# lzx_sinte — MAINBOW

En la UI se llama **MAINBOW** (antes "SINTE", que era ambiguo con los demás sintes de video; 2026-12-02). Por dentro sigue siendo el módulo `lzx_sinte` y sus presets son los mismos. Su motor (MIDI Mix, mapa, presets, vista MIDI MIX) también lo usan el **RUTT/ETRA** (`modulos/lzx_rutt_etra`) y el **WAAAVES** (`modulos/lzx_waaaves`).

Un **instrumento** de síntesis de video estilo LZX / Mainbow que se toca con el MIDI Mix entero. Vive en una base de visuales (un pad como cualquier visual): cuando está **AL AIRE**, el MIDI Mix deja el rig y toca el MAINBOW.

Reconstrucción inspirada en módulos LZX (Cadet, Prismatic Ray, Staircase, Topogram) y el Mainbow de Chroma Cauldron; no es su firmware.

## Instalar

`proyecto.json` → `"modulos": {"lzx_sinte": true}` y `armar.py`, o a mano:

`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['lzx_sinte']))`

Toma la primera base de visuales libre y escribe `builders/visuales/setup_baseN_sinte.py` (así `build_all.py` lo rehace). Reinstalar = actualizar; conserva las perillas.

## Cómo suena (el patch)

| Bloque | Qué hace |
|---|---|
| **4 GENERADORES (A-D)** | rampa (horizontal, vertical, radial, polar, diamante, diagonal) → onda (seno, triángulo, sierra, cuadrada) → fold → nivel. A se modula con la imagen anterior (feedback), B con A, C con B, D con C (FM). Cada uno puede llevar un LFO lento o los graves. |
| **MEZCLA** | los 4 en cadena con un MODO: suma, multiplica, max, XOR (bits), diferencia, 4 cuadrantes; pliegue final, escalones, contraste, invertir. |
| **KEY** | keyer suave o topograma (bandas en cascada); umbral, suavidad, cuánto entra, invertir. |
| **COLOR** | colorizer con la **paleta del show** (Color1-3), tono, ciclo, color vs luma, brillo. Nunca arcoíris. |
| **FEEDBACK** | la imagen anterior con zoom, giro y corrimiento de color. Tope 0.98. |

Los 5 de siempre (página Visual): Nivel · Velocidad general · Pliegue final · Tono · Escala. Audio: AUDIO 1 mueve el Nivel; AUDIO 2 (graves) el Pliegue final.

## MIDI Mix (mapa fijo, como el contrato de 5 sliders)

| Columna | Perilla 1 · 2 · 3 | Fader | MUTE | REC ARM |
|---|---|---|---|---|
| 1-4 GEN A-D | Frecuencia · Velocidad · Fold | Nivel | Modula: nada → LFO → graves | Rampa (siguiente) |
| 5 MEZCLA | Modo · Pliegue · Escalones | Contraste | Invertir | REINICIAR (los 4 generadores a su inicio) |
| 6 KEY | Umbral · Suavidad · Bandas | Cantidad (de key) | Invertir key | — |
| 7 COLOR | Tono · Ciclo · Color / luma | Brillo | Invertir paleta | — |
| 8 FEEDBACK | Zoom · Giro · Corrimiento | Cantidad | — | Reset feedback |
| MASTER | | Nivel | | |

**BANK < >** = preset anterior / siguiente · **SOLO** = aleatorio.

- **Cuándo manda** (página Sinte → *El MIDI Mix toca esto*): *Cuando está AL AIRE* (default) · *Siempre* · *Nunca*. Mientras manda, `vis_knobs_exec`, `fx_knobs_exec`, los faders de la MEZCLA y la corrección de color del show (`show/color_midi_exec`: sus CC caen en las columnas 6-8) se apagan solos (se conserva el modo VVEB).
- **Faders 1-8**: del instrumento (default) o siguen en la MEZCLA.
- **Sin toma suave** (2026-12-02): la perilla manda su valor de inmediato (brinca). `TOMA_SUAVE = True` en `sinte_ctl.py` la regresa.
- **Fase acumulada** (2026-12-02): cada generador suma velocidad × velocidad general × dt (CHOP `fases`, uniform `u_fase`). Antes era `u_time × velocidad` y, con `absTime` en miles de segundos, mover la perilla (o el audio en la velocidad general) brincaba cientos de ciclos: los generadores avanzaban como locos. *Reiniciar generadores* (página Sinte, REC 5) los regresa a su inicio.
- **Curvas en las perillas** (2026-12-02, `CURVAS` en `sinte_ctl.py`): Velocidad, Zoom y Giro del feedback salen del centro (perilla a la mitad = quieto, con zona muerta), finas cerca del centro y lo extremo al final del giro (Velocidad: 3/4 de giro = 0.23, todo = 1). Frecuencia, Ciclo, Suavidad y Contraste son exponenciales (mitad de giro: 4 ciclos, ciclo 1, contraste ~1). Solo la perilla fisica; los sliders de la UI siguen con todo el rango. El mapa dibuja la perilla donde esta en el aparato.
- **Otros CC**: si el aparato manda otros números, en `proyecto.json` → `"sinte": {"cc_columnas": [17, 21, 25, 29, 47, 51, 55, 59], "cc_master": 63, "notas": {"mute": [...], "rec": [...], "bank_izq": 26, "bank_der": 27, "solo": 28}}` (perilla 1 de cada columna; perillas 2-3 = +1, +2; fader = +3). *Último control* (página Sinte) dice qué llega. Confirmado con el aparato (2026-12-01): CC 17-32 y 47-63; notas MUTE 2, 5 … 23 · REC ARM 4, 7 … 25 · BANK 26 / 27 · SOLO 28.

## Mapa del MIDI Mix

Página Sinte → **Ver mapa del MIDI Mix** abre una ventana con el dibujo del aparato: qué hace cada perilla, fader y botón, su valor en vivo (arco / llenado), lo que se movió se ilumina un momento, y arriba el nombre del instrumento y si el MIDI Mix le está mandando o está en espera. El TOP es `baseN/mapa_midimix` (se puede llevar a la UI).

## Etiquetas para el aparato

`modulos/lzx_sinte/etiquetas_midimix.html`: tiras para imprimir a tamano real (separacion entre columnas ajustable, 25.4 mm de foto) y pegar en el MIDI Mix.

## En la UI de perform (2026-12-02)

Con un instrumento **al aire** (MAINBOW, RUTT/ETRA o WAAAVES), la columna VISUAL suma la vista **MIDI MIX** (junto a PARAMETROS / EN VIVO), que enseña el que esté al aire, y se pasa sola a ella: arriba el mapa del MIDI Mix en vivo, abajo ◀ preset ▶ y ALEATORIO. Al salir del aire regresa a PARAMETROS.

**El mapa se toca** (2026-12-10): con mouse o pantalla táctil hace lo mismo que el aparato, mande o no el MIDI Mix. Perilla = arrastrar hacia arriba / derecha (sube) o abajo / izquierda (baja), con las mismas curvas del aparato; las perillas de menú (Modo, Entrada A / B) cambian de opción; fader (y MASTER) = va a donde se toca y se arrastra; MUTE / REC ARM = un toque. Lo que se toca se ilumina igual que al mover el aparato. Zona de toque `sinte_mapa_toque` + `sinte_mapa_drag` → `uimod_sinte.tocar()`. Sirve para cualquier instrumento (usa `COLUMNAS` / `MUTE` / `REC` / `CURVAS` de su `sinte_ctl`). Probado en SINTES_LAB con clics simulados (`interactMouse`) en los 3 instrumentos; falta probarlo con el dedo en la pantalla táctil.

La arma `modulos/lzx_sinte/ui.py` (la corre `setup_ui.py`).

## Instrumentos ligeros: HOWLER y SANDIN IP (2026-12-10)

Un visual normal del catálogo se vuelve instrumento sin shader ni páginas nuevas: `modulos/lzx_sinte/ligero.py` reparte los parámetros que ya tiene (5 sliders + extras) en columnas del MIDI Mix y le da lo de cualquier instrumento: página Sinte, presets, aleatorio, mapa (que se toca) y vista MIDI MIX. Los controles sin uso salen apagados en el mapa y no hacen nada.

| Instrumento | Columna 1 (perillas · FADER) | Columna 2 | Botones |
|---|---|---|---|
| **HOWLER** (`visuales/howler`) | WARP: Frecuencia · Fase · Profundidad · RETENCIÓN | SEED: Bandas · Entrada · Tono · VELOCIDAD | REC 1 = reset feedback |
| **SANDIN IP** (`visuales/sandin_ip`) | CAMPO: Fold · Warp · Giro · VELOCIDAD | COLORIZER: Bandas · Suavidad · Tono | — |

MASTER = Nivel · BANK < > = preset · SOLO = aleatorio, como los demás. Presets de fábrica en `visuales/<nombre>/presets.json`; los del show en `control/<nombre>_presets.json`.

Otro visual: en su `setup.py`, antes de `build_visual`, `exec` de `ligero.py` y `CONFIG['extra'] = instrumento_ligero('Nombre', 'visuales/<nombre>/<nombre>_ctl.py', COLS)`; el `<nombre>_ctl.py` lleva `COLUMNAS` / `MUTE` / `REC` / `CURVAS` / presets (copiar el de howler). Ojo: con el instrumento al aire el MIDI Mix entero es suyo (las columnas vacías no hacen nada y los faders dejan la MEZCLA; página Sinte → *Faders 1-8* → *Siguen en la MEZCLA* lo cambia).

## El mapa siempre grande (2026-12-10)

Regla del usuario: el mapa del MIDI MIX conserva su tamaño completo (624 x 335 en la columna VISUAL); chico "no vale la pena que se vea". Lo que le quita alto son las filas de miniaturas de arriba, así que con **más de 6 sintes** la pestaña SINTES los enseña como **fichas con su nombre** (2 filas de 7, sin miniatura; hasta 16) en vez de miniaturas (`thumbs()` en `setup_ui.py`). Con 13 sintes la UI había regresado a dos filas de miniaturas por canal y el mapa quedó en 425 x 228.

- **MAPA GRANDE** (fila de abajo de la vista): abre el mapa del instrumento al aire en una ventana aparte (1312 x 704, centrada), que también se toca. Otra vez = la cierra; al cambiar de instrumento la ventana lo sigue. Es la misma de *Sinte → Ver mapa del MIDI Mix*, que salía en negro (el panel buscaba `../mapa_midimix`).
- **Solo sintes** (`proyecto.json` → `"ui_solo_sintes": true`): la columna VISUAL enseña solo los sintes, sin pestañas VISUALES | SINTES. Para labs de sintes; en la plantilla va en `false`.

## INFO de cada instrumento (2026-12-10)

Botón **INFO** en la fila de abajo de la vista MIDI MIX: abre un panel con el `INFO.md` del instrumento que está al aire (qué es · para empezar · qué mover · ojo; unas 20 líneas). Tocar el panel o INFO lo cierra; cambiar de visual o de vista también. El archivo vive junto al `_ctl.py` del instrumento (`modulos/lzx_<x>/INFO.md`, `visuales/<nombre>/INFO.md`) y se lee cada vez que se abre: se edita el `.md` y se vuelve a abrir. Formato: `# título`, `## sección`, `- viñeta`; cabe lo que cabe en el panel (unas 27 líneas de 70 letras). Un instrumento nuevo solo necesita su `INFO.md`; la ruta la guarda `sinte.py` en la base (`info_md`).

## VIDEOMANCER: una caja, once programas (2026-12-10)

Antes eran seis pads sueltos (SABATTIER, STIC, GLORIOUS, ELASTICA, ISOTHERM, SCRAMBLE). El usuario notó que sus aleatorios se parecían: cada uno daba vueltas sobre un único patrón fijo. Ahora son **un instrumento** (`visuales/videomancer`, base9) con menú **Programa**, como el aparato de LZX: 6 perillas + 5 switches que cambian de oficio con el programa.

- **Fuente**: las **cámaras** del rig (`/project2/base17/switch1`; es el default cuando el show tiene) · **patrón propio** en 5 formas (manchas, aros y barras, calor, carta de ajuste, tiras) · las dos. Sin cámaras sale el patrón.
- **ALEATORIO** cambia también de programa y de patrón (nunca prende el parpadeo de Stic ni cambia la fuente).
- **Al girar a otro programa los 5 switches se apagan** (`al_cambiar` en `videomancer_ctl.py`): lo que era DOBLE en Sabattier es el PARPADEO (estrobo de 20 Hz) de Stic. Un preset sí pone sus switches.
- Presets: 39 de fábrica (4 por programa de los seis primeros, convertidos de los paquetes viejos; 3 por cada programa nuevo).
- **Programas 6-10** (mismo día): V-HOLD (barra rodando) · DECAY (bits de color rotos por bloques) · GRABADO (trama que sigue la luz) · PARALLAX (la luz como profundidad) · STIPPLE (pop art; program oficial de LZX). Las ideas de 6 a 9 salen de las descripciones de la librería comunitaria del Videomancer y del HDK-01 (`research/panorama_sintesis_video_2026.md`); el código es propio. Un programa nuevo = una función en el shader + una entrada en cada lista de `DIN` (setup.py) + `MODOS` (videomancer_ctl.py) + el menú `PROGRAMAS`.

| Columna | Perillas · FADER | MUTE / REC |
|---|---|---|
| 1 PROGRAMA | Programa · Perilla 1 · Perilla 2 · MEZCLA | switch 1 (modo; 2 o 4 opciones según el programa) / switch 2 |
| 2 AJUSTE | Perilla 3 · 4 · 5 · PERILLA 6 | switch 3 / switch 4 |
| 3 COLOR | Tono · Tinte o Saturación · Ciclo | switch 5 |
| 4 FUENTE | Patrón (forma) · Detalle · VELOCIDAD | fuente |

Qué hace cada perilla y switch en cada programa: tabla en `visuales/videomancer/videomancer_ctl.py`; el mapa lo dice solo.

**Etiquetas que cambian con un menú** (`mapa.py`, `DIN`): en `COLS` una perilla o fader con etiqueta `'#Param'` toma su texto de `din=(menu, {Param: [una por opción del menú]})` de `instrumento_ligero`; una entrada que es lista = las opciones de ese switch. `avisar='Programa'` hace que el cambio de ese parámetro llame `al_cambiar(nombre)` del `_ctl.py`.

Diferencias con el equipo (reconstrucción desde los manuales; el VHDL no es público): ELASTICA mueve también el color; ISOTHERM no tiene rango automático; en SCRAMBLE *Decodificar* es "cuánto regresa a su lugar" y ya no hay "la luz mueve el corte"; los 16 colores de STIC salen de la paleta del show.

## SPECTRE, SLITSCAN y SMOOTHLIFE (2026-12-10)
Tres sintes nuevos, paquetes del catálogo con instrumento ligero (base10-12 en SINTES_LAB):
- **SPECTRE** (`visuales/spectre`, genera): imagen con pura lógica, idea del EMS Spectre: contadores H y V, dos osciladores, una forma y compuertas AND / OR / XOR / NAND; 4 bits = 16 colores de la paleta. Las tres fases (corrimiento H, V, deriva) son acumuladas con `fase_de()` de `ligero.py`.
- **SLITSCAN** (`visuales/slitscan`, procesa): vórtice temporal. `fuente` (cámaras o patrón propio, media resolución) → `memoria` (Texture 3D TOP, 60 cuadros, ~125 MB) + `tmapa` (mapa de tiempo: vertical, horizontal, radial con torsión, reloj, ruido, cuadros) → `tiempo` (Time Machine TOP) → `glsl1` (saturación, tinte por edad, mezcla). CONGELAR apaga la memoria.
- **SMOOTHLIFE** (`visuales/smoothlife`, genera): juego de la vida continuo (Rafler 2011). `vida` simula a 360 líneas con su `feedback1` (625 lecturas por celda, ~4 ms de GPU en la RTX 2060); `glsl1` solo pinta. SEMBRAR = Resetfb (el feedback toma `semilla`). Con radios chicos las reglas dan laberinto, por eso el rango es 4-12.
- Un shader auxiliar dentro de la base: `T._shader_dat` + `T._glsl` + `T._bind_vectors` en el `extra()` del setup (ver los dos últimos). No llamar a un nodo `mapa*`: esos nombres son del mapa del MIDI MIX.
- Fichas de la UI: un renglón por clase; con más de 5 en una clase el letrero se angosta (GENERAN / PROCESAN) y el nombre baja a 9 pt, para no encoger el mapa.

## Clases: GENERAN / PROCESAN VIDEO (2026-12-10)

Cada instrumento guarda su clase al construirse (`sinte_clase` en el storage de la base; `CLASE` en el módulo o `clase=` en `instrumento_ligero`): **generador** = hace su imagen (Howler, Sandin IP, Mainbow, Hypno, Eyesy) · **procesador** = trabaja sobre video (Rutt/Etra, Waaaves, Videomancer). Con fichas (más de 6 sintes) la UI los pone en dos filas con su letrero (`thumbs()` en `setup_ui.py`).

## GUARDAR un preset desde la UI (2026-12-10)

Botón **GUARDAR** en la fila de abajo de la vista MIDI MIX: guarda el patch como "Mi preset N" en `control/<instrumento>_presets.json` del show (sin teclado). Queda en la lista de ◀ ▶. Con nombre: página Sinte → Nombre del preset + Guardar preset.


## Presets

- **De fábrica** (`modulos/lzx_sinte/presets.json`): Sandin 70s · Barras de color · Moiré · Túnel feedback · Topograma · Plasma digital.
- **Del show**: Nombre + **Guardar** → `control/sinte_presets.json`. Salen en el mismo menú.
- **Aleatorio**: patch nuevo dentro de rangos que se ven bien (no toca nivel, colores ni audio).
- Cargar un preset limpia la estela.
- Un preset que sirva para todos los shows se pasa a `presets.json` de la plantilla.

## Pendiente

- MODO APRENDER MIDI (el del rig) para mover un control a otra perilla solo en ese show.
- Entrada de cámara (procesar video como el Videomancer) y "programs" con otros algoritmos usando las mismas perillas.
