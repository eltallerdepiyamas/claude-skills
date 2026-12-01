# Mainbow (Chroma Cauldron / Russell Kramer) — investigacion tecnica para recrearlo en TouchDesigner

Fecha: 2026-11-18. Fuente primaria leida: `OwnersManual.pdf` del repo github.com/RussellKramer/Mainbow (21 paginas, manual de la v1, con **esquematicos completos**). El repo NO tiene firmware ni codigo: su unico archivo es ese PDF (repo creado 2021-05-14). La v2 no tiene manual accesible (ver seccion 4).

Convencion de marcas en este documento:
- **[M]** = leido textual en el manual (paginas de texto).
- **[E]** = leido en el esquematico del manual (valores y conexiones vistos en la imagen).
- **[I]** = interpretacion mia del esquematico/comportamiento (circuito plausible, no confirmado por el autor).
- **[NV]** = no verificado / fuente secundaria (listing de tienda, foro, buscador).

---

## 1. Que es y arquitectura

**Que es.** Modulo Eurorack de sintesis de video **analogico** (el panel dice "MAINBOW ANALOG VIDEO SYNTH"), kit DIY con solo componentes thru-hole. v1: 3U x 48HP (128.5 x 243.84 mm) [M]. Senal LZX 0–1 V en todo el patchbay [M]. Splitters (doble jack) en todas las entradas [M].

**No es un MCU generando la imagen.** La imagen se forma en el dominio analogico, en tiempo real sobre la linea de barrido (como LZX clasico). El unico digital es un **PIC16F15344** [E] que hace de "sincronizador": genera/recupera sync, las rampas de reset X/Y, la subportadora de color y el filtro de audio. No hay FPGA ni framebuffer -> no hay memoria de imagen (salvo lo que el PIC guarde de audio).

Bloques (diagrama de bloques del manual, p.1 / imagen de arquitectura) [M][E]:
```
MUSIC -> AUDIO VISUALIZING FILTERS (PIC) ----> jack 0-1V
VIDEO IN (NTSC/PAL) -> INPUT VIDEO LUMINANCE (blur) -> jack 0-1V
                    -> SYNCHRONIZER (SYNC + SUBCARRIER)  <- "INTERNAL NTSC/PAL GENERATOR: se activa si no hay video de entrada"
                         |-> X/Y SYNCHRONIZATION -> FG1..FG4
FG1..FG4 (cada uno con salida 0-1V y salida "monochrome video encoder" RCA)
HUE / SAT / LUMA wavefolders -> COLOUR VIDEO ENCODER -> VIDEO MIXER <- ALPHA wavefolder, <- video externo
VIDEO MIXER -> VIDEO OUTPUT (compuesto)
```

### Hardware (lista de componentes y esquematico) [M][E]
- PIC16F15344 (1), NE555P (4 = uno por FG), TL974IN (11, cuadruple op-amp rail-to-rail), CD74HC4050 (2 = 12 buffers = 3 por wavefolder x 4), CD74HC123 (2 = 4 monoestables, codificador de hue), J113 JFET (6), 2N3904 (9), 2N3906 (9).
- Alimentacion: solo **+5 V y −12 V** del bus: LM1117 -> +3.3 V; LM7905 -> −5 V; referencia +2.25 V con op-amp. "Todos los op-amps a +3.3 V / −5 V" [E]. (Coincide con la v2 en ModularGrid: 0 mA +12 V.)
- Cristal: **NTSC 3.579 MHz; PAL 17.734 MHz** (= 4 x 4.43361875) en el PIC, con trimmer "HUE TUNING" en serie (VCXO manual) [E].
- PAL: placa de expansion "PAL phase alternator" (CD4051 + TL974) y hex distinto del PIC [M][E].

### Generacion de la senal de video [E][I]
- Salida compuesta: nodo de luma (LUMA wavefolder via 470 Ω) + croma (subportadora cuadrada acoplada por 220 pF) -> mezclador de alpha con 2 JFET J113 -> buffer TL974 con 330 Ω/75 Ω y 100 µF -> RCA "COLOUR VIDEO OUT".
- SYNC+BLANK sale del pin A2 del PIC por un buffer TL974; tambien se suma (por diodo) a las salidas "monochrome video preview" de cada FG.
- X-SYNC (pin C1) y Y-SYNC (pin A1) del PIC -> comparadores TL974 -> resets de los FG.
- Video externo: RCA con 75 Ω, 200 nF, buffer TL974 -> pin C3 del PIC (separacion de sync / burst) [E]; el PIC engancha la fase del cristal ("genlock") al burst; en v1 a veces requiere ajustar el trimmer [M].
- **Resolucion:** analogica = continua en horizontal (el limite es el ancho de banda de los TL974 / 74HC); vertical = lineas del estandar (NTSC 525/60i, PAL 625/50i). **[NV]** si el PIC genera entrelazado real o 240p "progresivo de consola"; el modo de audio "interlaced amplitude graph" sugiere que distingue campos.
- Tiempos utiles para recrear (estandar, no del manual): NTSC linea 63.556 µs, activa ~52.6 µs, ~240 lineas activas por campo, 227.5 ciclos de subportadora por linea (fase de subportadora se invierte cada linea -> "dot crawl"). PAL 64 µs, ~288 lineas activas/campo.

