# Panorama de la síntesis de video 2024-2026: qué reconstruir (2026-12-10)

Investigación en web. **[DOC]** = fuente primaria · **[INF]** = inferido, sin verificar.
**No se pudo leer:** Reddit (r/videosynthesis), Perfect Circuit (403), ModWiggler (403), y los sitios de BPMC, Sleepy Circuits, Critter & Guitari, Cathodemer, Visible Signals, Special Stage Systems. Lo de "comunidad" sale de Scanlines y del foro de LZX, no de Reddit.
Andrei Jay y LoFi Future: `research/andrei_jay_lofi_future.md`.

## Novedades de lo que ya tenemos

- **Videomancer** [DOC, lzxindustries.net/products/videomancer]: $999, en stock. La página oficial lista stipple ("Pop Art Posterize"), glorious, scramble, elastica, isotherm y stic. **Stipple nos falta.** Sabattier y Howler no aparecen en esa página.
- **Librería comunitaria de Videomancer** [DOC, github.com/lzxindustries/videomancer-community-programs]: unos 130 programas, GPL-3.0, cada uno con README de algoritmo y parámetros. Formato fijo: 6 perillas, 5 switches, 1 fader: el mismo de nuestro VIDEOMANCER. (GPL-3.0: tomar la idea del README, no el VHDL.)
- **Chromagnon** (LZX): sigue en preventa, $1,599; hay gente revendiendo preórdenes de 2021.
- **Hypno 2**: €1,649 (Schneidersladen).

## Programas comunitarios de Videomancer que valen la pena

| Programa | Qué hace | Clase |
|---|---|---|
| slitscan | La imagen en 2-128 bandas; cada banda lee un momento distinto (0.07 a 4 s) según una escalera (rampa, pliegue, azar, onda) | procesador |
| vhold | Barra de V-hold rodando con vaivén; las filas se comprimen bajo la barra y brillan | procesador |
| syncbleed | Artefactos de compuesto: smear y retardo de croma, dot crawl, filas comprimidas | procesador |
| dropout | Daño VHS: barras desplazadas y sostenidas, pérdida de croma, banda de head-switch con nieve | procesador |
| afterglow / shearline | Cada línea redibuja la de arriba corrida: ecos y estelas diagonales tipo cometa | procesador |
| parallax | La luma como profundidad: las zonas se corren de lado con una cámara virtual | procesador |
| hallway | Paneles espejados vistos por lente de barril con franja cromática | procesador |
| daedalus / hatchglass / ridgeline | La imagen como grabado: greca, crosshatch o trama cuyo grosor sigue la luz | procesador |
| triangulator / teletext | Mosaico de triángulos · celdas de glifos elegidos por la luz | procesador |
| orbifold / pipedream / warpfield / oracle | Anillos con zoom infinito · tubos de Truchet · campo de estrellas · barras y ojo | generador |
| ca_smoothlife | Autómata SmoothLife sembrado por el video | las dos |
| rgb_bit_logic | Cada canal combinado bit a bit con una máscara (AND, OR, XOR, LFSR) | procesador |

## Hardware

- **Recursion Studio HD / 4K** (Entropy & Sons; $899 / $1,600): basado en shaders. Fractalizador caleidoscópico, interferencia de ondas, osciloscopio 3D, osciloscopio XY de fósforo. El 4K acepta shaders del usuario, NDI, DMX, OSC.
- **Structure / Structure HD** (Erogenous Tones; $899): motor GLSL por nodos en Eurorack, objetos 3D, shaders propios.
- **recurBOY** (underscores): Pi Zero, hardware abierto, sampler + shaders.
- **HDK-01** (BPMC; $679, agotado): corrompe las líneas de datos HDMI por canal de color.
- **Syntonie** (Stable, Isohélie, CBV001...): proc amp con auto-feedback y estabilizador de sincronía; posterizador de 3 bits por canal.
- **Tachyons+** (Psychenizer, Vortex Decoder...): equipo de los 80 modificado.
- **TELEVOYANCE** (underscores): sistema Eurorack de compuesto, lo-fi a propósito. El hilo más activo del año en Scanlines.
- **Rorschach** (DecadeBridge, 2026; 184 €): dron + video monocromo; el video también se oye.
- **open_spectre**: reconstrucción en FPGA del EMS Spectre (contadores H/V, comparadores y lógica como bits de color).
- **3TrinsRGB+1c** (Gieskes; $619) · **Ming Mecca** (sprites y tiles; disponibilidad sin confirmar).
- Software: Lumen (Mac, $129) · Vsynth (Max) · Chromatose (iOS) · PVS (Python).

## Qué mueve a la comunidad (Scanlines / foro LZX)

- SD y lo-fi como elección; mezcladores viejos (Edirol V-4, Videonics MX-1) como base del "dirty mixer".
- Rescaneo de CRT y muros de CRT.
- Hardware con shaders (Recursion Studio 4K, Structure HD) y la librería del Videomancer creciendo rápido.
- [INF] Técnicas en alza: degradación de sincronía y V-hold, daño VHS, lógica de bits, slit-scan, autómatas alimentados por video, grabado y halftone, corrupción HDMI, fósforo simulado.

## Top 10 para reconstruir (distinto de lo que ya hay)

1. **SLITSCAN por bandas** (procesador): historial de cuadros; cada banda con su retardo. Bandas · Movimiento · Lapso · fader Offset · eje / patrón.
2. **SHEARLINE / AFTERGLOW** (procesador): cada línea arrastra la de arriba corrida. Abanico · Estela · Jitter · fader Ángulo.
3. **V-HOLD** (procesador): barra rodante, filas comprimidas con "haz", vaivén, croma retrasado. Roll · Colapso · Jello · fader Pérdida.
4. **SPECTRE lógico** (generador): contadores binarios H/V + osciladores + AND/OR/XOR como índice a la paleta. Bits H · Bits V · Frecuencia · fader Deriva.
5. **SMOOTHLIFE con video** (las dos): autómata continuo sembrado por la cámara. Nacimiento · Supervivencia · Radio · fader Inyección.
6. **PARALLAX 2.5D** (procesador): la luz como profundidad. Profundidad · Foco · Vaivén · fader Cámara.
7. **INTERFERENCIA de ondas** (generador): suma de emisores con umbral o fósforo; variante caleidoscópica. Emisores · Longitud · Separación · fader Fase.
8. **GRABADO** (procesador): trama, greca o crosshatch que sigue la luz. Paso · Tinta · Relieve · fader de foto a trama.
9. **TILES Y SPRITES** (generador): tipo Ming Mecca, con ciclo de paleta.
10. **DECAY DIGITAL** (procesador): máscaras de bits por canal y pérdidas que congelan o saturan (HDK-01 + bit logic).

Reservas baratas: PIPEDREAM · ORBIFOLD · TELETEXT · TRIANGULATOR · WARPFIELD · **STIPPLE** (oficial de LZX, nos falta).

Varios de la lista (V-HOLD, DECAY DIGITAL, GRABADO, PARALLAX, STIPPLE) caben como **programas nuevos del VIDEOMANCER** (mismo formato de 6 perillas + 5 switches). SLITSCAN, SHEARLINE y SMOOTHLIFE necesitan memoria de cuadros: instrumento aparte.
