# Catalogo tecnico de sintetizadores de video

Catalogo de referencia para recrear sintes de video en TouchDesigner como patches GLSL. Solo hardware (standalone, Eurorack, kits DIY, instrumentos Pi/estilo RPi) e historicos relevantes. Se excluye software puro tipo Resolume. Firmado por fuente; marcado [VERIFICADO] cuando la info viene de pagina del fabricante / repo oficial / manual; [NO VERIFICADO] cuando es foro, tienda terciaria o mencion cruzada.

Recetario de tecnicas del usuario (research/recetario_tecnicas.md): 35 modulos LZX · 36 rampas/osc · 37 waveshapers · 38 keyers/colorizers · 39 Rutt/Etra scan · 40 feedback/framebuffer · 41 multiplicadores/logica · 42 formas desde rampas · 43 CRT/scanlines · 44 reaction-diffusion scanline.

---

## Tabla resumen

| # | Nombre | Marca / disenador | Tipo | Precio USD | Estado | URL |
|---|---|---|---|---|---|---|
| 1 | Videomancer | LZX Industries | Standalone | ~2500 | En produccion | https://lzxindustries.net |
| 2 | Vidiot | LZX Industries | Standalone | 1495 | Descontinuado | https://lzxindustries.net |
| 3 | Visual Cortex | LZX Industries | Modulo Eurorack | ~1200 (usado) | Descontinuado | https://lzxindustries.net |
| 4 | Chromagnon | LZX Industries | Standalone / Eurorack | 1199-1599 | Edicion limitada | https://lzxindustries.net |
| 5 | Memory Palace | LZX Industries | Modulo Eurorack | ~999 | En produccion | https://lzxindustries.net |
| 6 | Castle (serie) | LZX Industries | Modulos Eurorack | 149-249 c/u | En produccion | https://lzxindustries.net |
| 7 | Prismatic Ray | LZX Industries | Modulo Eurorack | 499 | En produccion | https://lzxindustries.net |
| 8 | DWO3 | LZX Industries | Modulo Eurorack | ~499 | En produccion | https://lzxindustries.net |
| 9 | FKG3 | LZX Industries | Modulo Eurorack | ~349 | En produccion | https://lzxindustries.net |
| 10 | Topogram | LZX Industries | Modulo Eurorack | ~449 | En produccion | https://lzxindustries.net |
| 11 | Doorway | LZX Industries | Modulo Eurorack | 299 | Descontinuado | https://lzxindustries.net |
| 12 | Cadet (serie I-XI) | LZX Industries | Kit DIY Eurorack | 49-149 c/u | DIY-only | https://lzxindustries.net |
| 13 | Color Chords | LZX Industries | Modulo Eurorack | ~399 | Descontinuado | https://lzxindustries.net |
| 14 | Swatch | LZX Industries | Modulo Eurorack | ~249 | Descontinuado | https://lzxindustries.net |
| 15 | Liquid TV | LZX Industries | Modulo Eurorack | ~399 | Descontinuado | https://lzxindustries.net |
| 16 | VU001 (Distro Amp) | Syntonie | Modulo Eurorack / DIY | ~90 kit | DIY | https://syntonie.fr |
| 17 | VU003 / VU003B | Syntonie | Modulo Eurorack / DIY | ~120 kit | DIY | https://syntonie.fr |
| 18 | Entree | Syntonie | Modulo Eurorack | ~200 | En produccion | https://syntonie.fr |
| 19 | CBV001 | Syntonie | Modulo Eurorack | ~250 | En produccion | https://syntonie.fr |
| 20 | Detail | Syntonie | Modulo Eurorack | ~250 | En produccion | https://syntonie.fr |
| 21 | Mainbow v1 | Chroma Cauldron (R. Kramer) | Modulo Eurorack DIY | ~600 kit | DIY / descontinuado | https://github.com/RussellKramer/Mainbow |
| 22 | Mainbow v2 | Chroma Cauldron | Modulo Eurorack | ~900 | En produccion | https://github.com/RussellKramer |
| 23 | Wave Comber v2 | Chroma Cauldron | Modulo Eurorack | ~450 | En produccion | https://modulargrid.net |
| 24 | Hypno (orig.) | Sleepy Circuits | Modulo Eurorack | 600 | Descontinuado Eurorack | https://sleepycircuits.com |
| 25 | Hypno 2 | Sleepy Circuits | Standalone | 749 | En produccion | https://sleepycircuits.com |
| 26 | ETC | Critter & Guitari | Instrumento Pi | 399 (usado) | Descontinuado | https://critterandguitari.com/etc |
| 27 | EYESY | Critter & Guitari | Instrumento Pi | 595 | En produccion | https://critterandguitari.com/eyesy |
| 28 | VIDEO_WAAAVES suite | Andrei Jay (ex-zee-ex) | Software / Pi | gratis | DIY-only | https://github.com/ex-zee-ex |
| 29 | WAAAVE_POOL | Andrei Jay | Software / Pi | gratis | DIY-only | https://github.com/ex-zee-ex |
| 30 | Gravity Waaaves DSK | Andrei Jay | Standalone DIY | varia | DIY | https://github.com/ex-zee-ex |
| 31 | 3TrinsRGB+1c | Gieskes / Bleep Labs | Kit DIY | ~150 kit | DIY / limited | https://gieskes.nl |
| 32 | Videoscope | Gieskes | DIY | varia | DIY | https://gieskes.nl |
| 33 | Structure (SD / HD) | Erogenous Tones | Modulo Eurorack | 979-1398 | En produccion | https://erogenous-tones.com |
| 34 | BLUR | Reverse Landfill | Modulo Eurorack | 129 | En produccion | https://reverselandfill.org |
| 35 | TFG | Reverse Landfill | Modulo Eurorack | 180 | En produccion | https://reverselandfill.org |
| 36 | CMIX / Matrix Mixer | Reverse Landfill | Modulo Eurorack | 180-260 | En produccion | https://reverselandfill.org |
| 37 | SNOW / JOG / XFADE | Reverse Landfill | Modulos Eurorack | 130-180 | En produccion | https://reverselandfill.org |
| 38 | Scaler | Reverse Landfill | Kit DIY Eurorack | 50 | En produccion (DIY) | https://thonk.co.uk |
| 39 | CHA/V | Jonas Bers | DIY (VGA) | 10-15 | DIY / open | https://jonasbers.com/chav |
| 40 | RGBNDR | Olli Hiltunen (circuit bent) | DIY | varia | DIY / open | https://github.com/ohss/RGBNDR |
| 41 | _rupture_ | cyberboy666 (T. Caldwell) | DIY / Eurorack | ~40 PCB | DIY / open | https://github.com/cyberboy666/_rupture_ |
| 42 | r_e_c_u_r | cyberboy666 | Instrumento Pi (sampler) | 300 DIY | DIY / open | https://github.com/langolierz/r_e_c_u_r |
| 43 | recurBOY | cyberboy666 | Instrumento Pi Zero | ~60 DIY | DIY / open | https://github.com/cyberboy666/recurBOY |
| 44 | Slimshader | Octovolt | Modulo Eurorack Pi | varia | DIY / open | https://github.com/octovolt |
| 45 | GlitchCRT | Tymkrs | Modulo Eurorack | ~250 | En produccion | https://tindie.com/tymkrs |
| 46 | T-420 UHG | LoFi Future | Standalone / Eurorack | ~400 | En produccion | https://lofi-future.com |
| 47 | Jones Colorizer | Dave Jones / ETC | Vintage / replica DIY | varia | Historico | https://videohistoryproject.org |
| 48 | Rutt/Etra | Rutt & Etra | Vintage | pieza museo | Historico | https://en.wikipedia.org/wiki/Rutt/Etra_Video_Synthesizer |
| 49 | Sandin Image Processor | Dan Sandin | Vintage / plans libres | DIY historico | Historico / replicable | https://evl.uic.edu/research/1934 |
| 50 | Fairlight CVI | Fairlight | Vintage standalone | mercado usado | Historico | https://en.wikipedia.org/wiki/Fairlight_(company) |
| 51 | EMS Spectron | EMS | Vintage | pieza museo | Historico | https://en.wikipedia.org/wiki/EMS_Spectron |
| 52 | Panasonic WJ-MX50 | Panasonic | Vintage mixer AV | 100-300 usado | Descontinuado | https://panasonic.com |
| 53 | Roland DVE (V-4 / V-8) | Roland | Vintage mixer digital | 200-800 usado | Descontinuado | https://roland.com |