### Panel (leido de la imagen del panel v1) [E]
Columnas FG1–FG4 (identicas, de arriba a abajo):
| Control | Tipo | Funcion |
|---|---|---|
| Selector de forma de onda | 1P7T deslizable | 7 formas (ver 2) |
| TV -> | RCA | video monocromo NTSC/PAL de ese FG (preview) |
| AMP | perilla B10k | amplitud de salida |
| FREQ | perilla B10k | frecuencia |
| OUT -> | 3.5 mm | salida 0–1 V |
| MIX | 2 jacks (splitter) | mezcla otra senal 50 % |
| AM | 2 jacks | multiplica la amplitud |
| FM | 2 jacks | multiplica la frecuencia |
| PM | 2 jacks | desplaza la fase (solo modos X, Y) |
| X / Y / S / LFO | switch 2P4T | modo de oscilacion |

Seccion encoder / mezclador:
| Control | Funcion |
|---|---|
| VIDEO IN (RCA) + BLUR (perilla) + jack luma 0–1 V + LED de power | entrada externa, blur, salida de luma blureada |
| HUE SHIFT (perilla) + boton "+180" | angulo de inicio del circulo de hue; tope CW = **B/W** (monocromo); tope CCW = glitches de color [M]; boton = 180° (switch Q/Q̄) [E] |
| HUE LIMIT | comprime el rango de hues [M] |
| GLITCH (A — OFF — B) | centro = apagado; a cada lado, glitches distintos [M] |
| HUE, LUMA, SAT, ALPHA | cada uno: 2 jacks de entrada (splitter), perilla FOLD, boton hard/soft (arriba = soft, abajo = hard), indicadores ~ / ⊓ [M][E] |
| LED junto a LUMA | brilla tenue con color solido [M] |
| ALPHA TUNING (trimmer de panel) | simetria del crossfade externo/sintetico [M] |
| HUE TUNING (trimmer de panel) | afinacion del genlock de subportadora [M] |
| Audio: IN (jack nivel audifonos), AMP (B200k), SCROLL (B10k), FILTER 0-1-2-3 (2P4T), LED overload, jack filtrado, jack sin filtrar | ver 3.4 |
| RCA grande | salida de video color |

Cuenta de controles del BOM (coincide): 16 pots B10k (4x FREQ, 4x AMP, 4x FOLD, HUE SHIFT, HUE LIMIT, BLUR, SCROLL) + 2 pots B200k (audio AMP, GLITCH) = 18 perillas; 5 switches 2P4T (4 modos + filtro audio); 5 pulsadores 2P2T (4 hard/soft + 180°); 4 selectores 1P7T; 6 RCA; 48 jacks 3.5 mm [M][E].

---

## 2. Los 4 generadores de funcion

### Nucleo [E][I]
Oscilador de rampa por carga de capacitor con fuente de corriente:
- Fuente de corriente PNP 2N3906; corriente = f(perilla FREQ B10k + 1 kΩ en serie, + entrada FM via 330 Ω/3 kΩ a −5 V) -> la FM **multiplica** la frecuencia (confirma el manual: "Multiplies output frequency") [M][E].
- Capacitor de tiempo seleccionado por el switch de modo: **1 nF fijo**; Y y S agregan **200 nF**; LFO agrega **100 µF** [E].
- Un **NE555** con TRIG/THRES/DISCH unidos al capacitor lo descarga al llegar al umbral -> diente de sierra libre; su salida (pulso de descarga) es la forma "Pulse" [E][I].
- **Sync/reset:** el segundo polo del switch de modo manda X-SYNC (modo X) o Y-SYNC (modo Y) a la compuerta de un **J113**, cuyo otro extremo esta en el jack **PM**. En cada pulso de sync el JFET conduce y **carga el capacitor al voltaje de PM** -> la rampa arranca en cada linea (X) o cuadro (Y) desde un nivel = PM. Por eso PM "solo esta activo en X,Y" [M][E][I].
  - Consecuencia clave para recrear: **PM se muestrea al inicio de la linea (X) o del cuadro (Y)**, no por pixel. Un PM que varia en Y aplicado a un FG en modo X = cada linea desplazada (cizalla, curvas, circulos). Un PM que varia en X no tiene efecto en modo X [I].
- S (scroll) = mismo capacitor que Y pero sin reset -> corre libre cerca de la frecuencia de cuadro, las barras se desplazan verticalmente [M][E][I].
- LFO = capacitor grande, sin reset -> oscilacion lenta [M][E].

### Frecuencias (estimadas del esquematico, [I])
- Manual: en X, "FREQ a tope CCW = una oscilacion por linea" [M] (procedimiento de alpha tuning). Sube en sentido horario.
- Rango del pot: 1 kΩ + 0..10 kΩ en la fuente de corriente -> relacion ~11:1. Estimado: **X ≈ 1 – 11 ciclos/linea**; Y/S ≈ x/201 -> ~**1 – 11 ciclos/cuadro** (escala ~60–80 Hz min); LFO ≈ x/100 000 -> **~0.16 – 1.7 Hz**. Con FM el rango se extiende. [I, no medido]
- Salida acoplada en AC (100 µF + divisor 10 k/470 Ω + 51 k a 3.3 V) -> en LFO muy lento (<~0.2 Hz) la senal se "centra" (paso alto, τ ≈ 1 s) [E][I].

