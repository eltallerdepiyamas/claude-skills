# lzx_eyesy — EYESY

Un **instrumento de osciloscopio**: la onda del audio dibuja la imagen. Se toca con el MIDI Mix (o tocando el mapa en la UI), con el mismo motor que el MAINBOW (`lzx_sinte`). Vive en una base de visuales.

Viene del proyecto EYESY del usuario (2026-07, antes del boilerplate): las familias *scope*, *barras* y *spectrum* de los modes de fábrica del EYESY de Critter & Guitari re-interpretadas en GLSL. Aquí son un solo shader con MODO, con la **paleta del show** en lugar de los 8 colores del original, y con estela. No usa código de Critter & Guitari.

## Instalar

`proyecto.json` → `"modulos": {"lzx_eyesy": true}` y `armar.py`, o a mano:

`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['lzx_eyesy']))`

Toma la primera base de visuales libre y escribe `builders/visuales/setup_baseN_eyesy.py`.

## Modos

Línea · Rayos (de un ancla que viaja a la onda) · Área rellena · Barras con bolita · Barras acostadas · Dos paneles · Tres espejos · Espectro en los bordes · Espectro al centro · Anillo · Rejilla de figuras.

**Familias de figuras (2026-12-10, 21 modos en total):** Rayos radiales · Brazos que giran (con una figura en la punta) · Perímetro (la onda en los cuatro bordes) · Líneas al golpe · Figuras al golpe · Fila que rebota · Gusano · Red (cuerdas de un círculo) · Cara (la boca es la onda, los ojos el volumen) · Rebote. Se manejan con la columna 6 **FIGURAS**: Cantidad (1-32) · Tamaño · Cambio solo · RELLENO, y MUTE 6 = forma (círculo / triángulo / cuadro; en *Líneas al golpe*: horizontales / verticales / las dos). Los modos **al golpe** reparten sus figuras de nuevo con cada kick del audio del rig (`ey_trig` cuenta los golpes); **Cambio solo** las reparte sin golpe (a 0 = solo con el kick).

"Espectro" es la magnitud de la onda, como en el original; no es un FFT.

## De dónde sale la onda

`ey_audio` lee el audio crudo del rig (`/project2/audio/audio_gain`, las muestras, no las bandas) y `ey_onda` lo vuelve un TOP de una fila. GANANCIA lo sube; VENTANA dice cuánta onda entra (chica = onda ancha y lenta). **ONDA PROPIA** suma un seno para que el visual viva sin audio (a 0 = solo audio).

## MIDI Mix

| Columna | Perilla 1 · 2 · 3 | Fader | MUTE | REC ARM |
|---|---|---|---|---|
| 1 ONDA | Modo · Amplitud · Posición | Grosor | Espejo | — |
| 2 DETALLE | Puntos · Sombra · Bolita | Ganancia | — | — |
| 3 COLOR | Tono · Ciclo · Fondo | Color (vs blanco) | Invertir paleta | — |
| 4 ESTELA | Zoom · Giro · Retícula | Estela | — | Borrar estela |
| 5 MOVIMIENTO | Ventana · Onda propia · Golpe | Velocidad | — | — |
| 6 FIGURAS | Cantidad · Tamaño · Cambio solo | Relleno | Forma | — |
| MASTER | | Nivel | | |

**BANK < >** = preset · **SOLO** = aleatorio. Los 5 de siempre: Nivel · Velocidad · Amplitud · Tono · Grosor.

## Presets de fábrica

Scope · Sombra · Rayos · Montaña · Barras · Paneles · Espectro · Bordes · Anillo · Rejilla · Radial · Brazos · Perimetro · Lineas · Confeti · Fila · Gusano · Red · Cara · Rebote. Los del show: `control/eyesy_presets.json`. Un preset no cambia el nivel ni la ganancia del audio.

## Falta

Del catálogo EYESY (`eyesy-catalog.md` del skill `td-vj-builder`) ya hay al menos un modo de casi todas las familias. No están: perímetro de arcos, barras LFO (las dos barras viajeras), la aguja rotatoria, los béziers, la boca con dientes y las variantes de cada familia (el original tiene 34 modes). La estela suma por máximo: con figuras rellenas y Ciclo alto se va a blanco; bajar Estela.

Los modos nuevos se probaron en SINTES_LAB sin kick real (el audio del lab casi no suena): el reparto al golpe se vio solo con *Cambio solo*.

Probado en SINTES_LAB (2026-12-10) con clics simulados y con el audio del lab muy bajo (pico 0.03). Falta verlo con música a nivel real y con el MIDI Mix físico.
