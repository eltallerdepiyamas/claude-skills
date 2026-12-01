# LZX Videomancer — investigación técnica para recrearlo en TouchDesigner

Fecha: 2026-11-18. Objetivo: recrear sus programs como GLSL TOP + redes TD.

Leyenda de verificación:
- **[SRC]** leído en código fuente VHDL (GitHub oficial `lzxindustries/videomancer-sdk` o `videomancer-community-programs`).
- **[DOC]** leído en documentación oficial (lzxindustries.net/docs, páginas de cada program).
- **[TOML]** leído en el `.toml` del program (nombres de controles, descripción corta oficial del autor). El algoritmo de esos programs NO lo leí en el VHDL salvo que diga [SRC].
- **[INF]** inferencia mía (razonada, no confirmada). Úsala como punto de partida, no como verdad.

---

## 0. Hallazgos clave (lo más importante primero)

1. **Todo es open source (GPL-3.0).** El SDK oficial trae el VHDL de 10+ programs de fábrica (Howler, Sabattier, STIC, Perlin, Mycelium, Kintsugi, YUV Amplifier, Pong, Colorbars, Passthru) y la biblioteca comunitaria trae ~110 programs con VHDL. El VHDL de los demás programs de fábrica (Elastica, Glorious, Isotherm, Scramble, Stipple, Lumarian, Corollas, Delirium, Faultplane, Fauxtress, Pinwheel, Bitcullis, YUV Phaser, Moire, Shadebob, Teletect ×6) **no está en esos repos**, pero sus páginas de manual describen la cadena de procesamiento con mucho detalle (etapas, fórmulas, LUTs).
2. **NO tiene frame store.** El FPGA es un Lattice **iCE40 HX4K (TQ144)**, con unos 128 kbit de block RAM en total (los programs usan hasta 32 bloques EBR de 4 kbit; Mycelium dice "30/32 BRAMs"). Un cuadro 1080p no cabe ni a 1 bit. El manual lo dice: "Videomancer... is not a frame store". Consecuencias:
   - Casi todo es **local al pixel** o usa **buffers de línea** (2048 px): desplazamientos horizontales por línea, ecos horizontales, vecinos de la línea de arriba.
   - El "feedback" de Howler es **recursivo línea a línea (IIR por scanline)**: cada línea lee la línea anterior ya procesada, con zoom horizontal. NO es un feedback de cuadro.
   - Los programs comunitarios con feedback "de cuadro" usan memorias minúsculas: Feedback (czartroniks) guarda luma 128×64 a 4 bit y croma 64×32 y lee con bilineal; Afterimage guarda 256×128 a 1 bit; Shadebob usa un framebuffer de 64×36.
   - **En TD esto es una ventaja:** podemos ser fieles (forzando baja resolución o recursión por línea) o "mejorarlo" con Feedback TOP a resolución completa. Hay que decidirlo por program.
3. **Señal interna:** YUV 4:4:4 a 10 bit por canal (0–1023), U/V centrados en 512, espacio de trabajo BT.601 (también en HD). Reloj de pixel de 74.25 MHz (HD) o 13.5/27 MHz (SD). Un pixel por reloj. **En GLSL todo se traduce a floats 0–1 con U,V centrados en 0.5.**
4. **12 parámetros por program** con un layout fijo: perillas P1–P6, switches S7–S11 y fader F12. Casi siempre **F12 = Mix (dry/wet)** o un umbral de luma key a negro. Cada parámetro = manual + operador de modulación + MIDI. Los valores se cargan **en cada HSYNC**, así que algunos operadores modulan **por scanline** (en TD: textura 1×H).
5. Latencia de 50 ns a 1.5 µs (≈ 4 a 100 pixeles). Es un procesador "de línea", no de cuadro.

---

## 1. Qué es (hardware, I/O, arquitectura, controles)

### 1.1 Producto [DOC]
- "Video Effects Console", **US$999**, gabinete de acero, ensamblado en Portland. FPGA programable. 234.2 × 178.1 × 75.44 mm, 12 V DC 500 mA típico / 750 mA máx (barrel 2.1 mm, centro positivo).
- **Conectores:** HDMI In/Out · analógico multiformato In/Out (CVBS, S-Video, YPbPr, RGB SoG) · **1V RGB In/Out** (nivel modular LZX) · **Audio/CV 4 canales** · **MIDI In/Out TRS tipo A** · USB device (PC, firmware, LZX Connect) · microSD · Sync Out · BOOT.
- **Formatos:** NTSC 486i59.94, PAL 576i50, 480p59.94, 576p50, 720p50/59.94/60, 1080i50/59.94/60, 1080p23.98/24/25/29.97/30. **No** soporta 1080p50/60. **No** convierte resolución ni frame rate.
- **Modos de ruteo (Vid Route Mode):** Auto (HDMI si engancha, si no analógico, si no Standalone) · HDMI In · **Dual In** (HDMI pasa directo a las salidas analógicas y la entrada analógica va al procesador, para encadenar con el modular) · Standalone (genera sin entrada) · Analog In.
- **Latencia:** "≈0.00005 a 0.0015 ms" según el program (Passthru en el mínimo, Lumarian en el máximo). Desde el firmware 1.0.0 el Sync Out compensa la fase del pipeline de cada program (`processing_delay_clks`).

### 1.2 Arquitectura interna [SRC: videomancer-sdk]
- **FPGA:** Lattice iCE40 **HX4K**, encapsulado TQ144 (`fpga/hardware/rev_b/config/hardware.toml`). Toolchain abierto (yosys/nextpnr, OSS CAD Suite).
- **MCU:** RP2040. Habla con el FPGA por SPI con frames de 16 bit: R/W̅, 5 bits de dirección y 10 bits de dato. Todos los registros son de solo escritura.
- **Chips de video** (puertos de `hardware_top.vhd`): **ADV7181C** (decoder analógico, entra al FPGA en 20 bit), **ADV7611** (receptor HDMI, 24 bit), **ADV7513** (transmisor HDMI) y **ADV7393** (encoder analógico).
- **Cores:** `yuv444_30b` (default), `yuv422_20b`, `gbr444_30b` (RGB directo) y `gbr422_20b`. Un program declara su core en el TOML.
- **Interfaz de un program** (`entity program_top`): `clk` (pixel clock), `registers_in` (RAM SPI), `data_in` y `data_out` (stream `t_video_stream_yuv444_30b` con y, u, v de 10 bit más hsync_n, vsync_n, field_n y avid).
- **Mapa de registros (ABI):**

| Reg | Campo | Notas |
|---|---|---|
| 0x00–0x05 | P1–P6 (perillas) | 10 bit, 0–1023 |
| 0x06 bits 0–4 | S7–S11 (switches) | 1 bit cada uno |
| 0x07 | F12 (fader lineal) | 10 bit |
| 0x08 | video_timing_id | 0–14: NTSC, 1080i50, 1080i59.94, 1080p24, 480p, 720p50, 720p59.94, 1080p30, PAL, 1080p23.98, 1080i60, 1080p25, 576p, 1080p29.97, 720p60 |
| 0x09–0x0B | sincronía | Solo del core (phase advance, H Phase Out/In) |

- **Latch por línea:** "On each HSYNC falling edge... the core latches 0x00–0x08 into program shadow RAM... Line-rate snapshot of 0x00–0x07 is required for firmware per-line modulation". Los parámetros pueden cambiar **por scanline**.
- **Recursos típicos:** BRAM de 4 kbit (EBR). Un buffer de línea de 2048×10 bit ocupa unos 5 EBR por canal. Ejemplos: Howler = 3 BRAM de 2048×10 (Y, U, V); Perlin = 7 BRAM; Mycelium = 30 de 32; Feedback (czartroniks) = 25 EBR.
- **Bloques DSP del SDK** (`fpga/common/rtl/dsp`), reutilizables como "vocabulario" en GLSL:
  - `proc_amp_u`: `result = (in − 0.5)·contrast + brightness`, con contrast en [0, 2] (1.0 = unidad) y brightness en [−0.5, +0.5].
  - `interpolator_u`: `a + (b − a)·t`. Es el wet/dry de casi todos los programs y tarda 4 relojes.
  - `variable_filter_s`: IIR de un polo (LPF/HPF) por pixel a lo largo de la línea. El corte es de 8 bit: un shift grueso más mezcla sigma-delta fina. `high_pass = a − low_pass`.
  - `edge_detector`, `lfsr`/`lfsr16` (ruido), `sin_cos_full_lut_10x10`, `multiplier`, `diff_multiplier_s`, `frequency_doubler`, `variable_delay_u`, `video_line_buffer`, `rgb_yuv_tables_pkg`.
  - Timing: `frame_phase_accumulator` (DDS por cuadro), `video_timing_accumulator`, `pixel_counter`, `frame_counter`.

### 1.3 Panel y modulación [DOC: user manual + modulation guide]
- **Panel:** perillas 1–6 · switches 7–11 · slider 12 ("muchos programs lo usan como fade a negro o luma key") · botones de parámetro 1–12 (eligen el foco) · perillas de modulación **Time / Space / Slope** · botones SYSTEM / MOTION / STATE · encoder · transporte START / STOP / TAP · LCD.
- **Valor de cada parámetro = Manual + Operador de modulación + MIDI** (CC y notas, MIDI Learn, MIDI Out).
- **Space** es casi siempre la ganancia (−100 a 100). **Time** y **Slope** dependen del operador.
- **Operadores** (se actualizan por campo; los marcados ★ también por scanline en P1–P6 y P12, leyendo las muestras del campo anterior "una rebanada por línea"):