---

## Entradas detalladas

### 1. Videomancer
1. Nombre: Videomancer
2. Marca: LZX Industries (Lars Larsen)
3. Tipo: standalone desktop (procesador de video analogico)
4. Formato: ~55 x 23 cm, caja de sobremesa con panel inclinado
5. Estado: En produccion. ~2500 USD
6. Hace: procesador modular analogico tipo "Vidiot grande", con osciladores cuadrada/triangular, keyers, colorizador RGB, patch bay interno para ruteo libre
7. Senal: 0-1V LZX RGB internamente, compuesto NTSC/PAL en I/O
8. I/O: entrada compuesta, salida compuesta, HDMI (via encoder digital), jacks CV 1/8"
9. Codigo abierto: No. Hardware propietario de LZX.
10. Receta TD: cadena de 4 rampas (hor/vert/diag) -> waveshaper triangular -> keyer con threshold -> colorizer HSV con paleta
11. Recetario: 35 (modulos LZX) + 36 (rampas) + 37 (waveshapers) + 38 (keyers/colorizers)
12. URL: https://lzxindustries.net - Reverb https://reverb.com/item/99308383-lzx-industries-videomancer-desktop-video-processor
13. [NO VERIFICADO] en la pagina oficial; mencionado en Reverb y Synthtopia

### 2. Vidiot
1. Nombre: Vidiot
2. Marca: LZX Industries
3. Tipo: standalone desktop
4. Formato: ~32 x 18 cm sobremesa
5. Estado: Descontinuado. ~1495 USD de lista
6. Hace: sinte de video compacto todo-en-uno, dos osciladores, triple VCA, keyer, modulador RGB; antecesor del Videomancer
7. Senal: 0-1V LZX RGB; compuesto NTSC en salida
8. I/O: entrada compuesta, salida compuesta, jacks CV 1/8", clock
9. Codigo abierto: No
10. Receta TD: dos osciladores (seno/tri) -> mezcla por canales RGB -> compositor con video externo via keyer
11. Recetario: 35 + 36 + 38
12. URL: https://lzxindustries.net - archivo en mixdownmag.com.au
13. [NO VERIFICADO]

### 3. Visual Cortex
1. Nombre: Visual Cortex
2. Marca: LZX Industries
3. Tipo: modulo Eurorack (nucleo de sistema)
4. Formato: 40 HP
5. Estado: Descontinuado. Usado ~1200 USD
6. Hace: nucleo de un sistema LZX: sync, salida compuesta, mixer RGB final, dos colorizers, ramp out. Es el "mothership" del rig analogico
7. Senal: 0-1V LZX RGB
8. I/O: salida compuesta, RGB CV, sync out, inputs externos para compositing
9. Codigo abierto: No
10. Receta TD: etapa final de salida (project1): toma 3 canales de rampa/osc + encoder a compuesto virtual (scanlines + bleed)
11. Recetario: 35 + 43 (CRT/scanlines)
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 4. Chromagnon
1. Nombre: Chromagnon
2. Marca: LZX Industries
3. Tipo: standalone / Eurorack (52 HP, 42 mm profundo)
4. Formato: 52 HP
5. Estado: Edicion limitada / casi prototipo. 1199-1599 USD
6. Hace: instrumento buque insignia: 4 osciladores complejos, procesador cartesiano, generador y entrada de sync 1080i60, patch bay denso
7. Senal: 0-1V LZX internamente; compuesto + HD por digital encoder
8. I/O: HD-SDI opcional, compuesto, CV
9. Codigo abierto: No. LZX propietario.
10. Receta TD: 4 osciladores senoidales con FM cruzada -> matrix mixer RGB -> compositor con shape 2D cartesiana
11. Recetario: 35 + 36 + 42
12. URL: https://schneidersladen.de/en/lzx-chromagnon
13. [VERIFICADO] via Schneiders Laden / Modulargrid

### 5. Memory Palace
1. Nombre: Memory Palace
2. Marca: LZX Industries
3. Tipo: modulo Eurorack digital
4. Formato: 28 HP
5. Estado: En produccion. ~999 USD
6. Hace: framebuffer digital con feedback, delays, patrones geometricos; procesa video en RAM con CV. Es el modulo "feedback de verdad" del ecosistema LZX
7. Senal: 0-1V LZX RGB en I/O (dominio analogico); interno digital
8. I/O: 3 x in LZX RGB, 3 x out LZX RGB, CV 1/8", HDMI thru en algunos builds
9. Codigo abierto: No. Firmware propietario.
10. Receta TD: feedback loop con TOP feedback -> transform (rot/zoom/offset) via CV -> remix por canales RGB -> acumulador
11. Recetario: 40 (feedback/framebuffer) + 44 (reaction-diffusion scanline)
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 6. Castle (serie)
1. Nombre: Castle - serie de modulos logicos/utilidad
2. Marca: LZX Industries
3. Tipo: modulos Eurorack
4. Formato: 4-8 HP por modulo (Castle 000 Counter, 001 Flip-Flop, 002 Gate, 003 Clock Divider, 004 VCO Shift Register, 005 Multiplier, 006 Dual VCO, etc.)
5. Estado: En produccion. 149-249 USD cada uno
6. Hace: suite de logica digital a "video rate" (MHz): flip-flops, dividers, counters, shift registers, VCOs digitales. Base para sintesis de video digital lo-fi
7. Senal: digital 0/5V + 0-1V LZX
8. I/O: jacks 1/8" video rate
9. Codigo abierto: schematics historicos publicados (muchos basados en Cadet)
10. Receta TD: GLSL con contadores de bits sobre uv*N; XOR entre canales para patrones; shift registers como feedback de patron
11. Recetario: 41 (multiplicadores/logica) + 44
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 7. Prismatic Ray
1. Nombre: Prismatic Ray
2. Marca: LZX Industries
3. Tipo: modulo Eurorack
4. Formato: 16 HP
5. Estado: En produccion. ~499 USD
6. Hace: VCO triple con waveshaping y mezcla RGB interna; genera figuras tipo osciloscopio XY en color
7. Senal: 0-1V LZX RGB
8. I/O: 3 x out RGB, CV pitch, CV shape, 3 x CV modulacion
9. Codigo abierto: No
10. Receta TD: tres osciladores (seno/tri/pulso) con FM cruzada -> salida RGB; para look oscilo, trazar linea de Lissajous XY sobre canvas
11. Recetario: 36 + 37 + 42
12. URL: https://equipboard.com/items/lzx-industries-prismatic-ray-eurorack-synthesizer-module
13. [NO VERIFICADO]

