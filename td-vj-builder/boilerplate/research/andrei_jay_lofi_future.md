# Andrei Jay y LoFi Future: qué más hay para reconstruir (2026-12-10)

Investigación en web (sitios, manuales y repos de cada uno). **[DOC]** = dicho en fuente primaria · **[INF]** = inferencia.
Ya reconstruido aquí: VIDEO_WAAAVES / WAAAVE_POOL (`modulos/lzx_waaaves`).

No se pudo leer: manuales en imagen de lofifuture.com, el PDF de Gravity Waaaves (Drive), los posts de Scanlines, Patreon.

## Andrei Jay (GitHub `ex-zee-ex`, Video Synthesis Ecosphere)

**Licencia** [DOC]: ningún repo revisado declara licencia; su sitio dice "libre por defecto" sin nombrar una. Las versiones de venta de Gravity Waaaves DSK son de código cerrado. → Reimplementar el algoritmo desde los manuales, no copiar shaders.

**Lo que a nuestro WAAAVES quizá le falta** [DOC, manual de Waaave Pool]:
- Feedforward: el delay se alimenta de la entrada, no de la salida.
- Motion recording: bucle de 8 s que graba todos los controles continuos.
- Modo video-reactivo: las perillas fijan cuánto modula el brillo de la entrada a cada parámetro.
- "Chaotic hue" (mod, LFO, offset), sharpen, universo toroidal (wrap), rotación en rangos (base ±π/10, simetría de orden 5).

| Instrumento | Qué es | Lo distinto (no es feedback plano) | Clase |
|---|---|---|---|
| **Temporal Vortex** | Slit-scan temporal | Anillo de 480 cuadros; 2 osciladores de video (lineal o radial; triángulo, sierra, cuadrada, Perlin) arman un mapa que dice cuántos cuadros atrás lee cada píxel; offsets distintos para R, G, B; modos clamp / wrap / fold / ringmod / shaper / cross-mod | procesador |
| **Artificial Life** | 2 osciladores de video acoplados | La luma del cuadro anterior de un oscilador entra en la fase, amplitud y ancho de pulso del otro (PM, RM, PWM); cada uno con modulador propio; wrap / fold; colorizador de 3 bandas | generador |
| **Phosphorm** | Vectorial X-Y de audio y video | 4 osciladores, cada uno con su AM y su PM; cuantización de amplitud; clamp / wrap / fold; curva sobre buffer con persistencia de fósforo | generador |
| **Spectral Mesh** | Scan processor tipo Rutt/Etra | Malla desplazada en X/Y por la luma + 3 LFO espaciales (Z radial con centro móvil, X, Y) en cascada: X modula a Y, Y a Z (ring o phase mod) | procesador |
| **Gravity Waaaves** | Mezclador de 2 canales con 2 delays | 3 bloques; hue shaper `fract(abs(h + s*sin(h*0.318)))`; EQ de color de 5 bandas; mezclador matricial RGB 3x3; filtros temporales con resonancia; caleidoscopio | procesador |
| **Chromatic Aberration** | Colorizador de 8 bandas | Saturación y tono por banda; 8 LFO sobre tono o brillo | procesador |
| **Convolutional Chaos** | Feedback por kernel | 8 taps, cada uno con peso bipolar y distancia [INF: cerca de reacción-difusión] | procesador |
| **Waaave Pool DSK Pro** (2026) | Semi-modular de escritorio | Wipes por patrón, superfórmula, Lissajous, kernels configurables, desplazamiento por oscilador | las dos |

Novedades [DOC]: Gravity Waaaves DSK (Windows / OSX, sep-2025) · Waaave Pool DSK Pro (jun-2026) · osciladores wavetable con anti-aliasing · VSERPI 2.0 planeado para invierno 2026 (Patreon).

## LoFi Future (lofifuture.com, "Circuit Bent By Design")

Una sola persona, Reino Unido. Casi todo es **hardware analógico o circuit-bent**, sin código publicado.

- **ScopeViz** (2026, Raspberry Pi, 500-650 GBP) [DOC]: audio-reactivo. Modo SCOPE (traza clásica, circular, XY) y modo LISSAJOUS (2 osciladores con 4 formas, el audio los modula). Entrada: gain, filtro que pasa de pasabajos a pasabanda, hold de pico. Traza: color, ancho, glow. Feedback: FDBK, enhance, HUE, ZOOM, ROT, **PHOS** (fósforo), **NOIS** (intercambia líneas de datos de color), **MELT** (deforma las estelas al decaer), MIRROR de 4 vías.
- **VSP** (app para Sony PSP con MIDI): formas 3D, feedback, espejos y "circuit bending" por software.
- **T-420** (y variantes; UHG en Eurorack): glitch analógico: frame tearing, colorize arcoíris, negativo; Chroma Bloom, Horizontal Displace, Edge Trace.
- **AudioViz / AudioViz HD**: glitch audio-reactivo; **Odd/Even Freeze** (congela líneas alternas, el video vivo pasa por debajo y lo congelado se degrada).
- **Fragmenter** (scalers HDMI doblados): 32-40 bends; el Mini rebana la imagen a 45°; el HD+ tiene crossover de 4 bandas con seguidor de envolvente por banda.
- **FB-200 / FB-1000**: feedback VGA con LFO por canal RGB a frecuencia de video; los picos de audio mandan un canal a tierra.
- **//SimpleViz**: visualizador de 8 bits en blanco y negro, estilo Pong y wipes.
- Mezcladores doblados (Edirol V4, Roland V-1HD, Panasonic MX12...).

[INF] "Doblar líneas de datos" = cortar, puentear o intercambiar bits del bus de color digital.

## Las 5 ideas que más vale reconstruir (lejos del feedback plano)

1. **Temporal Vortex**: slit-scan con mapa de tiempo hecho con osciladores. En GPU sale mejor que el original (que lo hace en CPU a 320x240). Procesador.
2. **Artificial Life**: dos osciladores de video que se modulan por el cuadro anterior del otro. Generador.
3. **Phosphorm + ScopeViz**: vectorial X-Y con AM/PM, cuantización y fósforo; MELT sobre las estelas. Se distingue del EYESY por la estructura FM/AM. Generador.
4. **Circuit bending de bus digital** (Fragmenter / NOIS / AudioViz HD): cortar, puentear o cambiar bits entre R, G, B con envolventes de 4 bandas; odd/even freeze; rebanado a 45°. Procesador, look digital roto. Encaja como programa nuevo del VIDEOMANCER o instrumento propio.
5. **Spectral Mesh**: lo nuevo frente a nuestro Rutt/Etra es la cascada de LFO y el LFO radial. Procesador.

Reservas: Convolutional Chaos · Chromatic Aberration (8 bandas con LFO) · corte de canal del FB-200 · mezclador matricial RGB 3x3.

Fuentes principales: andreijaycreativecoding.com (manuales de cada instrumento) · videosynthesisecosphere.com · github.com/ex-zee-ex · lofifuture.com · lofifuture.shop · matrixsynth.com (etiqueta LoFi Future).