| ID | Operador | Time | Slope | Traducción a TD |
|---|---|---|---|---|
| 1 | Free LFO | 50 ms–20 s | 8 formas | LFO CHOP |
| 2 | Random | slew de subida | slew de bajada | Noise CHOP + Lag CHOP |
| 3 | Turing Machine | rate | mutate | Script CHOP con registro de 8 bit |
| 4 | Bouncing Ball | gravedad | rebote | Script CHOP |
| 5 | Logistic Map | rate | caos | Script CHOP: x = r·x·(1−x) |
| 6 | Euclidean Rhythm | rate | densidad 0–16 | Script CHOP |
| 7 | Sync LFO | división 32/1–1/16 | forma | Beat CHOP + LFO |
| 8 | Audio Input | release | canal | Audio Device In + Analyze + Lag |
| 9 | Comparator ★ | umbral 0–1 V | canal | Logic CHOP |
| 10 | Pendulum | largo | damping | Script CHOP |
| 11 | Drift | paso | centrado | Noise CHOP |
| 12 | Ring Mod ★ | slew | par de canales | Math CHOP (multiplicar) |
| 13 | Cellular | rate | regla 30/90/110/150 | Script CHOP |
| 14 | Pulse Width | rate | duty | LFO square |
| 15 | Peak Hold ★ | decay | canal | Analyze peak + Lag |
| 16 | Field Accum | rate | leak | Speed CHOP |
| 17 | Slew Limiter | rise | fall | Lag CHOP |
| 18 | Perlin Noise | velocidad | octavas 1–4 | Noise CHOP |
| 19 | Wavefolder | rate | simetría (Space = folds 1–8) | Math/Expression |
| 20 | Clock Div | ÷1–÷16 | duty | Beat CHOP |
| 21 | Prob Gate | rate | largo (Space = probabilidad) | Script CHOP |
| 22 | Quantizer ★ | niveles 2–32 | canal | Math CHOP + Limit (quantize) |
| 30 | CV Input | slew | canal | (entrada CV) → Audio/MIDI |

  - Las entradas traseras se muestrean a 40 kHz y se resumen en cada frontera de campo.
- **Modulación por scanline en TD [INF]:** se toma la ventana de audio del cuadro anterior, se remuestrea a H muestras (Resample CHOP a `res_h`), se convierte en una textura de 1×H (CHOP to TOP) y en el GLSL se lee `texture(sTD2DInputs[1], vec2(0.5, uv.y)).r` como offset del parámetro. Así cada línea recibe su propio valor, igual que el hardware.
- **Programs:** se cargan desde la flash interna o la microSD (archivos `.vmprog` en `programs/`) o con LZX Connect. La salida queda en negro unos 3–5 s mientras carga. Cada program guarda hasta 8 presets de fábrica.
- **Formato .vmprog [SRC docs]:** paquete con bitstreams comprimidos con DEFLATE (uno por configuración HD/SD × standalone/dual/hdmi/analog), config binaria del TOML y firma Ed25519.
- **Desarrollo:** VHDL más TOML. Simulador "VHDL Image Tester" (GHDL sobre una imagen fija, GUI y CLI). Hay una guía oficial para generar programs con IA (`docs/ai-program-generation-guide.md`).

---

## 2. Lista de programs

### 2.1 Fuente de la lista [DOC: /docs/instruments/videomancer/manual/programs]
**Programs embebidos (27):** Passthru YUV, Colorbars, Bitcullis, Corollas, Delirium, Elastica, Faultplane, Fauxtress, Glorious, Howler, Isotherm, Kintsugi, Lumarian, Mycelium, Perlin, Pinwheel, Sabattier, Scramble, Stipple, Teletect Dither, Teletect Enhancer, Teletect Finisher, Teletect Mosaic, Teletect PixSort, Teletect RamBend, YUV Amplifier, YUV Phaser.

**Biblioteca oficial LZX (6):** Passthru RGB, Colorbars RGB, Moire, Pong, Shadebob, Stic.

**Nombres de marketing** en la página de producto, con su program: Pop Art Posterize = *stipple* · Technicolor Film = *glorious* · Signal Scramble = *scramble* · Scanimate Warp = *elastica* · Thermal False Color = *isotherm* · Retro Color Quantize = *stic*.

**Autores:** Lars Larsen (LZX) firma Howler, Sabattier, STIC, Perlin, Mycelium, Kintsugi y YUV Amplifier [SRC]. "Teletect" es un desarrollador externo (Teletect Toolkit, GPL-3.0) [DOC].

**Comunitarios (~110, GitHub `videomancer-community-programs`):** autores czartroniks (~95 programs), boneoh (8), homegrownvhs / Adam Pflanzer (4), claytron (1) y jacobroufa (1). La lista completa está en la §2.4.

### 2.2 Convención para todas las recetas (GLSL TOP)
```glsl
// Entradas: sTD2DInputs[0] = video (RGB 0-1). Opcional [1] = mod por scanline (1xH).
uniform vec4  uP123_4;   // x=P1 y=P2 z=P3 w=P4   (0..1  = 0..1023/1023)
uniform vec2  uP56;      // P5 P6
uniform float uF12;      // fader 12 (normalmente Mix)
uniform ivec4 uS;        // S7..S10 (0/1)
uniform int   uS11;
uniform float uTime, uFrame;   // absTime.seconds / absTime.frame
uniform vec2  uRes;            // res de salida (seguir show -> Resolucion)

// BT.601 (el Videomancer trabaja en 601 incluso en HD)
vec3 rgb2yuv(vec3 c){ float y=dot(c,vec3(.299,.587,.114));
  return vec3(y, (c.b-y)*0.564+0.5, (c.r-y)*0.713+0.5); }
vec3 yuv2rgb(vec3 v){ float y=v.x, u=v.y-0.5, w=v.z-0.5;
  return vec3(y+1.403*w, y-0.344*u-0.714*w, y+1.773*u); }

float procamp(float x,float contrast01,float bright01){ // proc_amp_u
  return clamp((x-0.5)*(contrast01*2.0)+0.5+(bright01-0.5),0.,1.); }
vec3  wetdry(vec3 dry,vec3 wet,float t){ return mix(dry,wet,t); } // interpolator_u
float q10(float x){ return floor(x*1023.0+0.5)/1023.0; }          // resolución 10 bit
float lineIdx(){ return floor(gl_FragCoord.y); }                  // "por scanline"
// LFSR -> hash estable por pixel/línea/cuadro
float hash(vec3 p){ p=fract(p*vec3(443.897,441.423,437.195));
  p+=dot(p,p.yzx+19.19); return fract((p.x+p.y)*p.z); }
float bayer4(vec2 p){ ivec2 i=ivec2(mod(p,4.)); int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);
  return (float(m[i.y*4+i.x])+0.5)/16.0; }
// DDS / acumulador de fase: phase = fract(phase0 + inc*n)
```
- **Ojo con la orientación:** en GLSL de TD, y=0 es ABAJO; el raster del Videomancer empieza ARRIBA. Para efectos "de la línea anterior" usar `line = uRes.y-1-floor(gl_FragCoord.y)`.
- **Mapeo al rig** (5 sliders: intensidad · velocidad · distorsión · color · firma) [INF]: intensidad = F12 Mix o "Amount" · velocidad = la perilla Speed/Rate · distorsión = Amplitude/Depth · color = Hue/Palette/Sat · firma = el parámetro que más distingue al program (va al slot 5, según la regla del proyecto). Los switches pasan como extras a la UI.
- **Audio:** en el hardware entra como operador por parámetro. En el rig usar `master_audio`/Energy por CHOP Export a la uniform del parámetro que corresponda: Space = ganancia, Time = Lag.

### 2.3 Programs oficiales: parámetros, algoritmo y receta TD

#### Howler — feedback "howl-round" (Doctor Who 1963) [SRC howler.vhd, Lars Larsen]
**Controles:** P1 Zoom · P2 Decay · P3 Inject · P4 Color Drift · P5 H Shift · P6 Brightness · S7 Zoom Polar (Expand/Contract) · S8 Drift Dir (CW/CCW) · S9 Self-Excite (LFSR) · S10 Channel Lock · S11 Freeze · F12 Mix.

**Algoritmo exacto** (10 bit, 16 relojes):
```
zf  = expand ? (zoom + 512)/1024 : (1536 - zoom)/1024     // 0.5 .. 1.5
hs  = acumulador16 += Hshift cada cuadro; usa bits[15:6]
rd  = ((x - cx) * zf) + cx + hs   (wrap modulo ancho activo, o 1024 en HD)
fb  = BRAM_línea[rd]                  // lo escrito por la(s) línea(s) anterior(es)
src = selfExcite ? LFSR16 : input
acc = sat( fb*decay/1024 + src*inject/1024 )               // por canal Y,U,V
k   = CW ? (drift-512) : (512-drift)                       // bipolar, centro = 0
U'  = (U-512) - (V-512)*k/512 ;  V' = (V-512) + (U-512)*k/512   // Givens aprox.
if !channelLock: V' = -V'
BRAM_línea[x] = (acc.Y, U'+512, V'+512)   (no escribe si Freeze)
out.Y = min(1023, acc.Y*brightness/512) ; mix con dry
```
- **Clave:** el buffer es **una sola línea de 2048 px**. La recursión avanza **hacia abajo, línea por línea**: cada scanline es la "siguiente generación" de la anterior, con zoom horizontal respecto al centro. Por eso la estructura crece verticalmente dentro del mismo cuadro, y también entre cuadros, porque el buffer persiste.
- Con decay + inject > 1 la imagen satura a blanco (supercrítico), con < 1 se apaga y en ≈1 se sostiene [DOC].