### Formas de onda (7) [M]
Orden del manual: Pulse, Heartbeat, +Ramp, Triangle, Sin, −Ramp, Log. Del esquematico [E][I]:
- **+Ramp** = voltaje del capacitor bufferado (TL974). **−Ramp** = inversion (TL974 con +0.5 V de referencia).
- **Triangle** = derivada de la rampa con 2N3904 + diodos (rectificacion de onda completa de la rampa) [I].
- **Sin** = triangulo redondeado por red de diodo + JFET ("red transistor") + 470 Ω/2 kΩ [I].
- **Log** = triangulo comprimido por la misma red (arco "∩") [I].
- **Heartbeat** = forma con escalon + rampa (simbolo "_/¯\_ con salto") hecha con el colector del 2N3904 — forma exacta **[NV]**.
- **Pulse** = salida del 555 (via 51 kΩ): **pulso angosto de ancho fijo en tiempo** (el tiempo de descarga), no de ancho proporcional al periodo -> en X da lineas verticales finas [I].

### Cadena de salida [E]
forma -> AC 100 µF -> buffer -> **AM** (2N3904 como resistencia variable a tierra; el jack AM sin cable queda en "abierto" = amplitud completa) -> **AMP** (pot) -> suma pasiva 51 k / 51 k con **MIX** -> buffer -> OUT 0–1 V y, via 2N3906 + 75 Ω + 100 µF + diodo de SYNC+BLANK, a la RCA "TV" monocroma.
- MIX: "mezcla 50 %" [M] -> `out = 0.5*(A*w + mix)` si hay cable; sin cable `out = A*w` (la resistencia queda flotando) [I].

---

## 3. Encoder con wavefolding, espacio HSL + alpha

### 3.1 Wavefolder (x4: H, S, L, A) [M][E][I]
Manual: "puede llevar el canal de 0 % a 100 % hasta **ocho veces** mientras el control va de 0 a 1 V"; la perilla FOLD controla el numero de pliegues y **fija el valor constante si no hay cable**; hard/soft cambia de gradiente continuo a **dos valores discretos** [M].

Circuito [E]: entrada -> TL974 no inversor ganancia **4** (1 k / 3 k) -> pot FOLD (atenuador) -> **3 etapas identicas**, cada una = un buffer CD74HC4050 (comparador a ~Vdd/2 = 1.65 V, alimentado a 3.3 V) + TL974 con resistencias 1 k / 1 k. Switch hard/soft elige entre la salida del ultimo HC4050 (bit) y la del ultimo op-amp (residuo) -> "TO VIDEO ENCODER".

Es una **cadena de residuo tipo ADC de 3 bits (mapa de duplicacion)**, no un plegado triangular [I]. Con `u = 4·fold·Vin / 3.3` normalizado a [0,1):
```
etapa i:  b_i = (r_{i-1} >= 0.5)        r_i = 2*r_{i-1} - b_i        (r_0 = u)
soft  = r_3 = fract(8u)                 -> diente de sierra, 8 envolturas en el rango completo
hard  = b_3 = floor(8u) mod 2           -> franjas binarias
u >= 1: satura al riel (blanco/valor maximo)
```
Con FOLD al maximo y 1 V de entrada, u ≈ 1.21 -> ~8–9 envolturas, coherente con "hasta ocho veces" [I]. Visualmente: cada envoltura es un **corte duro** (sierra), suavizado en horizontal por el ancho de banda de los TL974/74HC (unos pocos pixeles) -> en GLSL conviene un `smoothstep` de 1–3 px en el salto.

### 3.2 Encoder de color [E][I]
- **Luma**: wavefolder L -> 470 Ω -> nodo de video (DC).
- **Saturacion**: wavefolder S -> 2 kΩ -> base de un 2N3906 que controla la **amplitud** de la subportadora -> 220 pF -> nodo de luma. Saturacion = amplitud de croma [E].
- **Hue = fase de la subportadora, hecha con retardos de monoestables**:
  1. El PIC (pin B6) saca la subportadora **cuadrada** enganchada al cristal.
  2. 74HC123 #1 disparado por la subportadora; su temporizacion RC la modula el voltaje del wavefolder HUE (pasando por HUE LIMIT, B10k usado como reostato/escala) -> **retardo proporcional al hue**.
  3. 74HC123 #2: otro retardo con HUE SHIFT (B10k + 15 pF) -> desfase fijo; GLITCH (B200k) realimenta entre Q̄ y la entrada A de esa mitad.
  4. Mitad final con 5.1 kΩ + 15 pF -> pulso de ancho fijo; Q o Q̄ elegidos por el boton **180°**.
  - Por lo tanto: `φ = 2π · (t_hue + t_shift) / T_sc`. La croma es un **tren de pulsos rectangular** (no seno): el televisor lo filtra pasabanda; hay armonicos -> parte del "brillo" del Mainbow.
  - HUE LIMIT reduce el rango de retardo -> rango de hues (p.ej. rosa a azul) [M].
  - HUE SHIFT a tope CW = monocromo [M]: el retardo supera lo que el monoestable puede redisparar a 3.58 MHz y deja de salir croma [I]. Tope CCW = "puede producir glitches de color" [M].
  - GLITCH: "reemplaza algunos hues con lineas glitchy y arcoiris"; giros CW y CCW dan glitches distintos; centrado = apagado [M]. Mecanismo [I]: la realimentacion hace que, para ciertos retardos (ciertos hues), el monoestable redispare o pierda ciclos -> la fase deja de estar enganchada -> arcoiris horizontales y lineas.