### 8. DWO3 (Dual Waveform Oscillator 3)
1. Nombre: DWO3
2. Marca: LZX Industries
3. Tipo: modulo Eurorack
4. Formato: 10 HP
5. Estado: En produccion. ~499 USD
6. Hace: dos osciladores de video con wavshaping, outputs para seno/tri/cuadrada, cross-mod
7. Senal: 0-1V LZX
8. I/O: 2 x osc + sync in, CV freq, CV shape
9. Codigo abierto: No
10. Receta TD: dos funciones f(uv*freq) con seno/tri/pulso seleccionable, FM cruzada
11. Recetario: 36 + 37
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 9. FKG3 (Fader/Keyer/Generator 3)
1. Nombre: FKG3
2. Marca: LZX Industries
3. Tipo: modulo Eurorack
4. Formato: 10 HP
5. Estado: En produccion. ~349 USD
6. Hace: fader/mixer de dos fuentes + keyer con threshold suave y soft/hard key; version actual del clasico Triple Video Fader
7. Senal: 0-1V LZX RGB
8. I/O: A in, B in, key in, key out, mix out
9. Codigo abierto: No
10. Receta TD: mix(a,b,smoothstep(k0,k1,key))
11. Recetario: 38 (keyers)
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 10. Topogram
1. Nombre: Topogram
2. Marca: LZX Industries
3. Tipo: modulo Eurorack
4. Formato: 14 HP
5. Estado: En produccion. ~449 USD
6. Hace: procesador de imagen externa: separa brillo en capas (topograma), permite colorizarlas por rango de luminancia
7. Senal: 0-1V LZX
8. I/O: video in, 3-4 out capas, CV threshold
9. Codigo abierto: No
10. Receta TD: para cada rango de luma [t0,t1], genera mascara smoothstep y la colorea; suma todas las capas (clasico "posterize + color map")
11. Recetario: 38 (keyers/colorizers)
12. URL: https://lzxindustries.net
13. [NO VERIFICADO]

### 11. Doorway
1. Nombre: Doorway
2. Marca: LZX Industries
3. Tipo: modulo Eurorack
4. Formato: 10 HP
5. Estado: Descontinuado (2016). ~299 USD usado
6. Hace: soft keyer / generador lineal de llave: threshold variable, pendiente suave, modulacion a video rate
7. Senal: 0-1V LZX
8. I/O: video in, key out, CV threshold, CV slope
9. Codigo abierto: No. Manual publico en analoguehaven.com
10. Receta TD: smoothstep(t-w, t+w, input) con t y w modulados
11. Recetario: 38
12. URL: https://www.analoguehaven.com/lzx-industries/doorway/manual.pdf
13. [VERIFICADO] manual publico

### 12. Cadet (serie I-XI)
1. Nombre: Cadet I a Cadet XI
2. Marca: LZX Industries
3. Tipo: kits DIY Eurorack
4. Formato: 4-8 HP por modulo
5. Estado: DIY-only (kits ya no se venden nuevos; PCBs circulan). 49-149 USD historico
6. Hace: serie educativa open-hardware que replica funciones del Visionary: Sync Generator (I), VCO (II), Ramp Generator (III), Processor (IV), Multiplier (V), Fader (VI), Hard Keyer (VII), RGB Encoder (VIII), Decoder (IX), etc.
7. Senal: 0-1V LZX RGB
8. I/O: jacks 1/8", NTSC/PAL
9. Codigo abierto: SI - schematics publicos, considerada la base "libre" de LZX. Replicados por comunidad en Scanlines y Modulargrid
10. Receta TD: cada Cadet corresponde a un bloque GLSL minimo del recetario (sync=uv, VCO=sin(uv*f), ramp=uv.x, processor=atten+offset, multiplier=a*b, keyer=step)
11. Recetario: cubre casi todo el 35-42 como base
12. URL: https://equipboard.com/items/lzx-industries-cadet-vii-processor-eurorack-synthesizer-module
13. [NO VERIFICADO] como set completo; mencionados individualmente

### 13-15. Color Chords / Swatch / Liquid TV
Modulos LZX descontinuados de rol especifico (acordes cromaticos HSV CV-controlados, switcher de 4 canales, procesador tipo "liquid light"). Todos cerrados, mencionados en listings de Equipboard. [NO VERIFICADO] como productos activos. Recetas TD: HSV wheel sampler (Color Chords), switch2 con trigger (Swatch), feedback con warp sinusoidal + colorizer (Liquid TV). Recetario: 38, 40.

### 16. Syntonie VU001 (Distribution Amp)
1. Nombre: VU001 / VU001B / VU001C
2. Marca: Syntonie (Pierre Gaudin, Francia)
3. Tipo: modulo Eurorack DIY
4. Formato: 4 HP, 4 salidas
5. Estado: DIY (Thonk vende kit). ~90 USD
6. Hace: amplificador de distribucion de video compuesto 1 in -> 3/4 out
7. Senal: 1 Vpp compuesto 75 ohm
8. I/O: BNC o RCA
9. Codigo abierto: SI, open-source; schematics en syntonie.fr
10. Receta TD: no aplica directo (utilidad); en TD = split TOP a varios ramales con level matching
11. Recetario: utilidad
12. URL: https://syntonie.fr - https://www.signalsounds.com/syntonie-vu001b-video-distribution-amplifier-eurorack-video-module/
13. [VERIFICADO] via Signal Sounds + Modulargrid

### 17. Syntonie VU003 / VU003B
1. Nombre: VU003 / VU003B (Component RGB Decoder)
2. Marca: Syntonie
3. Tipo: modulo Eurorack DIY
4. Formato: 4 HP (VU003) / 8 HP (VU003B)
5. Estado: DIY. ~120 USD kit
6. Hace: convierte 0-700mV YPbPr a 0-1V LZX RGB; VU003B anade salida de luma, attenuverter de contraste y offset de brillo
7. Senal: entrada YPbPr componente, salida 0-1V LZX
8. I/O: RCA in componente, jacks 1/8" out RGB + Y
9. Codigo abierto: SI (Syntonie publica schematics)
10. Receta TD: conversion de espacio de color YUV<->RGB con matriz BT.601
11. Recetario: 38 (colorizers)
12. URL: https://www.perfectcircuit.com/syntonie-vu003b.html - https://thonk.co.uk/shop/syntonie-vu003b-kit
13. [VERIFICADO] Perfect Circuit + Thonk