**Receta TD (tres niveles de fidelidad):**
1. **Fiel (recursión por scanline):** GLSL **Compute** (GLSL TOP en modo compute) con un workgroup de 1×1024 hilos. Cada hilo cubre ancho/1024 columnas. Loop `for y in 0..H-1` con `barrier()` entre filas: `row[y] = f(row[y-1] @ zoom(x), input[y])`. La fila anterior vive en `shared float lineY[2048]`, más U y V. La última fila se guarda en una textura 1×W que entra al siguiente cuadro (Feedback TOP de 1 px de alto) para la persistencia entre cuadros. Así se reproduce exactamente el IIR por línea.
2. **Aproximación barata:** Feedback TOP de resolución completa; el GLSL lee el feedback en `vec2(cx + (x-cx)*zf + hs, y + 1px)`, es decir, la línea de arriba del cuadro anterior. Da un "chorreo" vertical parecido pero a la velocidad de 1 línea por cuadro. Para acelerarlo, encadenar N pasadas GLSL por cuadro, cada una corriendo 1 línea.
3. **"Espíritu" howl-round clásico:** Feedback TOP con zoom 2D y rotación de UV; es lo que hace el program comunitario *Feedback*.
- **Uniforms:** zoom, decay, inject, drift (bipolar), hshift_acc (lo acumula un CHOP Speed), brightness, flags.

#### Sabattier — pseudo-solarización + línea Mackie [SRC sabattier.vhd]
**Controles:** P1 Y Inversion · P2 UV Inversion · P3 Mackie Gain · P4 Mackie Width · P5 Tint · P6 Threshold · S7 Equidensity · S8 Polarity · S9 Channel (Y / YUV) · S10 Curve (S/W) · S11 Metallic · F12 Mix.

**Algoritmo exacto:**
```
y = polarity ? 1023-y : y
prox(x): S-curve -> 512 - |x-512|            (triángulo con pico en el medio tono)
         W-curve -> 2*tri con picos en 256 y 768
dipY = prox(y)*Yamt/1024 ; if equidensity dipY = min(1023, 2*dipY)
Ys = clamp(y - dipY) ; Us = clamp(u - prox(u)*UVamt/1024) (igual V)   // si Channel=YUV
grad = |Ys[n] - Ys[n-2]| ; grad = grad>thr ? grad : 0
mack = min(512, grad*gain/1024)
mackIIR = (a*prev + (16-a)*mack)/16 ,  a = MackieWidth>>6   // ensanche horizontal IIR
Y = min(1023, Ys + mackIIR)
t = metallic ? 1023 : tint/4 ;  ts = t*Y >> 12
U = U + ts ; V = V - ts   ; luego mix
```
**Receta TD:** GLSL TOP de una pasada, con el input en entrada 0. Para el gradiente leer los texels x-2 (`texelFetch`). El IIR horizontal de ancho se aproxima con un kernel exponencial 1D de 8–16 taps hacia la izquierda: `w_k = (a/16)^k`. Si se quiere exacto, segunda pasada compute por fila. Cero feedback.

#### STIC — Intellivision STIC [SRC stic.vhd]
**Controles:** P1 Tile Size · P2 Stack Hue (16 nombres) · P3 Stack Rate · P4 Saturation · P5 Threshold · P6 Brightness · S7 Mode (Color Stack / Colored Squares) · S8 Grid · S9 Scanlines · S10 Sprite Flicker (20 Hz) · S11 Scan Strength · F12 Mix.

**Algoritmo:** cuantiza cada pixel a la paleta de 16 colores por **distancia Manhattan en YUV**. Color Stack: cada tile de 8×8 lleva un foreground (el color de paleta más cercano) y un fondo que rota en un stack de 4, avanzando cada N tiles (P3). El umbral P5 separa foreground de fondo. Colored Squares: cada tile se parte en 4 bloques de 4×4, cuantizados a los 7 colores de foreground. Luego grid, scanlines y parpadeo de sprite a 20 Hz.

**Paleta exacta en 10 bit (Y, U, V) [SRC]:** 0 (64,512,512) · 1 (180,740,380) · 2 (300,380,780) · 3 (280,380,380) · 4 (620,420,540) · 5 (350,360,340) · 6 (800,340,560) · 7 (940,512,512) · 8 (620,512,512) · 9 (550,660,380) · 10 (560,360,700) · 11 (260,420,600) · 12 (600,560,720) · 13 (520,620,460) · 14 (620,380,420) · 15 (300,680,720). Orden de nombres del TOML: Black, Blue, Red, Dk Green, Tan, Green, Yellow, White, Grey, Cyan, Orange, Brown, Pink, Lt Blue, Yel-Grn, Purple.

**Receta TD:** GLSL de una pasada. El tile se promedia leyendo su centro, o se hace Resolution TOP a W/8 con filtro box y luego Nearest. Loop `for i<16` con `d = abs(dy)+abs(du)+abs(dv)`. El índice del stack sale de `floor(tileIndex/rate + uTime*...)`. El flicker se hace con `mod(uFrame,3)`.

#### Perlin — ruido de gradiente + paletas [SRC perlin.vhd]
**Controles:** P1 Scroll X · P2 Scale (8 pasos) · P3 Scroll Y · P4 Warp · P5 Palette Shift · P6 Palette Speed · S7 Texture (Gradient / Ridged) · S8 Palette A/B · S9 Warm/Cool (Marble, Fire, Ocean, Neon) · S10 Video (Noise / Multiply por Y) · S11 Octave (1× / fBm 2×) · F12 Mix.

**Algoritmo:**
- Perlin 2D con 8 gradientes de brújula y hash XOR-fold por celda, más smoothstep cúbico `3t²−2t³`.
- La octava 2 es *value noise* a frecuencia 2× con los mismos pesos.
- **Domain warp:** un buffer de 256 columnas guarda el ruido de la línea anterior y lo suma como perturbación de **Y** a la línea siguiente (feedback auto-referente línea a línea).
- Ridged = `abs()`. Contraste 1.125× centrado. La paleta es una LUT de 256 entradas YUV con fase animada por DDS.

**Receta TD:** GLSL generador. Para el warp: `n = noise(p + vec2(0, warp*prevLineNoise))`. La versión fiel necesita la línea de arriba, así que se aproxima con `noise(p - vec2(0,1px))` evaluado dos veces, o con Feedback TOP desplazado 1 línea. Paletas: Ramp TOP de 256×1 más Lookup TOP, con offset animado por un uniform de fase.

#### Mycelium — reacción-difusión de 3 especies [SRC mycelium.vhd]
**Controles:** P1 Feed (F) · P2 Kill (k) · P3 Diffusion · P4 Net Growth · P5 Color Map · P6 Net Decay · S7 Freeze · S8 Seed Mode (Continuo / One-Shot) · S9 Pattern (Spots / Stripes) · S10 Net Layer (UV-Tips / Web) · S11 Invert · F12 Mix.

**Ecuaciones [SRC]:**
```
du/dt = Du·∇²u − u·v² + F(1−u)
dv/dt = Dv·∇²v + u·v² − (F+k)·v
dw/dt = Dw·∇²w + (v >> growth_shift) − (w >> gamma_shift)     // red de hifas persistente
```
- **Laplaciano aproximado de 3 vecinos** (izquierda, norte, noroeste), con el norte sacado de buffers de línea. Por eso el patrón tiene una dirección preferente diagonal.
- **Siembra:** V se siembra donde la luma de la entrada supera un umbral, más una siembra escasa con LFSR.
- **Color:** paleta "triplex" de 16 zonas. IIR temporal en luma.

**Receta TD:** Feedback TOP en formato RGBA32float con R=u, G=v, B=w. GLSL con 4–16 iteraciones por cuadro (encadenar GLSL TOPs o meter un loop dentro de un compute). Laplaciano de 5 o 9 puntos para el look "bonito", o de 3 vecinos (←, ↑, ↖) para el look Videomancer. Siembra con `step(thr, lumaIn)`. Un GLSL final de color mapea (u, v, w) a una paleta (Ramp + Lookup).

#### Kintsugi — grietas de oro sobre bordes [SRC kintsugi.vhd]
**Controles:** P1 Sensitivity · P2 Crack Density · P3 Line Thickness · P4 Tone · P5 Gold Brightness · P6 Balance · S7 Glow (solo H / H+V+croma) · S8 Cracks (Halo / Shatter) · S9 Metal (oro / platino) · S10 Emboss · S11 Patina · F12 Mix.

**Algoritmo:**
- Bordes: `|Y[n]−Y[n−1]|` (H), `|Y − Y_lineaAnterior|` (V), `|Y[n]−Y[n−8]|` (lookback diagonal) y `max(|ΔU|,|ΔV|)` (croma).
- Donde el borde supera el umbral, pinta oro con Y≈900, U≈450, V≈620; el platino es Y≈900, U≈650, V≈370 (valores de 10 bit).
- Brillo del oro con dither LFSR. La calidez oscila con una onda triangular por cuadro (V ≈ 1.5×U).
- Los "shards" (zonas sin borde) se oscurecen con Balance (procamp) o se reemplazan por emboss 2D. Patina = tinte verde, más fuerte en las zonas oscuras.
- La persistencia vertical del mapa de bordes engrosa la grieta.

**Receta TD:** GLSL de una pasada con texelFetch de los offsets (−1,0), (0,+1) y (−8,0). Halo = dilatación (2ª pasada o Blur TOP del mapa de bordes) sumada aditivamente.