- **Genlock fallando = arcoiris horizontales**; el numero de franjas baja al acercarse a la afinacion correcta [M]. Modelo exacto: error de frecuencia Δf entre la subportadora y el burst -> la fase deriva a lo largo de la linea: `φ_err(x) = 2π·Δf·t(x)`; numero de franjas por linea = Δf·T_linea. Es la receta del glitch "arcoiris".
- **PAL** [E]: la placa PAL usa un CD4051 que alterna linea a linea entre el voltaje de hue directo (Y1) y una version invertida/desplazada (Y0, TL974 inversor 2 k/2 k con offset 2.2 k/1 k desde 3.3 V); el PIC da la conmutacion por linea (pin C7 via puentes A/B). = alternancia de fase V de PAL.

**Espacio de color real:** el manual lo presenta como HSL ("HSL simplifica patrones vibrantes", diagrama de cono hue/sat/luma) [M], pero electricamente es **compuesto: Y + C·rect(2π f_sc t + φ)**, y el TV decodifica a YUV/YIQ. Recrearlo en **YUV** (luma independiente, `U = s·cos φ`, `V = s·sin φ`, clip en RGB) es mas fiel que una conversion HSL->RGB [I].

### 3.3 Alpha [M][E]
- "Alpha permite keyear y mezclar con video externo. Sin video externo hace **fundido a negro**" [M].
- "El canal alpha desvanece el externo mientras aparece el sintetizado; los fundidos deben ser simetricos; si el externo sale mas rapido que entra el sintetico, parte de la transicion queda oscura" [M].
- Circuito [E]: wavefolder ALPHA -> 1 k -> nodo con 5.1 k/2.4 k a −5 V y pot ALPHA TUNING -> dos TL974 -> compuertas de **dos J113** como resistencias controladas por voltaje complementarias (crossfader). El PIC (pin C0, por diodo) y un 2N3904 fuerzan el nodo durante blanking [E][I].
- Modelo: `out = ext·w_e(a) + synth·w_s(a)`, con `w_e + w_s ≈ 1` si esta bien afinado; desafinado = hueco oscuro a media transicion (ver imagenes "good / too CW / too CCW" del manual, p.20).
- Ejemplo del manual (p.4): luma externa al LUMA, SAT = 0 -> plegado de luma del video en soft (sierra multiple, "metal liquido" con blur) y hard (posterizado binario).

### 3.4 Entrada de video y audio
**Blur** [M][E]: luma externa -> RC con pot B10k + **1 nF** -> buffer -> jack 0–1 V "blurred luminance". Es un **pasa bajos de un polo a lo largo de la linea** (solo horizontal, asimetrico: estela hacia la derecha). Con 10 kΩ, τ = 10 µs ≈ 19 % de la linea activa -> smear fuerte. Util para quitar ruido/pixelado y, con wavefolding, efecto "metal liquido" [M].

**Audio** [M][E]:
- Entrada nivel audifonos (no 0–1 V), AC 100 µF, bias +2.25 V, TL974 con ganancia por pot AMP (B200k) -> jack "AMPLIFIED AUDIO" (copia amplificada con offset DC) y -> ADC del PIC (pin B4). LED overload (pin A5) si satura.
- SCROLL (pin B5, ADC) = velocidad a la que las ondas de amplitud suben/bajan por la pantalla; en modo 1 = tiempo de decaimiento.
- FILTER (pin C5, escalera resistiva leida por ADC): **0** grafica de amplitud entrelazada; **1** detector de beat simple (SCROLL = decay); **2** grafica de amplitud con scroll; **3** grafica de amplitud centrada [M].
- Salida filtrada: PWM del PIC (pin C2) -> RC **20 kΩ · 100 nF** (fc ≈ 80 Hz, τ = 2 ms ≈ 31 lineas) -> buffer -> jack 0–1 V [E]. => la senal filtrada varia lento respecto a la linea: produce **bandas horizontales** (una "historia" de la envolvente por lineas) [I].
- Proposito declarado: "audio sin filtrar en un video synth es un desastre parpadeante; Mainbow convierte la musica en ondas de amplitud que se desplazan" [M].
- El firmware **no esta publicado** -> el algoritmo exacto de envolvente, la deteccion de beat y que hace "interlaced" son **[NV]**. Modelo razonable [I]: el PIC calcula la envolvente y la reproduce como una historia indexada por linea que se desplaza a velocidad SCROLL (modo 2), espejada desde el centro (modo 3), con lineas/campos alternos (modo 0), o un impulso por beat con decaimiento constante en todo el cuadro (modo 1).
- Patches del manual [M]: "Circle" (FGs X y Y combinados), "Music amplitude graph overlay" y "Recolourizer / abstract pattern recolourizer overlay" (p.9–10). Truco central [I]: audio filtrado -> PM de un FG en modo X => cada linea desplazada por la historia de amplitud = onda tipo osciloscopio que sube por la pantalla.