### 18. Syntonie Entree
1. Nombre: Entree
2. Marca: Syntonie
3. Tipo: modulo Eurorack
4. Formato: compacto
5. Estado: En produccion. ~200 USD
6. Hace: update del VU003B: Component/YPbPr a 1V RGB + luma processor, con fuente switching de bajo ruido
7. Senal: YPbPr in, 0-1V LZX RGB out
8. I/O: RCA, jacks 1/8"
9. Codigo abierto: probable (Syntonie). [NO VERIFICADO] en el repo
10. Receta TD: ver #17 + atten/offset por canal
11. Recetario: 38
12. URL: https://schneidersladen.de/en/syntonie-entree
13. [VERIFICADO] tienda oficial

### 19. Syntonie CBV001
1. Nombre: CBV001
2. Marca: Syntonie
3. Tipo: modulo Eurorack
4. Formato: mediano
5. Estado: En produccion. ~250 USD
6. Hace: adaptacion Eurorack de un video enhancer "circuit-bent", reemplaza el audio-reactivo por CV DC-a-video-rate. Glitch estable
7. Senal: compuesto in/out, CV in
8. I/O: BNC/RCA, jacks CV
9. Codigo abierto: probable. [NO VERIFICADO]
10. Receta TD: modulacion de luma/croma con wave fold + sync displacement controlada por CV
11. Recetario: 37 + 43
12. URL: https://perfectcircuit.com/signal/syntonie-cbv001-workflows
13. [VERIFICADO] Perfect Circuit tutorial

### 20. Syntonie Detail
1. Nombre: Detail
2. Marca: Syntonie
3. Tipo: modulo Eurorack
4. Formato: mediano
5. Estado: En produccion
6. Hace: enhancer de detalle (sharpen) y aperture correction para video compuesto
7. Senal: compuesto
8. I/O: BNC/RCA
9. Codigo abierto: probable. [NO VERIFICADO]
10. Receta TD: high-pass por diferencia (img - blur) con gain controlable
11. Recetario: 43 + utilidad CRT
12. URL: https://www.signalsounds.com/syntonie-detail-eurorack-video-module/
13. [VERIFICADO]

### 21. Chroma Cauldron Mainbow v1
1. Nombre: Mainbow v1
2. Marca: Chroma Cauldron / Russell Kramer
3. Tipo: modulo Eurorack DIY
4. Formato: ~52 HP
5. Estado: Descontinuado. DIY kit ~600 USD
6. Hace: 4 generadores de funcion + encoder NTSC/PAL con wavefolder; espacio HSLA (alpha = transparencia sobre video externo)
7. Senal: compuesto NTSC/PAL
8. I/O: video in (keying), compuesto out, CV
9. Codigo abierto: SI - manual y recursos en github.com/RussellKramer/Mainbow
10. Receta TD: 4 rampas (triangular, sierra) -> wavefold -> mapear a HSL -> alpha compositing sobre video externo
11. Recetario: 36 + 37 + 38 + 42
12. URL: https://github.com/RussellKramer/Mainbow
13. [VERIFICADO] repo publico

### 22. Chroma Cauldron Mainbow v2
1. Nombre: Mainbow 2
2. Marca: Chroma Cauldron
3. Tipo: modulo Eurorack
4. Formato: 52 HP, 200 mA
5. Estado: En produccion assembled + DIY. ~900 USD
6. Hace: version refinada del v1 con 3 efectos nuevos (demo con LoFi Future T-420)
7. Senal: compuesto
8. I/O: igual v1 + nuevos CV
9. Codigo abierto: SI en el mismo repo
10. Receta TD: ver #21 + agregar FX (mosaic, feedback, slice)
11. Recetario: 36-38-42 + 40
12. URL: https://www.modulargrid.net/e/other-unknown-chroma-cauldron-mainbow2
13. [VERIFICADO]

### 23. Chroma Cauldron Wave Comber v2
1. Nombre: Wave Comber v2
2. Marca: Chroma Cauldron
3. Tipo: modulo Eurorack
4. Formato: mediano
5. Estado: En produccion. ~450 USD
6. Hace: filtra audio y lo convierte en formas de video estables, audio-reactivo "serio" (no glitch)
7. Senal: audio in, compuesto out
8. I/O: audio jack, RCA out, CV
9. Codigo abierto: probable (mismo autor). [NO VERIFICADO]
10. Receta TD: FFT bandas -> amplitud a parametros de rampa + colorizer HSV
11. Recetario: audio-reactividad + 36 + 38
12. URL: https://modulargrid.com/e/modules/view/37795
13. [VERIFICADO]

### 24. Sleepy Circuits Hypno (Eurorack)
1. Nombre: Hypno (version Eurorack original)
2. Marca: Sleepy Circuits (Griffin Jaeger)
3. Tipo: modulo Eurorack digital / standalone
4. Formato: compacto
5. Estado: Descontinuado soporte Eurorack (reportado mayo 2024). 600 USD historico
6. Hace: sinte digital de video CV-controlable: 2 osciladores con shape/freq/rot/polarization, feedback y color map psicodelico
7. Senal: compuesto NTSC, CV 0-5V
8. I/O: salida compuesta, HDMI, CV in
9. Codigo abierto: Parcial - firmware cerrado, API MIDI/CV publica
10. Receta TD: dos osciladores polares (r,theta) con warping cruzado + feedback buffer con rotation; color map por luma -> HSV
11. Recetario: 36 + 40 + 42
12. URL: https://modulargrid.net/e/sleepy-circuits-hypno
13. [VERIFICADO]

### 25. Sleepy Circuits Hypno 2
1. Nombre: Hypno 2
2. Marca: Sleepy Circuits
3. Tipo: standalone portable
4. Formato: caja pequena, 3 knobs + 3 botones
5. Estado: En produccion. 749 USD
6. Hace: video synth + sampler all-in-one, 2 canales de video, captura via capture card externa
7. Senal: compuesto, HDMI
8. I/O: HDMI out, compuesto, audio in, capture card compatible
9. Codigo abierto: No, pero manual publico en gitbook
10. Receta TD: 2 canales con oscilador + feedback + resampler (camara/texturas) + cross blend
11. Recetario: 36 + 40
12. URL: https://sleepycircuits.gitbook.io/sleepy-circuits/hypno2/hypno-2-manual
13. [VERIFICADO] manual oficial

### 26. Critter & Guitari ETC
1. Nombre: ETC
2. Marca: Critter & Guitari
3. Tipo: instrumento Raspberry Pi
4. Formato: box compacto con 10 knobs
5. Estado: Descontinuado (reemplazado por EYESY). ~399 USD usado
6. Hace: audio-reactive visualizer; corre modos escritos en Python; HDMI 720p60
7. Senal: digital HDMI, audio analogico mono in
8. I/O: HDMI out, audio in, MIDI
9. Codigo abierto: SI parcial - modos y buena parte del sistema en github.com/critterandguitari (prefijo ETC_)
10. Receta TD: canvas Python-like en GLSL con audio[0..n] como uniforms; patrones generativos simples
11. Recetario: audio-reactividad + 42
12. URL: https://www.critterandguitari.com/etc
13. [VERIFICADO]