#### YUV Amplifier [SRC]
**Controles:** P1–P3 = ganancia de Y, U y V (512 = unidad) · P4–P6 = offset (512 = 0) · S7–S9 invierten Y, U o V · S10 Fade a Black/White · S11 Bypass · F12 Fade Amount (Y hacia negro o blanco, U/V hacia 512).

**Receta TD:** un GLSL con `procamp` por canal.

#### Elastica — "Scanimate Warp" [DOC]
**Controles:** P1 H Freq · P2 H Amp · P3 Cross-Mod · P4 V Freq · P5 V Amp · P6 Anim Speed · S7+S8 = onda (Sine / Tri / Saw / Square) · S9 V-Warp · S10 Edge (Clamp / Wrap) · S11 Animate · F12 Mix.

**Algoritmo [DOC]:**
- DDS H: avanza **una vez por línea** y se resetea por campo. DDS de animación: avanza una vez por cuadro. Se suman las fases.
- Seno con LUT de cuarto de onda de 64 entradas. DDS V con onda triangular: `|vwave|·CrossMod` modula la amplitud H.
- `read = x + wave·ampMod` con clamp a negro o wrap. **Desplaza solo luma; el croma no se mueve.**
- V-Warp: `vwave·Vamp > 512` hace que la línea salga en negro (salto de líneas).
- Buffer ping-pong de 2×2048.

```glsl
float L = lineIdx(); float ph = fract(L*mix(.0005,.05,P1) + uAnimPhase);
float w = wave(ph,shape);                    // -1..1
float vv = abs(2.*fract(L*mix(.0002,.02,P4))-1.);
float amp = P2 * mix(1., vv, P3);            // [INF] forma exacta del cross-mod no publicada
float sx = x + w*amp*uRes.x;                 // mismo desplazamiento en toda la línea
// edge: wrap -> mod(sx,W); clamp -> fuera = negro
vec3 a = rgb2yuv(texelFetch(in0, ivec2(sx,y),0).rgb), b = rgb2yuv(texelFetch(in0,ivec2(x,y),0).rgb);
vec3 o = vec3(a.x, b.yz);                    // luma desplazada, croma en su lugar
if (vwarp && vv*P5 > .5) o = vec3(0,.5,.5);
```

#### Delirium — distorsión sinusoidal de 2 capas en cascada [DOC]
**Controles:** P1–P3 = Amplitud, Frecuencia y Velocidad de la capa 1 · P4–P6 = lo mismo para la capa 2 · S7/S8 Modo de cada capa (Vert = el argumento es la línea; Horiz = el argumento es x, efecto acordeón) · S9 Cascade (L1>L2 / L2>L1) · S10 Phase Link · S11 Phase Lock · F12 Mix.

**Algoritmo:** `out = in[x + A·sin(f·eje + fase)]` por capa. La capa 2 lee la salida de la capa 1 (dos buffers de línea). Fuera de rango se hace clamp al borde. Seno con LUT de cuarto de onda de 64 entradas. Solo luma.

**Receta TD:** dos GLSL TOPs encadenados (o uno con dos lecturas: `x1 = x + A1·sin(...)` y luego `x2 = x1 + A2·sin(f2·(modo? x1 : L) + ph2)` [INF]). La fase se acumula con un Speed CHOP.

#### Scramble — "Signal Scramble" (VideoCrypt / Nagravision) [DOC]
**Controles:** P1 Cut Depth · P2 Decode · P3 Seed · P4 Invert Period (0–7, bit del contador de línea) · P5 Jitter · P6 Drift Rate · S7 Mode (LFSR / Sawtooth) · S8 Invert (Luma / YUV) · S9 Drift · S10 Luma Mod · S11 Double · F12 Mix.

**Algoritmo:** rotación circular de cada línea:
`read = (cut(L)·Depth − Decode + Drift + Y·LumaMod + Double + Jitter(L)) mod W`
(la suma de esos términos es mía [INF], los términos son [DOC]).
- `cut(L)` sale de un LFSR de 16 bit recargado con Seed en cada cuadro, o de una rampa sawtooth = L.
- Inversión periódica: `bit(L, n)`.
- Lecturas fuera de rango: negro con U=V=512.

```glsl
float cut = sawMode ? fract(L/uRes.y) : hash(vec3(L, uSeed, 0.));
float off = cut*P1 - P2 + uDrift + hash(vec3(L,uFrame,1.))*P5*0.1 + (dbl? hash(vec3(L,uSeed,7.)) : 0.);
float sx = mod(x + (off + lumaMod*Y)*uRes.x, uRes.x);
if (P4>0 && mod(floor(L/exp2(P4)),2.)==1.) y = 1.-y;   // + UV si Full YUV
```

#### Stipple — "Pop Art Posterize" (cuantizador retro) [DOC]
**Controles:** P1 Palette (Game Boy, CGA modo 4, Mac B/N, NES, EGA, C64, Amiga OCS, Amstrad CPC; 16 slots cada una) · P2 Dither Size (None / 2×2 / 4×4 / 8×8) · P3 Dither Amt · P4 Brightness · P5 Contrast · P6 Saturation (4 niveles: 0 / 50 / 100 / 150 %) · S7 Pixel Dbl · S8 Scanlines · S9 Bayer / Noise · S10 Invert · S11 Dith Phase (XOR de la dirección Bayer) · F12 Mix.

**Algoritmo:** `Y → contraste → brillo → invert → + (bayer−32)·amt → índice de 4 bit → ROM de paleta (YUV BT.601) → saturación → pixel doubling / scanlines`. **El croma de entrada se descarta.**

**Receta TD:** GLSL con las paletas en un Table DAT de 128 filas, convertido a textura de 16×8 (DAT to → CHOP to TOP), o como array const. `idx = floor(clamp(Y + (bayer-0.5)*amt*(1/16),0,.999)*16)`.

#### Glorious — "Technicolor Film" (Process 4) [DOC]
**Controles:** P1 Red Exp · P2 Blue Exp (verde = promedio de ambos) · P3 Contrast (curva H&D) · P4 Fringe (0–7 px) · P5 Saturation · P6 Matrix Bleed · S7 Era (3-Strip / 1-Strip = fringe a la mitad) · S8 Toe Lift · S9 Mono Sep · S10 Film Fade (R a la mitad) · S11 Negative · F12 Mix.

**Cadena:** `YUV→RGB → R·Rexp, G·avg(Rexp,Bexp), B·Bexp → H&D (toe ×0.5 + lift, recta ×1, hombro ×1/8) → fringe (R adelantado n px, B atrasado n px) → bleed (vecino a 1×, opuesto a 0.5×) → fade → Y≈R/4+5G/8+B/8 → UV·sat → negativo → mix`.

```glsl
vec3 rgb = yuv2rgb(yuvAt(x));                                  // usar texel x+n para R, x-n para B
rgb *= vec3(Rexp, .5*(Rexp+Bexp), Bexp);
rgb = hd(rgb, contrast, toeLift);   // [INF] puntos de quiebre no publicados: toe<0.25, hombro>0.75
rgb += bleed*(rgb.gbr + .5*rgb.brg);    // [INF] "vecino" = canal siguiente
if(aged) rgb.r *= .5;
float Y = dot(rgb, vec3(.25,.625,.125));
```

#### Isotherm — "Thermal False Color" [DOC]
**Controles:** P1 Posterize (0–7) · P2 Contour Interval (cada 4…256 niveles; el máximo apaga los contornos) · P3 Smoothing (IIR horizontal) · P4 Contrast · P5 Brightness · P6 Contour Width · S7+S8 Palette (Ironbow / White-Hot / Rainbow / Black-Hot) · S9 Auto Range · S10 HUD (cruz y esquinas de 40 px) · S11 Invert Map · F12 Mix.

**Algoritmo:** `Y → IIR H → auto-range (envolvente IIR de min/max por cuadro) → ganancia/centrado → posterize (máscara de LSBs) → paleta de 16 puntos con interpolación lineal → contornos (comparación de bits potencia de 2 sobre Y posterizada) → HUD → mix`. Solo usa Y.

**Receta TD:** Analyze TOP (Minimum y Maximum de la luma, a resolución baja) → TOP to CHOP → Lag CHOP → uniforms `uMin`, `uMax`. Paleta: Ramp TOP de 16 keys más Lookup. Contorno: `fract(Yq*1023/interval) < width`.

#### Lumarian — corrección de color + realce de bordes [DOC]
**Controles:** P1 Contrast · P2 Brightness · P3 Saturation · P4 Gamma (−2…2) · P5 Edge Gain · P6 Edge Cutoff · S7 Luma Invert · S8 Chroma Invert · S9 Edge Invert · S10 Edge Rectify · S11 Edge Select · F12 Luma Blank (key a negro).

**Algoritmo:**
- `Y = (Y−.5)·c + .5 + b`.
- Gamma: crossfade entre `Y²` (exponencial) y `1−(1−Y)²` (logarítmica) según el signo del parámetro; al centro, aproximadamente lineal.
- Edge: HPF IIR variable horizontal (`variable_filter_s`), luego un rectificador de 8 modos (half / full wave, polaridad) y una ganancia que se mezcla en paralelo.
- Croma: invert → procamp de saturación (centro 512) → retraso.
- Al final, `Y < blank → (0, .5, .5)`. Es el program con más latencia (unos 47 relojes).

**Receta TD:** GLSL con una HPF 1D: `hp = Y − lpIIR`, y `lpIIR` aproximado con un promedio exponencial de 8 taps hacia la izquierda. `rect = mode==full ? abs(hp) : max(hp,0)`.