### 3.5 Hermano: Wave Comber (Chroma Cauldron)
Filtro de audio para video: comb que solo deja pasar frecuencias **armonicas de la frecuencia de cuadro** (imagen estable) + filtro de "ondas de amplitud" con scroll; 22 HP en v2 [NV, ModularGrid]. Util como idea: un comb sincronizado al frame rate da patrones estables en vez de parpadeo.

---

## 4. v1 vs Mainbow2

| | v1 | Mainbow 2 |
|---|---|---|
| Ancho | 48 HP (128.5 x 243.84 mm) [M] | 52 HP, 18 mm de profundidad [NV ModularGrid] |
| Consumo | no listado; esquematico: solo +5 V y −12 V [E] | 0 mA +12 V, 200 mA −12 V, 240 mA +5 V [NV ModularGrid] |
| Venta | solo kit DIY, descontinuado, ~$181 [NV ModularGrid] | armado o DIY, $220 [NV ModularGrid] |
| PAL | placa de expansion + cristal 17.734 MHz + hex distinto [M] | NTSC y PAL en todas las unidades [NV listing] |
| Genlock | manual, trimmer HUE TUNING [M] | "genlock automatico, mayor estabilidad de video" [NV listing] |
| Otros | trimmers de alpha/hue en panel | panel de aluminio, panel mas grande, mejores perillas, **menu de opciones** [NV listing] |
| Manual | GitHub OwnersManual.pdf (leido) | chromacauldron.com/MainbowManual2.pdf (~80 MB, segun foro), MainbowManual3/4.pdf — **no accesibles** (el sitio responde con verificacion anti-bot) |

El concepto (4 FG + encoder HSLA con wavefolding + audio + glitch) es el mismo en ambos; la descripcion de ModularGrid es identica. Lo que cambia en el circuito interno de la v2 es **[NV]**.

---

## 5. Receta de recreacion en TouchDesigner

### 5.1 Arquitectura de red (5 piezas)
```
[audio]  audiodevin / master_audio -> analyze (RMS) -> lag -> trail (H muestras) -> choptoTOP 1xH  = mb_audio (R = historia 0-1)
[ext]    videodevin / moviefilein -> GLSL "blur horizontal IIR" -> mb_ext_luma (R = luma blureada)
[fg]     GLSL TOP mb_fg  (RGBA32F; R,G,B,A = FG1..FG4)   in0 = mb_ext_luma, in1 = mb_audio, in2 = feedback de mb_fg
[enc]    GLSL TOP mb_enc (RGB)                            in0 = mb_fg, in1 = video externo, in2 = mb_ext_luma, in3 = mb_audio
[opc]    GLSL mb_composite: codificar/decodificar NTSC para artefactos reales (dot crawl, arcoiris de croma)
```
Resolucion recomendada: 720x480 (o **754x480 = 4·f_sc**, una muestra por cuarto de ciclo de subportadora si se usa la emulacion compuesta). Para look de campo: render 720x240 y duplicar lineas.

### 5.2 Que requiere feedback / pasadas secuenciales
- **Historia de audio** (modos 0, 2, 3): estado entre cuadros -> Trail CHOP (o Feedback TOP 1xH que se desplaza `SCROLL` filas por cuadro).
- **Beat (modo 1)**: estado de decaimiento -> Lag/Filter CHOP o Feedback.
- **Patches ciclicos** (FG4 -> FM de FG1, etc.): leer las salidas del cuadro anterior via Feedback TOP (in2 de mb_fg). Patches acíclicos (FG menor -> FG mayor) se pueden evaluar en la misma pasada.
- **FM variando en X**: la rampa es la **integral** de la frecuencia -> suma prefija por linea (loop de N muestras dentro del shader, o compute). Si la FM solo varia en Y, forma cerrada exacta.
- **Blur**: IIR horizontal (sin feedback temporal, pero secuencial por linea -> loop de K taps exponenciales).
- **PM**: no requiere feedback: se evalua la fuente en x = 0 de la misma linea (X) o en la linea superior (Y).