### 27. Critter & Guitari EYESY
1. Nombre: EYESY
2. Marca: Critter & Guitari
3. Tipo: instrumento Raspberry Pi (sucesor del ETC)
4. Formato: box con 5 knobs + display
5. Estado: En produccion. 595 USD
6. Hace: audio-reactive visualizer con editor en browser (red local); modos en Python; incluye modos GLSL en builds recientes
7. Senal: HDMI 720p/1080p, audio in
8. I/O: HDMI, audio in stereo, MIDI, ethernet
9. Codigo abierto: SI - OS completo en github.com/critterandguitari/EYESY_OS; modos de usuario editables; port comunitario a PiSound (jqrsound)
10. Receta TD: cualquier shader GLSL con uniform audio[], knob[] y trigger; buffer de fondo con fade/feedback
11. Recetario: 42 + audio-reactividad + base de recetas 35-44
12. URL: https://www.critterandguitari.com/eyesy - https://github.com/critterandguitari/EYESY_OS
13. [VERIFICADO] repo oficial - **CRITICO PARA REIMPLEMENTAR**

### 28. VIDEO_WAAAVES 2.5 suite
1. Nombre: VIDEO_WAAAVES 2.5
2. Marca: Andrei Jay (ex-zee-ex)
3. Tipo: software playground de video feedback (corre en laptop o Pi)
4. Formato: software con hardware opcional
5. Estado: DIY-only, libre. Gratis
6. Hace: suite de feedback de video con multiples capas, warping, color remap y mezcla; punto de partida de todas las "waaaves"
7. Senal: HDMI/compuesto digital
8. I/O: HDMI, USB camera
9. Codigo abierto: SI - github.com/ex-zee-ex/VIDEO_WAAAVES_2.5_suite
10. Receta TD: TOP feedback con transform (rot/zoom/translate CV) + color remap LUT + mezcla de 2+ buffers
11. Recetario: 40 (feedback/framebuffer) **nucleo**
12. URL: https://github.com/ex-zee-ex/VIDEO_WAAAVES_2.5_suite
13. [VERIFICADO]

### 29. WAAAVE_POOL
1. Nombre: WAAAVE_POOL
2. Marca: Andrei Jay
3. Tipo: software / instrumento Pi (VSERPI)
4. Formato: build sobre Raspberry Pi (VSERPI) o laptop
5. Estado: DIY-only, libre
6. Hace: video feedback synth con 2+ canales, chromatic aberration, temporal vortex, auto_waave; usa OpenFrameworks
7. Senal: HDMI/compuesto
8. I/O: HDMI, USB cam, teclado
9. Codigo abierto: SI
10. Receta TD: feedback TOP + sampler con displacement por canal RGB + modos preset (chromatic_aberration = offset RGB; temporal_vortex = warp polar iterado)
11. Recetario: 40 + 38
12. URL: https://github.com/ex-zee-ex - WAAAVE_GUIDE
13. [VERIFICADO] guia publica

### 30. Gravity Waaaves DSK
1. Nombre: Gravity Waaaves DSK
2. Marca: Andrei Jay
3. Tipo: Standalone DIY (2-channel video mixer)
4. Formato: box portable
5. Estado: DIY
6. Hace: mezclador de dos canales de video con efectos de feedback y warping (hereda de WAAAVE_POOL)
7. Senal: compuesto/HDMI
8. I/O: 2 x video in, 1 x out
9. Codigo abierto: SI (en los repos de ex-zee-ex)
10. Receta TD: switch2 + blend con mascara animada + feedback global
11. Recetario: 40 + 38 + mezcla
12. URL: https://freight.cargo.site/m/O2457062289566322046337050610178/gravityWaaaves_DSK_Manual1_02.pdf
13. [VERIFICADO] manual publico

### 31. 3TrinsRGB+1c
1. Nombre: 3TrinsRGB+1c (3 Transistor RGB + 1 audio)
2. Marca: Gieskes (Gijs Gieskes) + Bleep Labs (John-Paul Walton)
3. Tipo: kit DIY standalone
4. Formato: desktop pequeno
5. Estado: DIY, kits escasos. ~150 USD historico
6. Hace: sinte RGB analogico lo-fi con HEF40106 como oscilador, 3 canales RGB + 1 audio; look muy "clasico de video synth DIY"
7. Senal: RGB analogico + audio
8. I/O: RCA, VGA
9. Codigo abierto: SI - schematic en manual, codigo (Arduino) publico en bleeplabs.com
10. Receta TD: 3 osciladores cuadrada (HEF40106-like) con frecuencias independientes por R, G, B; audio modulando una de ellas
11. Recetario: 35 + 36 + 37
12. URL: https://gieskes.nl/instruments/files/3TrinsRGB1/3TrinsRGB+1c/assembling-instructions - https://bleeplabs.com/wp/wp-content/uploads/2014/09/3TrinsRGB-manual-B01.pdf
13. [VERIFICADO] ambos sitios

### 32. Videoscope / otros Gieskes
1. Nombre: Videoscope y otros proyectos de Gijs Gieskes
2. Marca: Gieskes
3. Tipo: varios DIY / instalacion
4. Formato: varia
5. Estado: DIY
6. Hace: visualizadores de audio/CRT, dibujos vectoriales sobre osciloscopios, chips de video modificados
7. Senal: variable
8. I/O: variable
9. Codigo abierto: SI en gieskes.nl
10. Receta TD: XY plotter (x=audio[t], y=audio[t+k]) con persistencia (feedback)
11. Recetario: 42 + 43
12. URL: https://gieskes.nl
13. [NO VERIFICADO] (nombre exacto "Videoscope" no apareco; Gieskes tiene decenas de proyectos)

### 33. Erogenous Tones Structure (SD / HD)
1. Nombre: Structure SD, Structure HD
2. Marca: Erogenous Tones
3. Tipo: modulo Eurorack digital (nodo-OpenGL)
4. Formato: ~44 HP, 48 mm deep, 440 mA +12V
5. Estado: En produccion. 979-1398 USD (HD mostrado Knobcon 2025)
6. Hace: sinte de video basado en grafos GLSL con joystick de automatizacion, MIDI USB host, patrones y efectos. Es el competidor conceptual directo de TouchDesigner en modulo
7. Senal: entradas compuesto o LZX 1V RGB; salidas NTSC/PAL (SD) o HDMI (HD)
8. I/O: 2 in seleccionables, 2 out, MIDI USB, CV
9. Codigo abierto: No. Preset-based.
10. Receta TD: ya es TD en miniatura -> en TD se replica como red directa de TOPs/GLSL nodes con parametros animables por CHOPs
11. Recetario: 35-44 completo (es un superset)
12. URL: https://analoguehaven.com/erogenous-tones/structure
13. [VERIFICADO]

### 34. Reverse Landfill BLUR
1. Nombre: BLUR
2. Marca: Reverse Landfill (Rutger van Dijk, NL)
3. Tipo: modulo Eurorack analogico
4. Formato: 4 HP, 50 mm
5. Estado: En produccion. 129.99 USD
6. Hace: filtro lowpass de video (smear suave) con CV en cantidad
7. Senal: compuesto
8. I/O: BNC/RCA
9. Codigo abierto: No
10. Receta TD: Gaussian blur (radius controlable por CV); horizontal blur es mas fiel al original analogico
11. Recetario: 43 (CRT) + 40
12. URL: https://www.perfectcircuit.com/reverselandfill-blur.html
13. [VERIFICADO]