#### Corollas — procesador armónico (wavefolder en cascada) [DOC]
**Controles:** P1 Offset · P2–P6 = Hue 1/2 (offsets de los armónicos 2× y 4× → Y), Span (contraste) y Hue 3/4 (8× → U, 16× → V) · S7 invierte la base · S8–S11 invierten cada armónico · F12 Threshold (key).

**Algoritmo:** `b = (Y−.5)·Span + .5 + Offset`; el doblador es `d(x)=|2x−1|` (pliegue en 512). Luego `h1=d(b)`, `h2=d(h1)`, `h3=d(h2)`, `h4=d(h3)`; `Y=(h1'+h2')/2`, `U=h3'`, `V=h4'` (con offsets e inversiones; el croma va "biased a neutro"). **Ignora el croma de entrada.**

```glsl
float b = clamp((Y-.5)*Span*2.+.5+Off,0.,1.); if(invS) b=1.-b;
float h1=abs(2.*b-1.), h2=abs(2.*h1-1.), h3=abs(2.*h2-1.), h4=abs(2.*h3-1.);
// aplicar invert y offsets (fract(h+hue)) [INF: wrap vs clamp no especificado]
vec3 o = vec3(.5*(h1+h2), h3, h4);   // U,V: [INF] escala alrededor de .5
```
Es el **"colorizer de rampas" LZX por excelencia**: aplicado a una rampa H o radial produce pétalos. Ideal para un visual del rig con entrada = Ramp TOP o cámara.

#### Pinwheel — rotación de hue por luma [DOC]
**Controles:** P1 Hue (±180°) · P2 Saturation · P3 Brightness · P4 Luma→Hue · P5 Posterize (máscara de bits sobre Y; AND = clean, XOR = glitch) · P6 Luma Gain · S7 Colorize · S8 Luma Invert · S9 Chroma Invert · S10 Crush Mode · S11 Bypass · F12 Chroma Crush.

**Algoritmo:** `θ = Y·LumaToHue + Hue`; `U' = U·cosθ − V·sinθ`, `V' = U·sinθ + V·cosθ`; `UV' = rot·sat + 512`; `Y' = Y·gain + bright`; crush con `uint(Y*1023) & mask` o `^ mask`.

**Receta TD:** GLSL de una pasada. El crush en GLSL 3.30+ es con `uint` y operaciones bit a bit.

#### Bitcullis — bitcrusher / mosaico [DOC]
**Controles:** P1 Hori Decimate · P2 Vert Decimate · P3 Luma→Hori · P4 Luma Poster · P5 Chroma Poster · P6 Luma→Chroma · S7 Luma Invert · S8 Bit Order (reverso) · S9 Dither · S10 Ordered (4×4) / Random · S11 Bypass · F12 Threshold.

**Algoritmo:** sample & hold H y V con acumuladores (las fronteras aliasan). La frecuencia H depende de Y. Posterize por canal y bit-reverse: Y con los 10 bits; U/V conservan el MSB y revierten 9 bits. Dither de ±8/1023. Al final, key a negro.

**Receta TD:** GLSL que, para el S&H dependiente de luma, recorre hacia la izquierda hasta encontrar el inicio del bloque: un loop de máximo N con un acumulador `acc += rate(Y)` y un sample en cada overflow [INF]. Aproximación: `x0 = floor(x/size)*size` con `size = mix(maxS,1,Y*P3)`. Bit-reverse con `bitfieldReverse(uint) >> 22`.

#### Faultplane — bandas espejadas y desplazadas [DOC]
**Controles:** P1 Top Delay · P2 Top Displace · P3 Vert Freq · P4 Bot Delay · P5 Bot Displace · P6 Horiz Freq · S7/S8 Top/Bot Flip · S9/S10 Top/Bot Invert · S11 Blank Invert · F12 Line Blank.

**Algoritmo:**
- Acumulador A (vertical) y acumulador B (horizontal); cada uno da una rampa y un bit de "clock" (su MSB, una onda cuadrada). `sel = clkA XOR clkB` (bandas, o tablero si B > 0).
- Cada zona: `rd = 2·procamp(rampA; gain=Displace, off=Delay)`, en lectura circular, con espejo (la línea se escribe al revés) e inversión antes de escribir.
- Blank: si ambas rampas quedan bajo el umbral, sale negro.

**Receta TD:** GLSL de una pasada:
```glsl
rampA = fract(L*fV); rampB = fract(x*fH);
sel = (rampA>.5) != (rampB>.5);
off = 2*(rampA*disp + delay);
sx = mod(flip ? W-1-x : x + off*W, W);
```

#### Fauxtress — "Fortress falso" (NCOs + delay con feedback) [DOC]
**Controles:** P1 H Rate · P2 V Rate · P3 Anim Rate · P4 Delay (0–511 px, solo Y) · P5 Feedback (0 / 25 / 50 / 100 %) · P6 Depth (4 niveles) · S7 H Lock · S8 V Lock · S9 Luma Src (Osc / Video = cruce del MSB de Y) · S10 Phase Wrap (XOR de la fase de animación con los bits del pixel) · S11 Invert · F12 Mix.

**Algoritmo:** NCOs de 16 bit (los 10 bits del parámetro van arriba) → S&H H → blend de Depth → XOR con la fase → `Y = sat(Y + Ydelay·k)`, con línea de retardo horizontal de hasta 512 px y feedback (un **eco horizontal recursivo**) → S&H V → invert → mix.

**Receta TD:** el eco recursivo horizontal es exacto con un compute por fila (loop en x). Aproximación: suma de 4 ecos `Σ k^n·Y(x − n·d)`. Para el XOR: `uint(Y*1023) ^ (uint(animPhase*1023) & 0x3C0)`.

#### YUV Phaser — retardo horizontal por canal modulado por el propio valor [DOC]
**Controles:** P1–P3 = fase de Y, U y V (0–1023 px) · P4–P6 = Displace de Y, U y V (0–200 %) · S7–S9 flip por canal · S10 Fade a negro/blanco · S11 Bypass · F12 Fade Amount.

**Algoritmo:** `delay_c = Phase_c + (valor_c · Displace_c) >> 10` (BRAM de hasta 2048). Luego `out_c(x) = in_c(x − delay_c)`.

**Receta TD [INF]:** el valor que manda el retardo es el del pixel actual, así que se aproxima con `out_c(x) = in_c(x − Phase − in_c(x)·Disp·k)` en un GLSL de una pasada. Look de "fringing" cromático por contenido.

#### Teletect (6 programs, autor externo) [DOC]
- **Dither:** 5 colores (negro, blanco y 3 hues) o RGB a 8/64 colores. *Error diffusion solo hacia abajo* (abajo-izquierda, abajo y abajo-derecha; nada lateral) o Bayer 4×4 / 8×8. Nearest con luma ×2 de peso, o Forced por 5 bandas de luma. Página Perform / Edit en S11.
  - TD: Bayer en GLSL. La difusión hacia abajo se hace con un compute por columnas que recorre y.
- **Enhancer:** "enhancer circuit-bent". Peaking (hasta ×3.75) hacia un clipper con drive exponencial (≈×62), croma ×12, smear corto/largo, blowout con cola a la derecha. 4 ramas (Clip, Echo, Ring, Chroma) con Variation 1/2. El estado recursivo se resetea en el blanking (es determinista).
  - TD: GLSL con unsharp horizontal + `tanh`/clip + IIR horizontal (kernel exponencial a la izquierda).
- **Finisher:** mastering. Peaking (taps de 1/2/3 px según la resolución), "Exposure" tipo diodo en RGB (sube el canal débil hacia el fuerte, máximo 80 % de la brecha), sombras y altas con máscaras suaves, leveler lento de ±1/8, clamp legal.
  - TD: GLSL + Analyze TOP con Lag para el leveler.
- **Mosaic:** bloques cuyo tamaño sigue a la luma (Min/Max, aspect 1:8…8:1, Scale, gate por umbral). Grilla gruesa de 16 px. El color es el promedio de la primera fila o el pixel superior izquierdo. Sin frame store: el bloque se decide al empezar y "las filas de abajo lo continúan".
  - TD: GLSL con cuadtree de 2 niveles, o Resolution TOP a varias escalas y selección por luma [INF].
- **PixSort:** pixel sorting en streaming. Una línea de estado de "strand" por columna (color, vida restante, brillo previo). La semilla es un pixel sobre o bajo el umbral; acepta candidatos según Order y hace slew del color con Flow; Texture copia directo si el contraste local es alto. Dirección abajo o derecha. Determinista.
  - TD: compute por columna recorriendo y (o por fila recorriendo x); es la recreación fiel y barata.
- **RamBend:** circuit-bending de una memoria corta de video. Route (dirección de lectura), Data (corrompe el valor), Clock (atasca la lectura), Drive (feedback y fold/wrap), Chroma, Hold (regiones protegidas de 4×4 a 512×64), escrituras "stale".
  - TD [INF]: Feedback TOP más GLSL que lee con direcciones corrompidas: `addr = x ^ (hash·route)`, `stall = step(hash, clock)` mantiene el texel anterior en x, y wrap con `fract(v·(1+drive))`.

#### Moire (biblioteca oficial) [DOC]
**Controles:** P1 Pitch A (4–64 px, 8 pasos) · P2 Angle A (16 pasos, 0–180°) · P3 Video Mod (Y desplaza la grilla B) · P4 Pitch B · P5 Angle B · P6 Anim Speed · S7 Grid A (Sine / Ellipse 2:1) · S8 Grid B (Circles / Arcs) · S9+S10 Combine (Multiply / Add / SoftDiff / SoftMin) · S11 Fine (×2) · F12 Mix.

