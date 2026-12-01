# lzx_sinte — SINTE

Un **instrumento** de síntesis de video estilo LZX / Mainbow que se toca con el MIDI Mix entero. Vive en una base de visuales (un pad como cualquier visual): cuando está **AL AIRE**, el MIDI Mix deja el rig y toca el SINTE.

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
| 5 MEZCLA | Modo · Pliegue · Escalones | Contraste | Invertir | — |
| 6 KEY | Umbral · Suavidad · Bandas | Cuánto key | Invertir key | — |
| 7 COLOR | Tono · Ciclo · Color / luma | Brillo | Invertir paleta | — |
| 8 FEEDBACK | Zoom · Giro · Corrimiento | Cantidad | — | Reset feedback |
| MASTER | | Nivel | | |

**BANK < >** = preset anterior / siguiente · **SOLO** = aleatorio.

- **Cuándo manda** (página Sinte → *El MIDI Mix toca el SINTE*): *Cuando está AL AIRE* (default) · *Siempre* · *Nunca*. Mientras manda, `vis_knobs_exec`, `fx_knobs_exec` y los faders de la MEZCLA se apagan solos (se conserva el modo VVEB).
- **Faders 1-8**: del SINTE (default) o siguen en la MEZCLA.
- **Toma suave**: una perilla no brinca el valor; lo agarra cuando pasa por donde está.
- **Otros CC**: si el aparato manda otros números, en `proyecto.json` → `"sinte": {"cc_columnas": [17, 21, 25, 29, 47, 51, 55, 59], "cc_master": 63, "notas": {"mute": [...], "rec": [...], "bank_izq": 25, "bank_der": 26, "solo": 27}}` (perilla 1 de cada columna; perillas 2-3 = +1, +2; fader = +3). *Último control* (página Sinte) dice qué llega. Pendiente confirmar con el aparato.

## Mapa del MIDI Mix

Página Sinte → **Ver mapa del MIDI Mix** abre una ventana con el dibujo del aparato: qué hace cada perilla, fader y botón, su valor en vivo (arco / llenado), lo que se movió se ilumina un momento, y arriba si el MIDI Mix está mandando al SINTE o en espera. El TOP es `baseN/mapa_midimix` (se puede llevar a la UI).

## Presets

- **De fábrica** (`modulos/lzx_sinte/presets.json`): Sandin 70s · Barras de color · Moiré · Túnel feedback · Topograma · Plasma digital.
- **Del show**: Nombre + **Guardar** → `control/sinte_presets.json`. Salen en el mismo menú.
- **Aleatorio**: patch nuevo dentro de rangos que se ven bien (no toca nivel, colores ni audio).
- Cargar un preset limpia la estela.
- Un preset que sirva para todos los shows se pasa a `presets.json` de la plantilla.

## Pendiente

- MODO APRENDER MIDI (el del rig) para mover un control a otra perilla solo en ese show.
- Entrada de cámara (procesar video como el Videomancer) y "programs" con otros algoritmos usando las mismas perillas.
- Llevar el mapa del MIDI Mix a la UI de perform (hoy es ventana).