### 35. Reverse Landfill TFG
1. Nombre: TFG (Triple Function Generator)
2. Marca: Reverse Landfill
3. Tipo: modulo Eurorack
4. Formato: 14 HP, 3 in / 3 out
5. Estado: En produccion. ~180 USD
6. Hace: 3 generadores de funcion video-rate con 3 ranges
7. Senal: 0-1V LZX
8. I/O: jacks 1/8"
9. Codigo abierto: No
10. Receta TD: 3 rampas con freq/phase/amp separados; combinacion para formas 2D
11. Recetario: 36 + 42
12. URL: https://www.perfectcircuit.com/reverselandfill-tfg.html
13. [VERIFICADO]

### 36. Reverse Landfill CMIX / Video Matrix Mixer
1. Nombre: CMIX / Video Matrix Mixer
2. Marca: Reverse Landfill
3. Tipo: modulos Eurorack
4. Formato: 14 HP matrix (4 in x 3 out)
5. Estado: En produccion. 180-260 USD
6. Hace: mixer matricial y 6-channel mixer de video
7. Senal: compuesto / 0-1V
8. I/O: jacks
9. Codigo abierto: No
10. Receta TD: matriz NxM de gains con cableado uniforme -> TOP add por fila
11. Recetario: utilidad / 38
12. URL: https://www.perfectcircuit.com/reverselandfill-video-matrix-mixer.html
13. [VERIFICADO]

### 37. Reverse Landfill SNOW / JOG / XFADE / Nerium
Set de utilidades RL: SNOW (ruido de video), JOG (fuente de voltaje), XFADE (crossfader video), Nerium (dual VCA). Todos en produccion 130-180 USD. No open source. Recetas TD: ruido blanco + salt&pepper + hash; fuente DC; mix(a,b,t); gain*signal. Recetario: utilidad + 43. [VERIFICADO] Perfect Circuit.

### 38. Reverse Landfill Scaler
1. Nombre: Scaler
2. Marca: Reverse Landfill
3. Tipo: kit DIY Eurorack (vendido por Thonk)
4. Formato: 4 HP quad scaler
5. Estado: DIY. 50 USD aprox
6. Hace: adapta niveles entre audio-rate y video-rate
7. Senal: 0-1V <-> 0-5/10V
8. I/O: jacks
9. Codigo abierto: schematics via Thonk/RL
10. Receta TD: remap(v, in_range, out_range)
11. Recetario: utilidad
12. URL: https://thonk.co.uk/shop/reverse-landfill-scaler-kit
13. [VERIFICADO]

### 39. CHA/V (Cheap Hacky A/V)
1. Nombre: CHA/V
2. Marca: Jonas Bers
3. Tipo: DIY VGA synth
4. Formato: board a soldar, muy pequeno
5. Estado: DIY, libre. 10-15 USD en partes
6. Hace: sinte VGA barato basado en generador VGA circuit-bent; glitch, texturas RGB sincronas al audio
7. Senal: VGA + audio
8. I/O: VGA out, 3.5mm audio
9. Codigo abierto: SI - tutorial completo en jonasbers.com/chav (BOM + layout)
10. Receta TD: texture 2D synchronizada al pixel con corrupcion de offsets (deshacer scanline count por hash del audio)
11. Recetario: 43 (CRT) + 44 (glitch scanline)
12. URL: https://jonasbers.com/chav - https://hackaday.io/JonasBers
13. [VERIFICADO] - **CRITICO para entender scanline glitch**

### 40. RGBNDR
1. Nombre: RGBNDR
2. Marca: Olli Hiltunen (basado en CHA/V)
3. Tipo: DIY VGA circuit-bent
4. Formato: board pequena
5. Estado: DIY. gratis (self-build)
6. Hace: circuit-bending de generador de prueba VGA; patrones geometricos inestables
7. Senal: VGA
8. I/O: VGA
9. Codigo abierto: SI - github.com/ohss/RGBNDR
10. Receta TD: patrones de test VGA (barras, cross) + swap de buses de color
11. Recetario: 43 + 44
12. URL: https://github.com/ohss/RGBNDR
13. [VERIFICADO]

### 41. _rupture_
1. Nombre: _rupture_
2. Marca: cyberboy666 (Tim Caldwell, basado en Karl Klomp)
3. Tipo: DIY glitch circuit (standalone o Eurorack-compatible)
4. Formato: board compacta
5. Estado: DIY activo. ~40 USD PCB
6. Hace: glitcher analogico simple de video compuesto (horizontal tearing, drop sync)
7. Senal: compuesto
8. I/O: RCA in/out, 5V power
9. Codigo abierto: SI - github.com/cyberboy666/_rupture_
10. Receta TD: offset H-sync por ruido + corrupcion periodica de scanline (shift x por noise(y*k))
11. Recetario: 44 + 43
12. URL: https://github.com/cyberboy666/_rupture_
13. [VERIFICADO]

### 42. r_e_c_u_r
1. Nombre: r_e_c_u_r
2. Marca: cyberboy666 et al.
3. Tipo: instrumento Pi (sampler de video open-source)
4. Formato: box portable con Pi 4
5. Estado: DIY activo. ~300 USD total
6. Hace: video sampler/looper tipo Octatrack para video; FFmpeg + Python; MIDI
7. Senal: HDMI
8. I/O: HDMI out, USB
9. Codigo abierto: SI - comunidad grande en Scanlines
10. Receta TD: Movie File In con clip triggerable + nudge/pitch + capas
11. Recetario: utilidad (sampling)
12. URL: https://20.piksel.no/2020/11/21/r_e_c_u_r-an-open-diy-video-sampler
13. [VERIFICADO]

### 43. recurBOY
1. Nombre: recurBOY
2. Marca: cyberboy666 + Guergana Tzatchkova
3. Tipo: instrumento Pi Zero
4. Formato: minuscular, salida compuesta (TVs CRT)
5. Estado: DIY. ~60 USD
6. Hace: video-instrument para TVs CRT, generativos + sampler
7. Senal: compuesto PAL/NTSC
8. I/O: RCA, botones
9. Codigo abierto: SI
10. Receta TD: salida low-res (320x240) con scanline shader + patrones Pi
11. Recetario: 43
12. URL: https://github.com/cyberboy666/recurBOY
13. [VERIFICADO]

### 44. Octovolt Slimshader
1. Nombre: Slimshader
2. Marca: Octovolt
3. Tipo: modulo Eurorack basado en Raspberry Pi
4. Formato: Eurorack HP compacto
5. Estado: DIY / open hardware
6. Hace: modulo que corre shaders GLSL o imagenes, salida HDMI, control CV
7. Senal: HDMI, CV in
8. I/O: HDMI, jacks 1/8"
9. Codigo abierto: SI - github.com/octovolt (incluye SlowEdgeStripboard, video edge-detection)
10. Receta TD: cualquier .frag/.glsl del rig es portable; uniforms = CV
11. Recetario: 35-44 (puente directo TD <-> modulo)
12. URL: https://github.com/octovolt
13. [VERIFICADO]