**Algoritmo:** coordenadas rotadas, distancia aproximada con *alpha-max-beta-min*, `sin(dist·freq + animPhase)` desde una LUT de 256 entradas, combinación de las dos grillas y salida **en gris** (U=V=.5).

**Receta TD:** generador GLSL (o FX con mix).
```glsl
A = .5+.5*sin(TAU*(rot(p,aA).x)/pitchA + ph);
B = .5+.5*sin(TAU*length(rot(p,aB)+vec2(Y*mod,0))/pitchB + ph);
```

#### Shadebob (biblioteca oficial) [DOC]
**Controles:** P1 Speed · P2 Decay · P3 Bob Size (2–9 celdas) · P4 Hue Speed · P5 Bright · P6 Ratio (Lissajous) · S7 Dual Bob · S8 Circle / Diamond · S9 Reset · S10 Mod Vid · S11 Decay Hue / Luma · F12 Mix.

**Algoritmo:** framebuffer de **64×36** celdas de 8 bit más un buffer de hue. Por cuadro: `cell −= decay` y luego `cell += stamp` (saturando) dentro del radio del bob, que sigue una curva de Lissajous. Render: paleta arcoíris de 256 entradas en lookup, gamma `I²` y brillo.

**Receta TD:** Feedback TOP de **64×36** (resolución fija, tag `res_propia`) en RGBA16F: R = intensidad, G = hue. Un GLSL hace decay + stamp. Luego Resolution TOP a la salida con filtro Nearest (o Linear para el look suave), Lookup con Ramp arcoíris y gamma.

#### Colorbars / Colorbars RGB / Passthru / Pong
- Colorbars: EBU 8 barras o SMPTE+PLUGE, al 75/100 %, blue-only y mono.
- Pong: juego con IA.
- No son de interés visual salvo Colorbars para pruebas (el rig ya tiene `setup_test_pantallas.py`).

### 2.4 Biblioteca comunitaria (GitHub) — tabla completa

Formato: **Program** (autor) — qué hace [TOML] — controles clave — **receta TD** [INF salvo que diga SRC].

Códigos de receta: **P** = GLSL de una pasada, local al pixel · **N** = vecindario o desplazamientos (texelFetch) · **L** = recursión por línea (compute por fila/columna, o aproximación) · **F** = Feedback TOP · **G** = generador (no necesita entrada).

**boneoh (8):**
- **RGB/YUV Band Filter**: filtro multimodo por canal entre umbrales Low/High y generador de matte de 8 modos (S8–S10 = bits del modo); Global Blend. — **P** (smoothstep por canal más lógica de bits del matte).
- **RGB/YUV Bit Crush**: crush de bits por canal con round/trunc, dither (YUV) y blend por canal. — **P** (`floor(v*2^b)/2^b`).
- **RGB/YUV Bit Logic**: AND/OR/XOR por canal con máscara y modos LFSR/PRNG (seed Sync/Free). — **P** con `uint`.
- **RGB/YUV Bit Rotator**: rotación de bits por canal (izquierda/derecha) y profundidad lo-fi. — **P** (`(v<<r | v>>(10-r)) & 1023`).

**claytron (1):**
- **Afterglow**: retardo horizontal uniforme con onda (Delay, Shape, Speed), ruido de línea o pixel, croma U/V separado y feedback. — **L/N**.

**jacobroufa (1):**
- **Digital Delay** [SRC header]: strobe de cuadros (retiene 0–127 cuadros), gate por umbral de Y (bipolar), buffer circular de **512 px por canal** con ecos múltiples espaciados Fibonacci (1/8, 2/8, 5/8, 8/8) o exponencial, y retardos Y/U/V independientes. — **N** (ecos horizontales) + Cache TOP o Hold para el strobe.

**homegrownvhs (4):**
- **Glyph**: ASCII por densidad de glifo, máscara con video. — **N** (atlas de glifos + celda).
- **Pigment**: keyer por umbral en Y/U/V/Sat con softness y color de relleno. — **P**.
- **Tetris**: juego. — omitir.
- **Wrinkle** [SRC header, Adam Pflanzer]: **wavefolder continuo** por canal (1×–64×), forma Tri/Sin/Saw/Sqr, fase, simetría (DC antes del pliegue), offset de croma, LPF de la fuente y espacio YUV/RGB/XYZ/Y-only. Parámetros cerrados en vsync. — **P**: `f = fract(v*fold + phase + sym)`, `tri = 1-abs(2f-1)`, `sin = .5-.5cos(TAU f)`, `saw = f`, `sqr = step(.5,f)`. Este es el wavefolder LZX canónico.