### 5.3 GLSL de referencia — mb_fg (4 generadores)
```glsl
// mb_fg.frag — GLSL TOP, RGBA 32-bit float. Salida: R,G,B,A = FG1..FG4 (0-1, "LZX").
// in0 = luma externa blureada, in1 = historia de audio (1xH), in2 = feedback de este TOP.
uniform vec4 uFreq;    // X/Y: ciclos por linea/cuadro (1 = FREQ a tope CCW). S/LFO: Hz
uniform vec4 uAmp;     // AMP 0-1
uniform vec4 uMode;    // 0 X, 1 Y, 2 S, 3 LFO
uniform vec4 uWave;    // 0 pulse,1 heartbeat,2 +ramp,3 tri,4 sin,5 -ramp,6 log
uniform vec4 uSrcFM;   // fuente por FG: 0 vacio, 1-4 FG (cuadro anterior), 5 luma ext, 6 audio
uniform vec4 uSrcAM;
uniform vec4 uSrcPM;
uniform vec4 uSrcMIX;
uniform vec4 uFmDepth; // 0 = FM sin efecto; 1 = fm de 0..2x  (escala NO verificada)
uniform vec2 uRaster;  // x = lineas activas (240 NTSC / 288 PAL), y = fps de cuadro (29.97 / 25)
uniform float uTime;   // absTime.seconds
uniform float uPulseW; // ancho del pulso 555 como fraccion de linea (~0.01)

out vec4 fragColor;
const float TAU = 6.28318530718;

float srcVal(int s, vec2 uv) {             // -1 = jack sin cable
    if (s <= 0) return -1.0;
    if (s <= 4) return texture(sTD2DInputs[2], uv)[s - 1];
    if (s == 5) return texture(sTD2DInputs[0], uv).r;
    return texture(sTD2DInputs[1], vec2(0.5, uv.y)).r;
}

float shape(int w, float p, float pw) {
    if (w == 0) return p > 1.0 - pw ? 0.0 : 1.0;            // pulso angosto (descarga del 555)
    if (w == 1) return p < 0.5 ? 0.0 : 0.25 + 0.75 * (2.0 * p - 1.0); // heartbeat: forma NO verificada
    if (w == 2) return p;
    float tri = 1.0 - abs(2.0 * p - 1.0);
    if (w == 3) return tri;
    if (w == 4) return 0.5 - 0.5 * cos(TAU * p);
    if (w == 5) return 1.0 - p;
    return log(1.0 + 9.0 * tri) / log(10.0);                // log: arco comprimido
}

void main() {
    vec2 uv = vUV.st;
    vec2 r  = vec2(uv.x, 1.0 - uv.y);                        // raster: x izq->der, y arriba->abajo
    vec4 outv;
    for (int i = 0; i < 4; i++) {
        int mode = int(uMode[i]);
        float f  = uFreq[i];
        int sFM  = int(uSrcFM[i]);
        float p, pw;
        if (mode == 0) {                                     // X: reset por linea, PM muestreado en x=0
            float pm = max(srcVal(int(uSrcPM[i]), vec2(0.0, uv.y)), 0.0);
            float acc = 0.0;                                 // integral de f*fm a lo largo de la linea
            const int N = 32;
            for (int k = 0; k < N; k++) {
                float xk = r.x * (float(k) + 0.5) / float(N);
                float m  = srcVal(sFM, vec2(xk, uv.y));
                acc += (m < 0.0 ? 1.0 : mix(1.0, 2.0 * m, uFmDepth[i])) * r.x / float(N);
            }
            p = fract(f * acc + pm);
            pw = uPulseW * f;
        } else if (mode == 1) {                              // Y: reset por cuadro, PM muestreado arriba
            float pm = max(srcVal(int(uSrcPM[i]), vec2(0.5, 1.0)), 0.0);
            float m  = srcVal(sFM, vec2(0.5, uv.y));
            p = fract(f * (m < 0.0 ? 1.0 : mix(1.0, 2.0 * m, uFmDepth[i])) * r.y + pm);
            pw = uPulseW * f / uRaster.x;
        } else {                                             // S y LFO: corre libre en tiempo de raster
            float m  = srcVal(sFM, uv);
            float fe = f * (m < 0.0 ? 1.0 : mix(1.0, 2.0 * m, uFmDepth[i]));
            float t  = uTime + (r.y + r.x / uRaster.x) / uRaster.y;  // tiempo real del punto barrido
            p = fract(fe * t);
            pw = uPulseW * fe / (uRaster.x * uRaster.y);
        }
        float w  = shape(int(uWave[i]), p, pw);
        float am = srcVal(int(uSrcAM[i]), uv);
        float v  = uAmp[i] * w * (am < 0.0 ? 1.0 : am);
        float mx = srcVal(int(uSrcMIX[i]), uv);
        outv[i]  = mx < 0.0 ? v : 0.5 * (v + mx);
    }
    fragColor = TDOutputSwizzle(outv);
}
```
Notas: X con FREQ minimo = 1 rampa por linea; un `f` no entero deja el ultimo ciclo cortado en el borde derecho (asi pasa en el hardware: el reset llega antes). Para un circulo clasico: FG1 X tri + FG2 Y tri -> MIX, o FG2 (Y, sin/parabola) -> PM de FG1 (X). Si se quiere el AC-coupling del LFO, aplicar un paso alto (τ ≈ 1 s) en CHOP.