### 45. Tymkrs GlitchCRT
1. Nombre: GlitchCRT
2. Marca: Tymkrs
3. Tipo: modulo Eurorack
4. Formato: mediano
5. Estado: En produccion (Tindie). ~250 USD
6. Hace: procesador glitch de video con A2H companion (audio+compuesto -> HDMI)
7. Senal: compuesto + audio -> HDMI
8. I/O: audio L/R, video, HDMI
9. Codigo abierto: No
10. Receta TD: mezcla audio como mascara de corrupcion sobre video compuesto virtual
11. Recetario: 43 + 44
12. URL: https://www.tindie.com/products/tymkrs/tymkrs-glitchcrt-eurorack-module/
13. [VERIFICADO]

### 46. LoFi Future T-420 UHG
1. Nombre: T-420 UHG
2. Marca: LoFi Future
3. Tipo: standalone/Eurorack composite glitch
4. Formato: box pequena
5. Estado: En produccion. ~400 USD
6. Hace: procesador de glitch compuesto, ideal post-Mainbow (demo con v2)
7. Senal: compuesto
8. I/O: RCA, CV
9. Codigo abierto: No
10. Receta TD: cadena de FX de glitch (slice, tear, drop) a video rate
11. Recetario: 43 + 44
12. URL: https://www.matrixsynth.com/2023/06/lofi-future-t-420-uhg-eurorack-module.html
13. [NO VERIFICADO] (pagina del fabricante no confirmada)

### 47. Jones Colorizer
1. Nombre: Jones Colorizer (3, 4 y 6 canales)
2. Marca: Dave Jones / Experimental Television Center (ETC), 1974-1975
3. Tipo: vintage / replica DIY
4. Formato: rack / modular propio ETC
5. Estado: Historico. Replicas DIY posibles
6. Hace: colorizador de 3-6 canales de luma: cada canal con hue + intensidad, interno RGB solid matting; es el "colorizer analogico" clasico
7. Senal: compuesto / RGB
8. I/O: BNC
9. Codigo abierto: schematics en archivo (Video History Project, NYSCA). Dave Jones considero Eurorack version
10. Receta TD: para cada canal de luma (rango de brillo) multiplicar por color RGB solido y sumar -> colorize por capas
11. Recetario: 38 **clasico**
12. URL: https://videohistoryproject.org/dave-jones-colorizer-experimental-television-center-studio-system-manual
13. [VERIFICADO] archivo

### 48. Rutt/Etra Video Synthesizer
1. Nombre: Rutt/Etra Video Synthesizer
2. Marca: Steve Rutt & Bill Etra, ~1972-1974
3. Tipo: vintage standalone (desviacion del haz CRT)
4. Formato: rack de video modificado
5. Estado: Historico, pieza de museo
6. Hace: deflexion electromagnetica del haz de un CRT para distorsionar la geometria de la imagen; position/brightness/color intercambiables como modulacion
7. Senal: compuesto -> CRT
8. I/O: compuesto in, CRT display propio
9. Codigo abierto: No, pero principio bien documentado; replicas digitales abundan
10. Receta TD: scan-line shader que convierte una imagen fuente en lineas horizontales desplazadas en Y por su luma (Rutt/Etra 3D classico)
11. Recetario: 39 (Rutt/Etra scan) **nucleo**
12. URL: https://en.wikipedia.org/wiki/Rutt/Etra_Video_Synthesizer
13. [VERIFICADO] Wikipedia

### 49. Sandin Image Processor
1. Nombre: Sandin Image Processor (IP)
2. Marca: Dan Sandin (U. Illinois Chicago), 1971-1973
3. Tipo: vintage modular analogico
4. Formato: rack grande, docenas de modulos interconectables
5. Estado: Historico. Plans publicados libres (Distribution Religion)
6. Hace: el Moog del video analogico: multiplicadores, keyers, osciladores, procesadores de B&W, colorizadores; patch-matrix libre
7. Senal: compuesto analogico, B&W + color
8. I/O: BNC, patch bay
9. Codigo abierto: SI (schematics y manual publicados; EVL UIC tiene archivo). Mas IP construidos que cualquier otro video synth comercial de su epoca
10. Receta TD: toda la base de 35-44 es basicamente una traduccion digital de Sandin IP: keyers, multiplicadores, colorizers, differentiators
11. Recetario: 35-44 (prototipo conceptual)
12. URL: https://www.evl.uic.edu/research/1934 - https://en.wikipedia.org/wiki/Sandin_Image_Processor
13. [VERIFICADO] - **PRIMERO para estudiar**

### 50. Fairlight CVI
1. Nombre: Fairlight Computer Video Instrument
2. Marca: Fairlight (Sydney), 1984
3. Tipo: vintage standalone digital/analogico hibrido
4. Formato: box rackable
5. Estado: Historico. Mercado de usado activo
6. Hace: procesador de video con stencil, posterize, feedback, mezcla; controlable por RS232; estilo visual MTV 80s
7. Senal: compuesto, componente
8. I/O: BNC, RS232
9. Codigo abierto: No. Firmware propietario (pero emuladores por hobbyistas)
10. Receta TD: posterize de luma + colorize + feedback con freeze frame + stencil geometrico
11. Recetario: 38 + 40 + estetica 80s
12. URL: https://en.wikipedia.org/wiki/Fairlight_(company) - https://scanlines.net/event/fairlight-cvi-released.html
13. [VERIFICADO]

### 51. EMS Spectron
1. Nombre: EMS Spectron / Spectre
2. Marca: Electronic Music Studios, UK, 1974
3. Tipo: vintage standalone analogico
4. Formato: rack/box
5. Estado: Historico. Pocas unidades existen
6. Hace: sinte de video analogico puro, patch-pin matrix (como el Synthi A pero video), generacion de formas geometricas y color
7. Senal: compuesto
8. I/O: BNC
9. Codigo abierto: No. Schematics parciales circulan.
10. Receta TD: generador de formas 2D (circulos, rects) combinados por patch-matrix virtual -> colorize
11. Recetario: 42 + 38
12. URL: https://en.wikipedia.org/wiki/EMS_Spectron
13. [VERIFICADO]

### 52. Panasonic WJ-MX50 (y familia WJ-MX / AG-MX)
1. Nombre: WJ-MX50 / WJ-MX10 / AG-MX70
2. Marca: Panasonic
3. Tipo: vintage digital AV mixer (hardware prosumer)
4. Formato: desktop broadcast
5. Estado: Descontinuado. 100-300 USD usado
6. Hace: mixer de 2+ canales de video con DVE (digital video effects): negative, mosaic, paint, strobe, trails, multi, still; memoria de 8 escenas
7. Senal: compuesto, S-video
8. I/O: BNC, RCA
9. Codigo abierto: No (manuales en manualmachine.com)
10. Receta TD: FX clasicos (negate, mosaic/pixelate, posterize, trail=feedback) con transiciones duras
11. Recetario: 38 + 40 + 44
12. URL: https://manualmachine.com/panasonic/wjmx50/1662111-user-manual
13. [VERIFICADO] manuales