**czartroniks (~95; los marcados [SRC] tienen el encabezado leído):**
- **Afterimage** [SRC]: frame store de 256×128 **a 1 bit** en ping-pong; la celda nueva = f(muestra con dither, celda vieja leída desplazada por zoom/drift/spin); persistencia estocástica (la tinta sobrevive con probabilidad P12); paletas de tinta/papel (Game Boy, Phosphor, Amber…). — **F** a 256×128 (`res_propia`) + Bayer/threshold + `hash < persist`; Resolution Nearest a la salida.
- **Aurora**: onda arcoíris viajera (Height, Waves, Speed, Noise, Flow, Spectrum; Swell en F12). — **G**.
- **Bajaweave**: dos osciladores de líneas tejidos en colores complementarios (sway, flow, sombra). — **G**.
- **Benday**: halftone (dot/line/diamond/square) roto por bandas hasheadas que se desplazan, se recolorean o se invierten. — **N**.
- **Bishop**: cabeza wireframe (estilo Max Headroom) con boca y expresión. — **G**/SOP.
- **Blacklodge**: Red Room de Twin Peaks (cortina carmesí y piso chevron en perspectiva). — **G**.
- **Blockcut**: bordes Sobel más bloques hasheados que se desplazan, se congelan o se invierten. — **N**.
- **C64**: re-render a 320×200 con 16 colores, multicolor, dither, borde, "tape loading" y READY. — **N**.
- **Candy Hills**: colinas de caramelo con parallax de 3 capas. — **G**.
- **Cartridge**: cel shading con 8 paletas retro (Game Boy a Pico-8), tinta y bandas Bayer. — **N**.
- **Cascade**: anillos concéntricos que se empujan al mover el centro (moiré). — **G/P**.
- **Cellcam**: pixelado con bordes por escalones de luma; croma held, live o smeared. — **N**.
- **CGA**: re-render CGA (4 colores, 640 mono, color de artefacto compuesto, snow). — **N**.
- **Chantilly**: halftone tipo encaje negro (abanicos, rosetas, festón). — **N**.
- **Clacker**: pared de flip-discs mecánicos con overshoot. — **N + F** (estado del disco).
- **Cleave**: oscuros = bandas térmicas aserradas, claros = estática de TV, contorno negro entre ambos. — **N**.
- **Crush**: mosaico promediado que colapsa hacia una línea, con tearing de pérdida de sync. — **N**.
- **Cubist**: cubo de Rubik que gira sus capas solo. — **G** (3D/SDF).
- **Daedalus**: laberinto continuo en ángulos rectos que redibuja la imagen. — **N**.
- **Damier**: tableros op-art (16 layouts: Classic, Vega, Albers, Truchet, Bullseye…) y 16 paletas (Riley, Vega, Bauhaus, Memphis…). — **G** (muy útil para festival).
- **Dead Channel**: cadena analógica muriendo (dropout, hiss, deriva de croma, desconvergencia, rejilla CRT). — **N**.
- **Drape**: captura una scanline y la "cuelga" como tela (fan/pleat, sway). — **N** (leer una sola fila `y0` y deformar).
- **Dropout**: barras de datamosh retenidas N cuadros bajo una banda de head-switch. — **F** + Cache TOP.
- **DVD Logo**: logo DVD rebotando, cambia de color en cada rebote. — **G**.
- **Edge Lab**: bordes Fine/Chalk con color por brújula/fuente/calor. — **N**.
- **Etchwarp**: bordes sobre una imagen pixelada y deformada con ruido. — **N**.
- **Feedback** [SRC]: loop "cámara al monitor". Guarda el **output del cuadro anterior** en una grilla de luma de 128×64 a 4 bit y croma de 64×32; lectura con transformación afín (zoom, rotate hasta ~84° por generación, drift, espejo, bordes negros o wrap) con **bilineal**; composición en vivo Key/Mix/Add/Lighten; por generación aplica ganancia (0.44–1.0–1.5) con **wave-fold sobre 1** (anillos, no blanco quemado), rotación de hue (+ "bloom" de color desde la luma), crisp ×1.5 y negativo; redondeo estocástico. — **F** (Feedback TOP; para el look exacto, el feedback a 128×64 con filtro Linear).
- **Flutter**: cada banda de luma posterizada se mueve con su propia fase senoidal. — **N**.
- **Foldither**: pliegues espejo/repeat con Bayer y cuantización en espacio fuente o pantalla. — **N**.
- **Fray**: las scanlines se deshilachan a la derecha de cada borde (Dash, Morse, Comet, Sparks…). — **L** (estado por línea).
- **Fringe**: instrumento de moiré con dos texturas y lógica booleana. — **G**.
- **Glitchscape**: paisaje de pixel-sort en vetas verticales de color joya. — **L**.
- **Globeswap**: lente esfera/túnel con Y/U/V leídos de columnas distintas, swaps y pliegue Sabattier. — **N**.
- **Gouache**: posterize con dither más rotación de hue por banda. — **P**.
- **Grist**: grano de película a mezzotinta (octavas de grano hash, poros). — **P**.
- **Gumball**: esferas brillantes en empaque hexagonal con especular móvil. — **N**.
- **Halation**: bloom más halo rojo de halación con ghosts. — **N** (Blur/Bloom TOP).
- **Hallway**: 1–4 paneles de pliegues espejo con lente barril y franjas cromáticas. — **N**.
- **Hatchglass**: caleidoscopio con crosshatch tonal y key luma/sat hacia "grabado". — **N**.
- **Hueflutter**: wobble por bandas de luma de una imagen con hue girado y dither 2×2. — **N**.
- **Hypnos**: anillos op-art (círculo/cuadrado/hex/flor, espiral Vértigo). — **G**.
- **Impasto**: suavizado tipo pincel que respeta bordes, relieve y warp de ruido. — **N** (Kuwahara simplificado).
- **Inferno**: fuego de ruido pixelado en 2 capas y paleta de 32 pasos. — **G/F**.
- **Infrared** [SRC]: keystone/corner-pin (`u = cx + (x−cx)·k_row + shift_row`) más falso color térmico, con 8 paletas de 256 (Thermal, Ironbow, Plasma, Rainbow, Ice, Night Vision, White Hot, X-Ray); isotermas cada 1/8; drift por fila; Heat empuja o cicla. — **N**.
- **Intaglio**: grabado en talla dulce (hatch que sigue la forma, crosshatch en sombras). — **N**.
- **Invaders**: Space Invaders. — **G**.
- **Iris**: túnel de puntos en espiral con capas RGB separadas por distancia. — **G/N**.
- **Lagoon**: filtro submarino (refracción, cáusticas, grade verde-azul). — **N**.
- **Lenscreen**: lente más pantalla halftone con dot-crawl. — **N**.
- **Livewire**: bordes como material (neón, Kirlian, espectral, cel, tinta). — **N**.
- **Matrix Rain**: lluvia digital; la imagen tamaña los glifos. — **G/N**.
- **Mirage**: solarización con desplazamiento por luma; las bandas de contorno controlan el warp. — **N**.
- **Mondrian**: composición De Stijl. — **G/N**.
- **Negspin**: hue giratorio por bandas; un bit-plane de luma o sat voltea el hue. — **P**.
- **Noisetone**: warp de ruido de valor sobre un barrido de curvas de tono. — **N**.
- **Oracle**: un ojo que se abre en un muro de estática. — **G**.
- **Orbifold**: fractal de anillos iterados (8 formas, zoom continuo). — **G**.
- **Oubliette**: roguelike. — omitir.
- **Outliner**: bordes de un lado de una costura y negativo o bit-plane del otro. — **N**.
- **Overlook**: alfombra del Overlook (El Resplandor) en perspectiva. — **G**.
- **Panemix**: paneles split-screen con blend y falso color de 8 paletas. — **N**.
- **Parallax**: la luma es profundidad: lo claro y lo oscuro se corren al "balancear la cámara"; croma con sus propios offsets. — **N**.
- **Pipedream**: red Truchet de tubos 3D brillantes; la luma engorda los tubos. — **G/N**.
- **Pixel Beach**: playa 8-bit con física de olas. — **G**.
- **POLKA**: lunares retro (8 layouts, 8 paletas de los 50). — **G/N**.
- **Porthole**: ojo de buey con lente y ruido, en figura de 8. — **N**.
- **Posterduo**: posterize más duotono con tritono. — **P**.
- **Pressroom**: halftone keyado en mosaico de color con banda de head-switch. — **N**.
- **Prism**: bordes arcoíris. — **N**.
- **Pulp**: imprenta de periódico de 1965 (CMYK rotado, ganancia de punto, misregistro, viñetas). — **N**.
- **Pyre**: fuego simulado (campo de temperatura advectado, turbulencia curl, flotación). — **F** (sim 2D).
- **Quilt**: quilt recursivo de rectángulos con relieve. — **G/N**.
- **Redshift**: la luma es masa; la imagen se curva, gira y sufre corrimiento al rojo/azul alrededor de su brillo. — **N**.
- **Reflector**: caleidoscopio de 2 espejos más bloom. — **N**.
- **Revenant**: redibujo de contornos eléctricos por luma con decay de señal. — **N**.
- **Ribbon**: listones de caramelo (chevron, tartán, cuerdas). — **G**.
- **Ridgeline**: desplazamiento por seno-ruido con bordes Roberts/Sobel entintados. — **N**.
- **Roll the Bones**: la imagen como mesa de dados (pips por luma). — **N**.
- **Rutt Etra** [SRC]: cada N filas se muestrea una fila; su luma se convierte en desplazamiento **hacia abajo** (sag) y brillo, en 8 bancos rotativos; se prueban 8 candidatos por pixel con **hidden-line** (gana el más cercano); trazos conectados con atenuación por extensión vertical (el haz rápido deposita menos luz); roll de la grilla. — **N** (8 lecturas por pixel: `for k<8: src=row_k; yLine = src + disp(lum(src)); if |y−yLine|<thick → hit`). Alternativa con instancing de líneas (SOP/POP) desplazadas por luma.
- **Screenprint**: halftone a cualquier tamaño y ángulo con tinta y modos de blend. — **N**.
- **Shearline**: cada scanline redibuja la de arriba, cizallada; vetas de cometa diagonales. — **L**.
- **Shearposter**: celdas posterizadas rotas por tearing en zigzag. — **N**.
- **Sidewinder** [SRC]: buffer de línea dual. `offset(a) = wave(phase(a))·Amount + wave(3·phase(a))·Ripple`, con `phase(a+1) = phase(a) + freq(a)` y `freq(a) = freq(Period) + (a − H/2)·Twist`. `Y(x) = prev.Y(x+offset)`, `U(x) = prev.U(x + offset·(1+Split))` y `V(x) = prev.V(x + offset·(1−Split))`. Bordes mirror/wrap; Steps cuantiza a 16 px. — **P** (la fase es la suma acumulada de freq, con forma cerrada: `phase(a) = ph0 + a·f0 + Twist·(a² − aH)/2`).
- **Slit Scan** [SRC]: slit-scan *simulado* (sin frame store). Una cámara virtual X(t) con un historial de 256 cuadros; la banda k muestra el video en vivo corrido `X(now) − X(now−d_k)` más una escalera de patrón (ramp, fold, random, wave, zigzag). — **P**. En TD se puede hacer el **slit-scan real** con Cache TOP + Texture 3D TOP: cada banda lee un cuadro distinto.
- **Snowglobe**: celdas pixeladas a través de una lente, con nieve y líneas de tracking. — **N**.
- **Solarcell**: mosaico de color con solarización antes o después. — **N**.
- **Starfield / Warpfield**: campos de estrellas con parallax o radiales (8 paletas, nebulosa). — **G**.
- **Stencil**: mosaico que come la imagen por luma o sat. — **N**.
- **Stratamix**: la luma es profundidad; corrimiento por brillo, mezcla con la imagen quieta y estratos. — **N**.
- **Subsample**: croma retenido en tiras con bleed y dot-crawl. — **N**.
- **Sugarcoat**: mapa color → 16 texturas de dulce. — **N**.
- **Syncbleed**: el croma sangra, se atrasa y hace dot-crawl; las filas colapsan hacia una costura. — **N/L**.
- **Taffy**: el slider barre la imagen y las líneas que toca se estiran desde el centro. — **F** (estado por fila con relax).
- **Tearcut**: dibujo de bordes rasgado por bandas. — **N**.
- **Teletext**: video como glifos ASCII o de bloque de 8×8, con datamosh. — **N**.
- **Tessera**: triángulos que caen girando. — **G**.
- **Titler**: generador de caracteres de los 80/90 con crawl. — **Text TOP**.
- **Tonecurve**: 8 curvas de tono con inset ondulante. — **P/N**.
- **Trapquant**: keystone trapezoidal más posterize con dither. — **N**.
- **Tremor**: warp de ruido, cizalla sawtooth de scanlines y paleta de dos tonos. — **N**.
- **Triangulator**: pixelado triangular. — **N**.
- **Vhold**: barra de V-hold rodando, efecto jello y filas que se aprietan. — **N**.
- **Vhsmix**: imagen posterizada sobre la original con banda de head-switch. — **N**.
- **VideoSky**: line-screen de cobre: las reglas engordan en las sombras. — **N**.
- **Vitrail**: tira espejada en caleidoscopio, posterizada a "vidrio" con bloom. — **N**.
- **Ziffern**: muro de dígitos 1–9 cambiantes (Kraftwerk). — **G**.

---

## 3. Conceptos de síntesis LZX y su traducción a GLSL / TD