### 5.4 GLSL de referencia — mb_enc (wavefolders + color + alpha + glitch)
```glsl
// mb_enc.frag — in0 = mb_fg, in1 = video externo (color), in2 = luma ext blureada, in3 = historia audio
uniform vec4 uSrc;      // fuente de H,S,L,A: 0 sin cable, 1-4 FG, 5 luma ext, 6 audio
uniform vec4 uFold;     // perilla FOLD por canal 0-1
uniform vec4 uHard;     // 1 = hard (boton abajo)
uniform vec4 uConst;    // "voltaje" sin cable, 0-1 (valor interno real NO verificado)
uniform vec4 uHue;      // x shift 0-1, y limit 0-1, z glitch -1..1 (0 = off), w 180 (0/1)
uniform float uBW;      // 1 = HUE SHIFT a tope CW (monocromo)
uniform float uSatGain; // escala de croma (~0.5)
uniform float uAlphaG;  // asimetria del alpha tuning (1 = afinado)
uniform float uHasExt;  // 1 si hay video externo
uniform float uEdgePx;  // suavizado de los saltos del fold en px (1-3)
uniform float uLines;   // lineas activas
uniform float uTime;
out vec4 fragColor;
const float TAU = 6.28318530718;

float srcVal(int s, vec2 uv, float c) {
    if (s <= 0) return c;
    if (s <= 4) return texture(sTD2DInputs[0], uv)[s - 1];
    if (s == 5) return texture(sTD2DInputs[2], uv).r;
    return texture(sTD2DInputs[3], vec2(0.5, uv.y)).r;
}

// cadena residuo 3 bits: soft = fract(8u), hard = bit 3
float foldCh(float vin, float knob, float hard, float du) {
    float u = 4.0 * knob * vin / 3.3;
    if (u >= 1.0) return 1.0;                                  // riel
    float x = 8.0 * u;
    if (hard > 0.5) return mod(floor(x), 2.0);
    float fr = fract(x);
    float k  = max(8.0 * du, 1e-4);                            // borde suave (ancho de banda analogico)
    return fr * (1.0 - smoothstep(1.0 - k, 1.0, fr)) ;
}
float hash(float n) { return fract(sin(n) * 43758.5453); }

void main() {
    vec2 uv = vUV.st;
    float du = uEdgePx / uTDOutputInfo.res.z;                  // px -> uv
    float H = foldCh(srcVal(int(uSrc.x), uv, uConst.x), uFold.x, uHard.x, du);
    float S = foldCh(srcVal(int(uSrc.y), uv, uConst.y), uFold.y, uHard.y, du);
    float L = foldCh(srcVal(int(uSrc.z), uv, uConst.z), uFold.z, uHard.z, du);
    float A = foldCh(srcVal(int(uSrc.w), uv, uConst.w), uFold.w, uHard.w, du);

    // hue = fase de subportadora: shift + limit*H (+180)
    float h = fract(uHue.x + uHue.y * H + 0.5 * uHue.w);
    // GLITCH (heuristico): hues mas alla de un umbral pierden el enganche ->
    // fase que deriva a lo largo de la linea (arcoiris) + lineas por renglon
    float g = uHue.z;
    if (abs(g) > 0.02 && (uHue.y * H) > 1.0 - abs(g)) {
        float line = floor((1.0 - uv.y) * uLines);
        float df = (g > 0.0 ? 6.0 : 23.0) * abs(g);              // franjas por linea (A vs B)
        h = fract(h + df * uv.x + (g > 0.0 ? 0.0 : hash(line + floor(uTime * 30.0))));
    }
    float sat = S * uSatGain * (1.0 - uBW);
    // decodificacion tipo TV: Y + croma -> RGB (YUV BT.601)
    float U = sat * cos(TAU * h), V = sat * sin(TAU * h);
    vec3 syn = clamp(vec3(L + 1.13983 * V, L - 0.39465 * U - 0.58060 * V, L + 2.03211 * U), 0.0, 1.0);

    vec3 ext = uHasExt > 0.5 ? texture(sTD2DInputs[1], uv).rgb : vec3(0.0);
    float we = pow(1.0 - A, uAlphaG), ws = pow(A, 1.0 / uAlphaG);  // uAlphaG != 1 => hueco oscuro
    fragColor = TDOutputSwizzle(vec4(ext * we + syn * ws, 1.0));
}
```
Para respetar la regla del rig ("el color sale de la paleta, nunca hue ni RGB"): reemplazar el bloque YUV por `syn = texture(paleta, vec2(h,0.5)).rgb * L * (sat)` o mezclar `mix(vec3(L), paleta(h)*L*2, sat)`; HUE LIMIT y SHIFT siguen funcionando como recorrido sobre la paleta.

### 5.5 Blur horizontal (pasa bajos RC por linea)
```glsl
// y[n] = y[n-1] + a*(x[n]-y[n-1])  ==  suma de pesos exp hacia la izquierda
uniform float uBlur;   // 0-1 -> tau en fraccion de linea (0..0.2)
float tau = max(uBlur * 0.2, 1e-4); float acc = 0.0, wsum = 0.0;
for (int k = 0; k < 64; k++) {
    float d = float(k) * tau * 4.0 / 64.0;                  // cubre ~4 tau
    float w = exp(-d / tau);
    acc += w * dot(texture(sTD2DInputs[0], vUV.st - vec2(d, 0.0)).rgb, vec3(0.299, 0.587, 0.114));
    wsum += w;
}
// salida = acc / wsum  (estela asimetrica hacia la derecha, como el RC real)
```