### 53. Roland DVE (V-4 / V-8 / V-440HD)
1. Nombre: Roland Video Mixer series
2. Marca: Roland
3. Tipo: vintage digital mixer
4. Formato: desktop
5. Estado: Descontinuado (V-4), activos V-1HD/V-8HD. 200-800 USD usado
6. Hace: mixer de video prosumer con DVE, keyers, cromas, transiciones; standard de VJing 2000s
7. Senal: compuesto, SDI, HDMI segun modelo
8. I/O: varia
9. Codigo abierto: No
10. Receta TD: mezcla de buses A/B con transition selector + luma/chroma key + wipe patterns
11. Recetario: 38 + mezcla
12. URL: https://roland.com
13. [NO VERIFICADO] (no cubierto por busqueda)

---

## Cinco sintes abiertos (con firmware o schematics publicos) que mas vale recrear primero

Elegidos por: (1) codigo/schematic publico accesible, (2) riqueza de tecnica mapeable al recetario del usuario, (3) impacto estetico (festivales contemporaneos tipo MUTEK/CTM).

### 1. EYESY (Critter & Guitari) - https://github.com/critterandguitari/EYESY_OS
**Por que:** OS completo en GitHub, modos de usuario escritos en Python con API audio[]/knob[]/trigger, portado por la comunidad a PiSound. Es practicamente un sampler de recetas: cada modo es una funcion generativa corta que en TD se traduce casi 1:1 a GLSL con uniforms audio[] y mix[]. Cubre audio-reactividad + base de recetas 35-44. Primer bloque a construir: "set de 10 modos EYESY como base15" (un visual con 10 preset seleccionables por pad).

### 2. Sandin Image Processor - https://www.evl.uic.edu/research/1934
**Por que:** El manual "Distribution Religion" (1973) es el documento fundacional del video synth analogico. Toda la paleta del recetario (keyers, multiplicadores, diferenciadores, colorizers) viene de ahi. Recreando sus modulos canonicos en GLSL se obtiene un sistema coherente: una suite baseN que *es* un Sandin virtual. Ideal como "escena modular" (base17) para armar patches.

### 3. LZX Cadet series - schematics publicos (vida comunitaria en Scanlines/Modulargrid)
**Por que:** 11 modulos con schematic abierto que definen el vocabulario LZX (sync, VCO, ramp, processor, multiplier, fader, keyer, encoder, decoder). Cada Cadet = un snippet GLSL minimo. Reimplementar los 11 como helpers reusables en `_lib/` desbloquea componer cualquier look LZX comercial (Visual Cortex, Prismatic Ray, Topogram, etc.) por composicion.

### 4. _rupture_ / recurBOY / r_e_c_u_r (cyberboy666) - https://github.com/cyberboy666
**Por que:** Toda la linea esta en GitHub con comunidad activa en Scanlines. _rupture_ es un analog glitch minimo (receta 44 pura); recurBOY ensena como pensar en 320x240 compuesto; r_e_c_u_r aporta logica de sampler que falta en el rig. Tratar _rupture_ como base18 FX (glitch por scanline con sync drop) es imitacion directa.

### 5. Mainbow v1/v2 (Chroma Cauldron / Russell Kramer) - https://github.com/RussellKramer/Mainbow
**Por que:** Manual completo publico, arquitectura HSLA con wavefolder, compositing alpha sobre video externo. Su receta "4 rampas -> wavefold -> HSL -> alpha sobre cam" es un visual standalone excelente y encaja perfecto como visual base16 con el mixer de camara del rig (compositing con /project1 select47).

**Honorable mention:** CHA/V (Jonas Bers) - tutorial completo abierto, educa en como funciona video por dentro desde un VGA generator; obligatorio leer antes de escribir cualquier shader "scanline" del recetario 43.


---

## Actualizacion 2026-12-10: Hypno 2, Sleepy Circuits, Lo-Fi Future

Investigado por web. `sleepycircuits.com` y `lofifuture.shop` se arman con JavaScript y no se pudieron leer directo: lo de Sleepy Circuits sale de su manual oficial en GitBook [VERIFICADO]; lo de Lo-Fi Future sale de las entradas de MATRIXSYNTH (texto de producto reposteado) [NO VERIFICADO en la tienda].

### Hypno 2 (manual: https://sleepycircuits.gitbook.io/sleepy-circuits/hypno2/hypno-2-manual)
- Ya no son dos osciladores fijos: son **2 canales** y cada uno carga un shader (GLSL `.frag` o ISF), un clip, una imagen, una camara o NDI. Salida 1080p. 3 encoders + 3 botones (Canal 1 · Main · Canal 2) + pantalla tactil.
- **Main** (un solo feedback, `fx_feedback.frag`): ganancia de canal 1 y 2 de **-1 a 1** (en negativo el canal se RESTA del otro), feedback, fb x / y / zoom / rotate, **low key y hi key** (key por luminancia).
- **Por canal**: x / y offset, frequency, aspect x / y, mirror amt / rot, luma min / max, polarization, cross mod, fb mod amt, color en **OKLab** (hue, chrominance, lightness). Con clip: loop in / out y framerate (negativo = reversa).
- **Modulacion por parametro**: LFO (Ramp, Tri, Sin, Rnd, Pulse, StpRnd, Bounce, Chaos...), audio por banda, CV, MIDI CC, sync a reloj con divisiones.
- **Sampler**: graba su propia salida y la re-samplea (Loop, 1-Shot, Bounce; follow actions).
- El manual NO lista formas de oscilador ni los modos de feedback del Hypno 1 (esos quedan sin fuente primaria; un resumen los nombra "regular, hyper digital, zooming, rotating zoom").
- Otros productos documentados: Hypno 1, **Mezzz** (controlador con perillas que se pulsan) y **vidOS** (app iOS / macOS). No existe un "Fractal Synth".

Para el HYPNO del rig (`modulos/lzx_hypno`), ideas que salen de aqui y NO estan hechas: ganancias bipolares (un oscilador resta al otro), low / hi key sobre el feedback, y un canal que sea video (camara o clip) en vez de oscilador.

### Lo-Fi Future (https://www.matrixsynth.com/search/label/LoFi%20Future)
Casi todo es circuit bending de equipo comercial (scalers Extron, mixers Videonics / Feelworld, enhancers). Lo que se puede traducir a shader:
- **Fragmenter / Fragmenter 45 / Mini** (HDMI): "colour digitise" (posterizado / colorizado por bits), "fragment" que rebana la imagen y la repite a 45 grados, warp horizontal de senal debil, glitch de reloj. -> candidato a FX global de camara.
- **T-420 UHG**: Chroma Bloom, Horizontal Displace, Edge Trace (feedback que traza las zonas brillantes).
- **T-420 / Mini / LITE, SGFX 100**: desgarre de cuadro, arcoiris, negativo (glitch de sync en compuesto).
- **MIRRORPLEX**: 4 copias de la misma fuente con espejos y posterizado (multiplexor de CCTV).
- **Feedback Generator**: scaler que se retroalimenta solo, con RGB y zoom.
- **ScopeViz**: osciloscopio y Lissajous audio-reactivo con feedback (pariente del EYESY del rig).
Como produce cada efecto por dentro casi nunca lo publican: cualquier version en TD es reconstruccion del look.