| Concepto LZX | Qué es | GLSL / TD |
|---|---|---|
| **Señal 0–1 V** | 0 V = negro, 1 V = blanco; bipolar ±1 V para modulación; umbral lógico 0.5 V [DOC standards] | Floats 0–1 directos. Lógica: `step(0.5,x)`. Bipolar: `x*2-1` |
| **Rampas H/V** | Rampa horizontal = la x normalizada que se repite cada línea; vertical = la y | `vUV.st`; Ramp TOP. Multiplicando y con `fract` se obtienen "osciladores de video" (`fract(x*f)`) |
| **Oscilador / DDS / acumulador** | Fase que suma un incremento por pixel, línea o cuadro; las fronteras aliasan | `fract(phase0 + inc*n)`, con n = x, línea o `absTime.frame`. Speed CHOP para acumular por cuadro |
| **Line-rate vs pixel-rate** | Muchas cosas cambian por línea (Elastica, Scramble, operadores por scanline) | Usar `floor(gl_FragCoord.y)` como argumento. Textura de modulación 1×H (CHOP to TOP) |
| **Proc amp** | `(x−.5)·c + .5 + b` | Función `procamp`; Level TOP |
| **Keyer / threshold** | `Y < thr` → negro (con U=V=.5); soft key con rango | `smoothstep(thr-s,thr+s,Y)`; Chroma Key / Threshold TOP |
| **Wavefolder / doblador** | `|2x−1|` dobla la frecuencia; folds múltiples = Corollas y Wrinkle | `abs(2.*x-1.)` en cascada, o `1-abs(2*fract(x*k)-1)` |
| **Colorizer** | Mapea luma a color (paleta o rotación de hue) | Lookup TOP + Ramp TOP; rotación UV (Pinwheel) |
| **Rotación de hue** | Rotación 2D en el plano UV | `mat2(cos,-sin,sin,cos)*(uv-.5)+.5` |
| **Posterize / cuantización** | Truncar LSBs o cuantizar | `floor(x*n)/n`; `uint & mask`; XOR = glitch |
| **Dither** | Bayer 2/4/8, LFSR o error diffusion | `bayer()` / `hash()`; la difusión fiel necesita compute |
| **Sample & hold / decimación** | Mantiene el valor hasta un pulso del NCO | `floor(x/size)*size` + texelFetch; Resolution TOP Nearest |
| **Buffer de línea / delay horizontal** | Desplazar la línea; ecos horizontales | texelFetch con offset en x; ecos = suma ponderada de taps |
| **Feedback** | En Videomancer: por línea (Howler) o en grillas minúsculas (Feedback 128×64, Afterimage 256×128 1 bit, Shadebob 64×36) | Feedback TOP. Para fidelidad: forzar la resolución del feedback (tag `res_propia`) o recursión por fila en compute |
| **Frame buffer** | NO existe en el hardware | Cache TOP / Texture 3D para slit-scan y strobe reales: aquí TD supera al hardware |
| **Sync / blanking** | Estados recursivos que se resetean en blanking (Teletect) | Resetear por fila o por cuadro en el compute |
| **LFSR** | Ruido pseudoaleatorio determinista con semilla | `hash(vec3(x,line,frame+seed))`; para que la semilla se repita, usar `seed` fijo en vez de frame |
| **Wet/dry (interpolator)** | `a + (b−a)·t` | `mix()`; Cross TOP |
| **Bit ops** | Bit reverse, rotate, XOR, AND (Bitcullis, Pinwheel, boneoh) | GLSL `uint`, `bitfieldReverse`, `<<`, `>>`, `^`, `&` |
| **Edge / HPF** | `variable_filter_s` IIR horizontal; restas de vecinos | `Y - IIR` (kernel exponencial a la izquierda); Edge TOP; Sobel en GLSL |
| **IIR horizontal fiel** | `lp += (x − lp)·α` a lo largo de la línea | Compute por fila; aproximación con kernel exponencial truncado de 8–16 taps |
| **Operadores de modulación** | LFO, Random, Turing, Logistic, Euclidean, Perlin… | CHOPs (ver tabla en la §1.3) exportados a uniforms; Lag = Time |

**Detalles de color:** las paletas oficiales se escriben en YUV de 10 bit. Para usarlas en TD: `rgb = yuv2rgb(vec3(Y,U,V)/1023.)`. Las paletas comunitarias suelen guardarse con U/V intercambiados (Afterimage, Infrared: "stored U/V-swapped"); no copiar valores crudos sin revisar.

---

## 4. Receta general para montar un program en el rig

1. **Contenedor:** `baseN` de `/project2`; entrada de video (cámara o el visual anterior, según si es FX o visual) → **GLSL TOP** (pixel shader; compute si es recursión por línea o columna) → `out`.
2. **Uniforms:** `uP` (vec4 + vec2) = P1–P6 · `uF12` · `uS` (ivec) · `uTime`/`uFrame` · `uRes`. Las fases DDS por cuadro van en un **Speed CHOP** (o LFO CHOP) y entran como uniform; nunca `uTime*rate` si la velocidad es modulable, porque salta.
3. **Resolución:** seguir `show → Resolucion`. Excepciones fieles con tamaño propio (tag `res_propia`): Shadebob 64×36, Afterimage 256×128, Feedback 128×64 (store).
4. **Feedback:** Feedback TOP → GLSL (in1 = feedback) → Null; el Feedback TOP apunta al Null. Formato 16F para decays lentos. Reset con el botón de la UI (el rig encuentra los Feedback solo).
5. **Por scanline:** CHOP de audio → Resample a `res_h` → CHOP to TOP (1×H) → in[1] del GLSL.
6. **Audio:** `master_audio` (mono) → Energy → CHOP Export a la uniform del parámetro "Space" del program.
7. **Paletas:** Ramp TOP (o Table DAT de 16 keys) → Lookup TOP, o array const en el GLSL. Recordar la regla del rig: **en shaders de escena el color sale de la paleta, nunca de hue o RGB**. Para programs de color (Pinwheel, Corollas, Isotherm) usar la paleta del show como LUT de destino.

**Programs con mejor relación costo/efecto para festival** [INF, criterio mío]:
- **Corollas** (colorizer armónico): pétalos LZX puros sobre rampas o cámara.
- **Elastica + Delirium** (Scanimate).
- **Sabattier** (solarización + Mackie).
- **Howler** (versión compute fiel: muy distinta al feedback 2D estándar).
- **Moire / Damier / Hypnos** (op-art generativo).
- **Rutt Etra**.
- **Isotherm / Infrared** (falso color térmico).
- **Pinwheel** (hue por luma).
- **Mycelium** (reacción-difusión).
- **Teletect PixSort** (pixel sort en streaming, fácil en compute).

---

## 5. Fuentes

**Primarias leídas:**
- Repo SDK oficial: https://github.com/lzxindustries/videomancer-sdk. Leídos: `README.md`, `docs/program-development-guide.md`, `docs/abi-format.md`, `docs/toml-config-guide.md`, `docs/program-categories.md`, `CHANGELOG.md`, `fpga/hardware/rev_b/config/hardware.toml`, `fpga/hardware/rev_b/rtl/hardware_top.vhd` (puertos), `fpga/common/rtl/dsp/proc_amp.vhd`, `variable_filter_s.vhd` (encabezados), `programs/howler/howler.vhd` (completo en lo relevante), `programs/sabattier/sabattier.vhd` (núcleo), `programs/stic/stic.vhd` (paleta) y los encabezados de `perlin.vhd`, `mycelium.vhd`, `kintsugi.vhd` y `yuv_amplifier.vhd`, más todos los `.toml`.
- Repo comunitario: https://github.com/lzxindustries/videomancer-community-programs. Leídos: los 127 `.toml` (nombres, descripciones y controles) y los encabezados VHDL de czartroniks/feedback, afterimage, ruttetra, slitscan, sidewinder, infrared, homegrownvhs/wrinkle y jacobroufa/digital_delay.
- Firmware (solo binarios .uf2, no leídos): https://github.com/lzxindustries/videomancer-firmware
- Producto: https://lzxindustries.net/products/videomancer
- Docs: https://lzxindustries.net/docs/instruments/videomancer
  - Specs: https://lzxindustries.net/docs/instruments/videomancer/specs
  - Manual de usuario: https://lzxindustries.net/docs/instruments/videomancer/manual/user-manual
  - Operadores de modulación: https://lzxindustries.net/docs/instruments/videomancer/manual/modulation-operators
  - Índice de programs: https://lzxindustries.net/docs/instruments/videomancer/manual/programs
  - Páginas de program leídas: /elastica, /glorious, /isotherm, /scramble, /stipple, /lumarian, /bitcullis, /corollas, /delirium, /faultplane, /fauxtress, /pinwheel, /yuv_phaser, /teletect_pixsort, /teletect_rambend, /teletect_mosaic, /teletect_dither, /teletect_enhancer, /teletect_finisher, /moire, /shadebob, /howler (todas bajo https://lzxindustries.net/docs/instruments/videomancer/).
  - Estándares LZX (0–1 V, umbral 0.5 V, 100 kΩ): https://lzxindustries.net/docs/guides/standards
- Prensa: CDM, https://cdm.link/videomancer/ (06-11-2025; precio, formatos, la compara con Milkymist; no nombra programs).

**No consultado o no encontrado:**
- Perfect Circuit, Sweetwater, YouTube, Reddit r/videosynthesis y el foro LZX (https://community.lzxindustries.net/). No los revisé: con las fuentes primarias bastó.
- **VHDL** de los programs de fábrica que no están en el SDK (Elastica, Glorious, Isotherm, Scramble, Stipple, Lumarian, Corollas, Delirium, Faultplane, Fauxtress, Pinwheel, Bitcullis, YUV Phaser, Moire, Shadebob, Teletect ×6): no está público en esos dos repos. Su algoritmo aquí viene de las páginas de manual [DOC].
- Las páginas de manual de Corollas/Scramble avisan que fueron escritas "con asistencia de IA" y tienen inconsistencias menores (señaladas en cada sección).

**Discrepancias a tener en cuenta:**
- La página de Howler dice "BRAM stores the previous frame". El código (Howler.vhd) muestra **un buffer de línea de 2048 px** por canal. Manda el código.
- Bitcullis: el manual se contradice en el orden de la decimación V y H.
- YUV Phaser: rango de fase 0–1023 contra un retardo de 0–2047.
- Pinwheel: Colorize "vector fijo" contra "gris neutro".