### 5.6 Audio -> CV (CHOP) [I]
- Fuente: `master_audio` (mono, regla del rig) -> `analyze` RMS (o `audiofilter` + abs) -> `lag` (ataque rapido, release ~50–150 ms) -> `math` a 0–1 con ganancia = perilla AMP; `logic`/`limit` para el LED de overload (>1).
- Modo 2 (scroll): `trail` con longitud = lineas (240) y tasa = SCROLL (filas por cuadro); `choptoTOP` 1x240 -> in1. Modo 3 (centrado): en el shader `y' = abs(y - 0.5) * 2` antes de leer la historia. Modo 0 (entrelazado): dos historias (o la misma desfasada medio paso) intercaladas por linea par/impar. Modo 1 (beat): `slope` + umbral adaptativo (`lag` lento como referencia) -> `trigger` CHOP con decay = SCROLL; valor uniforme en todo el cuadro.
- Para eventos limpios (el espiritu del Wave Comber): filtrar a armonicos del frame rate o usar solo la envolvente; nunca la forma de onda cruda (el manual lo dice: parpadeo).
- Ruteo tipico: audio -> PM de un FG en X (grafica que sube), audio -> AM de un FG (pulsos), audio -> ALPHA (keyeo por golpe), beat -> HUE SHIFT.

### 5.7 Emulacion compuesta opcional (artefactos autenticos)
Render a 754 px de ancho (4·f_sc). Codificar: `s = Y + C·rect(φ_sc(x,line) + φ_hue)` con `φ_sc = TAU*(x*188 + line*0.5)` ciclos (NTSC ~188 ciclos en la parte activa, inversion de 180° por linea). Decodificar: Y = promedio horizontal sobre 4 muestras (1 ciclo), C = s − Y, demodular con cos/sin de `φ_sc` y filtrar. La croma rectangular (pulso fijo del 74HC123, no seno) y un `Δf` de genlock dan el "arcoiris horizontal" del manual (p.21) gratis. Feedback no necesario.

### 5.8 Mapeo sugerido a los 5 sliders del rig [I]
intensidad -> FOLD de LUMA + AMP global · velocidad -> FREQ en S/LFO y SCROLL · distorsion -> FOLD de HUE/SAT + GLITCH · color -> HUE SHIFT (+ LIMIT en Audio/extras) · firma -> profundidad de PM (el gesto Mainbow: lineas desplazadas por audio). Lo que pase de 5 (forma de onda por FG, modos X/Y/S/LFO, hard/soft, BLUR, ALPHA) va como extras en la UI.

---

## 6. Fuentes

Primarias (leidas):
- Repo: https://github.com/RussellKramer/Mainbow — solo contiene `OwnersManual.pdf` (no hay firmware). Descripcion del repo: "Analog Video Syth".
- Manual v1: https://github.com/RussellKramer/Mainbow/raw/main/OwnersManual.pdf — texto p.1–21, diagrama de bloques, panel, esquematicos "VIDEO SYNCHRONIZER, ENCODER, MIXER", "FUNCTION GENERATOR x4", "WAVE FOLDER x4", "PAL PHASE ALTERNATOR", BOM, procedimientos de alpha/hue tuning.
- Otros repos del autor (sin relacion directa): DigitalSynth, equalizerLightBox (MSGEQ7), RasterPhonic, etc. — https://github.com/RussellKramer

Secundarias:
- ModularGrid v1: https://modulargrid.net/e/modules/view/37174 (48 HP, DIY, descontinuado, $181).
- ModularGrid Mainbow 2: https://modulargrid.net/e/modules/view/41416 y https://www.modulargrid.net/e/other-unknown-chroma-cauldron-mainbow2 (52 HP, 18 mm, 0/200/240 mA, $220).
- Wave Comber v2: https://modulargrid.com/e/modules/view/37795
- Scanlines (kits v2, enlace a MainbowManual2.pdf, demo https://youtube.com/watch?v=JUSZ0qDWMXo): https://scanlines.xyz/t/mainbow-video-synth-diy-kits-back-in-stock/866
- Synth Library Portland (descripcion de uso): https://synthlibraryportland.myturn.com/library/inventory/show/970954
- Mejoras de la 2.0 (genlock automatico, NTSC+PAL, menu de opciones, panel de aluminio): snippet de buscador de listings de Reverb/Etsy/Photosynthesis Olympia — https://reverb.com/item/68665770-chroma-cauldron-mainbow-v2-video-synth-eurorack-module-2023-silver , https://www.etsy.com/listing/1005042852 , https://www.photosynthesisolympia.com/products/chroma-cauldron-mainbow-analog-video-synth (403/429 al abrirlos: **[NV]**).
- Manuales v2/v3/v4: http://chromacauldron.com/MainbowManual2.pdf , MainbowManual3.pdf , MainbowManual4.pdf — **no leidos** (el sitio exige verificacion de navegador). Siguiente paso si se necesita la v2: bajarlos a mano con un navegador.

Pendiente / no verificado: firmware del PIC (algoritmos de audio, generacion de sync, entrelazado), forma exacta de Heartbeat/Log/Sin, rangos reales de FREQ, valor interno sin cable de los wavefolders, mecanismo exacto de GLITCH, todo lo interno de la v2. No se encontraron hilos tecnicos en LZX/modwiggler/Reddit con mas detalle que lo anterior.
