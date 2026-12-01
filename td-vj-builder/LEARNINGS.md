# LEARNINGS — TD VJ Builder

Registro append-only. El skill LEE esto antes de proponer y ESCRIBE aquí al cerrar
cada proyecto. Anota rangos que se sintieron bien, nombres que el usuario conservó,
qué se rompió y cómo se arregló. El usuario aprueba cada escritura.

Formato por entrada:
## YYYY-MM-DD — <proyecto>
- Construido: <visuales / efectos / layouts y sus bases>
- Rangos que funcionaron: ...
- Nombres/convenciones que el usuario conservó o cambió: ...
- Problemas y fixes: ...
- Shaders movidos a library/: ...

---

## (semilla) Convenciones confirmadas con el usuario
- 5 sliders por rol fijo (intensidad, velocidad, distorsión, color, firma); Bypass aparte.
- Página Audio: Audioreact + Low/Mid/High (suman) + Audiotarget (menú a 1 de los 5) + Audiomult 0–3.
- audio_in = un solo Select CHOP, Channel Names = "low mid high", CHOPs = /project2/base17/audio_in.
- Energía de audio se suma en la EXPRESIÓN del uniform (clamp), no en el slider, para no chocar con MIDI.
- Bases: visuales 1→16; efectos 18→24 y 38→45 (respetar el salto); layouts = layout_* en escena_modular.
- NUNCA renombrar un baseX. El midi sampler depende del número de base.

## 2026-06-02 — proyecto de prueba (synth-pop / base18 neon_bleed)
- Problema: GLSL TOP tiró "Uniform 'uTime' / 'uResolution' is not assigned (Vectors page)"
  y el efecto salía plano. Causa: el effect_builder no inyectaba uTime/uResolution,
  solo los 5 macros + extras.
- Fix: el effect_builder ahora asigna SIEMPRE, como primeros uniforms de la pagina
  Vectors: uTime = absTime.seconds ; uResolution = escena_modular ResW/ResH (fallback 1920x1080).
- Regla añadida al SKILL.md: asignar TODOS los uniforms que el shader declare; nunca
  dejar uTime/uResolution sin cablear.
- Pendiente confirmar: si en escena_modular del usuario los params son Resw/Resh o ResW/ResH
  (el builder prueba ambos; al escribir a mano usar el correcto).

## 2026-06-02 — ajustes tras primera prueba en TD (base18)
- audio_in: la ruta CANONICA del rig es ../../project1/null4 (Channel Names = low mid high),
  NO /project2/base17/audio_in. Fijada en los templates.
- GLSL output resolution: default = Use Input (no custom). El efecto hereda el tamano del
  video de entrada; el usuario cambia el tamano en la fuente. uResolution -> me.width/me.height.
- Feedback: ademas de feedback1.Target=glsl y feedback1->input1 del glsl, conectar tambien
  select_video -> input0 del feedback1 automaticamente (el usuario no quiere cablearlo a mano).

## 2026-06-02 — fix ParMode (AttributeError)
- Sintoma: "module 'td' has no attribute 'ParMode'". El build corria pero fallaba
  silenciosamente cada vez que ponia un parametro en modo expresion (uniforms, Bypass).
- Causa: se usaba td.ParMode.EXPRESSION; en TD se accede como ParMode.EXPRESSION (global,
  sin prefijo td.) — como en los scripts originales del usuario que ya funcionaban.
- Fix: reemplazado td.ParMode -> ParMode en los 3 templates; asignaciones sueltas
  envueltas en try/except para que nunca aborten el build.

## 2026-06-02 — fix uniform/parametro desincronizados (base19 pulse_grid)
- Sintoma: "td.ParCollection object has no attribute 'Phosphor'" al cocinar el GLSL.
- Causa: el shader declaraba un uniform mapeado a parent().par.Phosphor, pero ese
  Custom Parameter nunca se creo en el base (shader y lista de params desincronizados).
- Fix preventivo: _bind_uniform ahora valida (con owner/base) que todo parent().par.X
  referenciado exista ANTES de escribir la expresion; si falta, imprime [WARN] con el
  nombre y se salta ese uniform en vez de dejar que TD truene. Aplicado en los 3 templates.
- Regla en SKILL.md: shader y parametros se generan como par sincronizado; tras escribir
  un shader, verificar que cada uniform tenga su Custom Parameter.

## 2026-06-02 — CLAUDE.md por proyecto (automatico)
- El skill ahora escribe/actualiza un CLAUDE.md en la carpeta del show al construir,
  con rutas reales (project.folder), rig, y tabla de bases/layouts ocupados.
- Merge seguro: refresca tablas y fecha, preserva "Notas del show". No confundir con el
  CLAUDE.md de arquitectura del patch (/project2).
- Plantilla en references/project-claude-md-template.md.

## 2026-06-16 — Casa Bacardi (booth interactivo, standalone)
- Proyecto STANDALONE: no /project2, raiz directa con /bacardi_input, /bacardi_audio.
  Video: /bacardi_input/switch_main. Audio: /bacardi_audio/null_audio (low mid high).
- Override de numeracion confirmado por el usuario: base01-base06 para este show
  (no las ranges canonicas 18-24/38-45). Razon: midi sampler interno del booth,
  separado del rig principal. base18 existente queda intacto y coexiste.
  *No aplicar este override a otros proyectos por defecto.* Es decision del show.
- Construido: 6 efectos
  - base01 body_aura  (YOLO bbox de persona)
  - base02 face_kaleido  (YOLO face position)
  - base03 pose_trails  (YOLO wrists + feedback)
  - base04 bacardi_chroma_split
  - base05 neon_edge
  - base06 liquid_metal  (+ feedback)
- Patron YOLO nuevo: agregar un Select CHOP 'yolo_in' por base (apunta a
  /bacardi_input/yolo_plugin con channel names guess). Bindear uniforms via
  expresion `op('yolo_in')['<chan>'].eval() if .chan(...) is not None else <default>`
  para que si el plugin tiene nombres distintos no truene, solo caiga al default.
  El usuario ajusta los nombres en el Rename del Select CHOP.
- Path fallback de los builders: ('/baseXX', '/project1/baseXX', '/project2/baseXX')
  porque el .toe raiz puede ser cualquiera de esos contextos.
- Pendiente confirmar en TD: nombres exactos de canales del yolo_plugin
  (person_x/y/w/h, face_x/y, wrist_l_x/y, wrist_r_x/y). Si el plugin usa otros
  (p.ej. tx0/ty0 o face0:x), el usuario renombra en yolo_in.
- Tints Bacardi usados (defaults rojo/dorado premium):
  - body_aura: (1.0, 0.55, 0.15)
  - face_kaleido: (1.0, 0.7, 0.3)
  - pose_trails: (1.0, 0.6, 0.2)
  - chroma_split: (1.0, 0.55, 0.15)
  - neon_edge: (1.0, 0.5, 0.2)
  - liquid_metal: (1.0, 0.65, 0.2)
- Shaders pendientes de mover a library/ tras prueba en TD.

## 2026-07-15 — Casa Bacardi / base04 rostros_slitscan (GLSL Multi TOP en TD 2023.11600)
- Problema 1 (vertex): el builder inyectaba un vertex pass-through con
  `gl_Position = TDSOPToProj(TDPos());` — en TD 2023.11600 `TDPos()` sin
  argumentos no existe con esa firma y el vertex no compila.
- Fix: dejar el parametro Vertex Shader del `glslmultiTOP` VACIO. TD usa su
  vertex por defecto, que ya emite `vUV` (vec3) interpolado al pixel shader.
  El builder ya no crea `glslmulti1_vertex` pero lo mantiene en la lista
  `managed` para destruir restos de builds anteriores (idempotencia).
- Problema 2 (pixel): el shader declaraba `in vec3 vUV;` explicitamente y
  el compilador tiraba `'vUV' : redefinition`. TD ya inyecta `vUV` en TODOS
  los GLSL TOPs (incluido GLSL Multi TOP).
- Fix: eliminar del pixel shader cualquier `in vec3 vUV;` / `in vec2 vUV;` /
  `varying vec2 vUV;`. Usar `vUV.st` directamente (ya existe).
- **REGLA GENERAL para todos los shaders del skill:**
  En GLSL TOPs de TD, NUNCA redeclarar los identificadores que TD inyecta:
    * `in vec3 vUV;`          <- TD lo inyecta en pixel shader
    * `uniform sampler2D sTD2DInputs[];` <- TD lo inyecta
    * `uniform sampler3D sTD3DInputs[];` <- TD lo inyecta
    * `uniform ... uTDOutputInfo;`       <- TD lo inyecta
  Redeclararlos causa `'redefinition'` al compilar. Solo declarar
  uniforms propios (uTime, uResolution, uColorA, etc.) y el `out vec4 fragColor;`.

## 2026-07-15 — Casa Bacardi / base07 asset_rostro (asset PNG sobre bbox de rostro)
- Nuevo patron util: en vez de pixelar/deformar el rostro (base03/04),
  se puede COMPONER un PNG con alpha encima del rostro usando el bbox
  del CHOP `YOLO_PLUGIN/null7` (canales `x y width height score`).
- No requiere `face_mask` TOP: los uniforms `uFaceX/uFaceY/uFaceW/uFaceH`
  bastan para calcular UV local del asset. Ventaja: si el proyecto no
  expone `face_mask`, este patron sigue funcionando.
- Movie File In TOP dentro del baseXX como slot para que el usuario
  arrastre su asset. `alphapremultiply='straight'` para PNG con alpha
  correcto (NO `premultiplied`, o los bordes salen negros).
- Aspecto del asset: leer con `uTD2DInfos[N].res.zw` y combinarlo con el
  aspecto del frame (`uResolution`) para NO deformar el PNG cuando
  se escala con `uScale`.
- Gate por `uScore`: si YOLO pierde confianza (< ~0.4), passthrough
  automatico. Evita que el asset "vibre" en el centro cuando no hay cara.
- 5 sliders reasignados al contrato para overlay:
  Intensity=opacidad, Speed=wobble, Distortion=escala, Color=tinte, Signature=offsetY.
- Uniforms YOLO se envuelven en guard: `(expr) if op('yolo_in') and numChans>0 else 0.0`
  — igual patron que en base06 (liquid_gold). Si el CHOP no esta cableado,
  no rompe el cook.

## 2026-07-15 — Casa Bacardi / base07 iteracion final: CHOP YOLO + offsets manuales
- Al probar base07 con el CHOP `YOLO_PLUGIN/null7`, el asset seguia al
  rostro pero con un OFFSET consistente (probablemente distinto sistema
  de coords entre YOLO y el video base). El usuario probo el rediseno
  con Select TOP manual, pero prefirio volver al CHOP porque el tracking
  automatico es mas comodo que posicionar a mano en vivo.
- Solucion definitiva: **CHOP YOLO + controles manuales de calibracion.**
  El CHOP da posicion y tamano automaticos; dos parametros manuales
  compensan el offset una sola vez y despues el asset sigue solo:
    - `Offsetx` (-0.5..0.5) - offset horizontal manual (extra, no MIDI)
    - `Offsety` (-0.5..0.5) - offset vertical (slot 5 signature MIDI)
    - `Sizemult` (0.1..3.0) - multiplicador del tamano detectado (extra)
    - `Scale`   (0.5..3.0)  - escala global del asset (slot 3 distortion)
- **Leccion general:** cuando un CHOP externo (YOLO, MediaPipe, plugins de
  terceros) da lecturas con offset o escala mal calibrados, la solucion
  practica no es abandonar el CHOP (perderias el tracking automatico)
  sino exponer los offsets manuales como parametros de calibracion. El
  usuario calibra una vez y el CHOP sigue haciendo su trabajo.
- Este patron es reusable: cualquier efecto face-tracked del skill puede
  seguir la formula "coord = uFaceX + uOffsetX ; size = uFaceW * uSizeMult".

## 2026-07-15 — Casa Bacardi / base07 v4: displace + feedback audio-reactivos
- Sobre base07 (asset PNG sobre rostro) el usuario pidio anadir "algo con
  audio reactividad — un displace o feedback o ambos". Ambos, combinados,
  dieron un look Bacardi consistente: energetico, con movimiento, sin
  perder legibilidad del asset.
- Patron util (aplicable a otros efectos face-tracked del skill):
  * **DISPLACE en shader** (no en TOP externo): deforma el UV del asset
    con `noise2()` value-noise 2D animado por tiempo. Amplitud base
    `uDisplace` + empuje directo por `uAudioLow` → asset "respira" con
    el kick. Barato: ~4 samples por pixel.
  * **FEEDBACK con Feedback TOP loop**: el `feedback1` tiene target = el
    propio GLSL y se conecta al input 2 del GLSL. En shader:
    `col = mix(current, max(current, prev), fbAmount)`. El `max` preserva
    zonas brillantes → estela luminosa (no oscurece). Amplitud base
    `uFeedback` + empuje directo por `uAudioHi` → agudos = estela larga.
  * **PULSE del tamano por `uAudioMid`** (~15%): da ritmo visible al asset
    sin cambiar posicion. Bajo costo, alto valor visual.
- Uniforms directos de audio (`uAudioLow`, `uAudioMid`, `uAudioHi`) usan
  el patron base03: multiplicados por `Audioboost * Audioreact` en la
  expresion, NO por Audiotarget. Asi son independientes del sistema
  MIDI de slot activo.
- El `Audioboost` va en la pagina Audio (no en los 5 slots) — es un
  control global de "cuanto empuja el audio directo a los efectos audio-
  reactivos internos". Default 1.0, rango 0-3.
- Gate por `uScore`: cuando la cara desaparece, en vez de cortar el
  feedback en seco, el shader hace `mix(original, max(original, prev),
  fbAmount * 0.8)` para que la estela decaiga suavemente. Detalle
  pequeno pero importante — sin esto, la estela desaparece de golpe y
  se ve como "corte" cada vez que YOLO parpadea.

## 2026-10-23 — CORONA x FUTURE x ULTRA (Future Festival MTY + Ultra CDMX)
- Construido: 18 visuales generativos audio-reactivos (base1–18) con `_lib/tdvj_core.py` + un builder corto por base; salidas a Resolume (8 columnas + techo) y previz 3D del booth.
- Convenciones que se quedaron: núcleo compartido `tdvj_core` (contrato + Audio + Salida, builders idempotentes con tag `tdvj`); página Audio ampliada con Smooth, Audio CHOP y Energy; `limpiar_bases.py` manda lo viejo a `/project2/_respaldo` en vez de borrar. Pasó a `boilerplate/` el 2026-11-01.
- Gustos: NO caleidoscopios, NO líneas apiladas tipo Joy Division, NO metal líquido, NO láser en abanico. Sí: precisión, arquitectura, luz, negro profundo.
- Problemas y fixes: el techo leía out1 porque la expresión de salidas quedaba cacheada → re-evaluarla cada cuadro y `refresh_salidas()` al final de cada builder.

## 2026-11-01 — LITTLE JESUS (gira, multicam CCTV) — capa de control en vivo
- Construido: Stream Deck MK.2 con Companion 5.1.1 (páginas ESCENAS, RAND, CAMARAS, FX; botones latch; contador de cámaras con feedback TD→Companion), faders del MIDImix que siguen a la escena activa con takeover, router OSC. Todo en `boilerplate/control/`.
- Problemas y fixes:
  - Norton borró `Companion.exe` al instalar → excluir la carpeta de Companion.
  - Resolume Arena ocupa el puerto OSC 7000 y puede quedarse con el MIDI → TD escucha en 7010; en Windows un dispositivo MIDI = un programa.
  - El OSC de entrada de Companion no se guarda si el asistente se cierra con la X → terminar el asistente.
  - `blend_switch` desalineado del menú de escenas (cables revueltos) → `fix_blend_switch.py` reconecta por nombre.
  - Pads de FX ponían `switch2=2` (entrada inexistente) y un segundo logic por pad mandaba a negro al soltar → quitados; bancos de FX cruzados entre canal 10 y 11 → intercambio de notas en `table1`.
  - El OSC Out DAT de esta versión de TD no tiene `par.netaddress` → buscar parámetros por etiqueta.
  - Los parámetros de layouts están ligados por BIND, no por expresión → los scripts deben aceptar ambos modos.
- Decisión: el color se queda como slot 4 del contrato; el overlay de color del CCTV es una sección global aparte.
- Pendiente en el show: contrato de 5 en visuales 1–16 (no tienen parámetros) y en los FX hechos a mano; MIDI estándar (fila de arriba visual, de abajo FX); limpiar `/project1` (4 MIDI In).

## 2026-11-01 — library/ poblada y proyectos archivados
- `library/` ahora tiene shaders reales con índice de origen (`library/README.md`): visuales de Petite Amie, ON TOUR x Mercado Libre y Corona; efectos de Petite Amie, APF, Ed Maverick y Little Jesus; layouts CCTV de Little Jesus; tracking Hokuyo de Mercado Libre.
- `projects/` actualizado con los .md de Petite Amie, ON TOUR x Mercado Libre, Paloma Murphy, Casa Bacardi, APF y Ed Maverick.
- Petite Amie: el `.toe` partió de Paloma Murphy y heredó nodos huérfanos que rompían base1–2 → motivo para arrancar siempre del boilerplate y no de un `.toe` viejo.

## 2026-11-02 — LITTLE JESUS — contrato en FX hechos a mano, MIDI y limpieza
- Construido: contrato de 5 por *retrofit* en 7 FX existentes (`control/contrato_retrofit.py`): página Contrato con slots 0–1 que mueven por expresión el parámetro real escalado a su rango; piezas universales Estela → Tono → Mezcla → Bypass antes de `out1`; arranca en el valor actual (no cambia el look). Registro completo de MIDImix + Beatstep con `midi_inventario.py` (modo learn → `learn_log.md` → `controladores.md`). Renumerado de FX y Prism movido de `/project1` a un base con sus parámetros expuestos.
- Reglas de TD que costaron errores:
  - Un COMP se conecta por su conector: `dst.inputConnectors[0].connect(comp.outputConnectors[0])`; `connect(comp)` truena con "Invalid number or type of arguments".
  - Para recorrer cables usar `inputConnectors[i].connections` / `outputConnectors`, no `.inputs` (con COMPs devuelve sus In internos y te lleva a un `in1` de otro COMP).
  - La fuente limpia de un FX se busca subiendo por los cables y solo entre nodos de la misma base (`o.parent() == base`) y sin errores.
  - No guardar rutas/nombres en `storage` para rearmar: caminar desde `out1` saltando los nodos propios (tag `tdvj`) es lo único que sobrevive a re-correr el script.
  - `comp.fetch()` busca en los padres por default → usar `search=False`.
  - Renombrar un COMP no actualiza expresiones con su ruta: reescribir `'/project2/baseNN'` en todo el proyecto antes de renombrar.
  - Copiar un COMP a otro lado rompe sus expresiones relativas (`op('null15')`): leer los valores del original ANTES de copiar.
  - `Page.appendPar(par=...)` copia también `menuSource` relativo y defaults que fallan → crear el parámetro a mano (estilo, rango, menú fijo) y ligar el de adentro con BIND al de afuera.
  - Si un script truena a la mitad, `APPLY = True` se queda vivo en el Textport → resetear banderas en `finally`.
  - Antes de borrar bases, respaldo `.tox` con `comp.save()`; no pisar un respaldo que ya existe.
- MIDImix de este usuario: CC por columna = 3 knobs + fader (col1: 17/18/19/20 … col4 29/30/31/32, col5 47/48/49/50 … col8 59/60/61/62, master 63); botones fila de arriba n2,5,8…23, abajo n4,7,10…25, bank n26/27, solo n28. Beatstep: pads n45–52 arriba / n37–44 abajo en canal 10 y 11, knobs canal 11, Seq1 canal 1 y Seq2 canal 2 (n61–73).
- Decisiones: fila 1 visual activo, fila 2 FX activo, fila 3 glitch global; faders 1–3 + master = OSC a Resolume; faders 4–8 a escenas solo en este show. `/project1` queda como "master" de FX globales por línea (V1/V2). Salida: Spout si Resolume está en la misma compu.

## 2026-11-15 — CASA BACARDI x CORONA CAPITAL — CH9 nivel festival, Stream Deck + XL, puertos de LJ
- Construido: Ron Liquido v2 con causticas (base9) y 7 visuales nuevos en CH9 9-10 a 9-16: Cordillera (base43, ridgeline con historia de audio), Laser (44), Seda (45), Reaccion (46, Gray-Scott), Slit Scan (47), Cortinas (48), Pixel Sort (49). Todos a `library/visuals/` (+ builders con red en `library/visuals/builders/`). Guia nueva: `references/referentes_contemporaneos.md`.
- Rangos que funcionaron: Gray-Scott con D=(1, 0.5) y laplaciano 3x3 (-1 / 0.2 / 0.05), dt=1, 6 pasos por cuadro a 960x540 float32; mitosis (f .0367, k .0649) · coral (.0545, .0635) · laberinto (.029, .057). Laser con estela 0.86. Seda con estela 0.985 y 10 emisores finos (sigma^2 2.5e-5). Pixel sort: crestas pow 14, umbral 0.25.
- Problemas y fixes:
  - **Uniforms de una red propia: siempre `tdvj_core.bind_vectors`.** Asignar `vecNname` / `vecNvalue*` a mano sin subir `seq.vec.numBlocks` deja el uniform en su default (1,1,1,1): la siembra de Reaccion pintaba un disco gigante cada cuadro.
  - **Gray-Scott: si `k < sqrt(f)/2 - f` hay un estado lleno estable y todo se vuelve una mancha.** Guardar `k = max(k, sqrt(f)/2 - f + 0.0015)`. Los parametros "coral" clasicos (.0545, .062) caen justo en el borde.
  - Laplaciano con `texelFetch` y coordenadas enteras (`(ij + SZ) % SZ`), no con `uTD2DInfos[0].res` y `texture()`.
  - **Text DAT con `syncfile` + asignarle `.text` = TD reescribe el archivo con BOM** (y se acumulan: hubo `\xef\xbb\xbf` dos veces) y el GLSL truena con "unexpected LEFT_ANGLE" en la linea 1. En redes propias: cargar el texto directo (`.lstrip('\ufeff')`), sin syncfile; para cambiar el shader se rehace la red. Mismo bug que el BOM de `oscin1_callbacks` en LJ.
  - Voronoi para causticas: buscar 5x5 vecinos (no 3x3) o F2 se corta en franjas.
  - En GLSL de TD `F1` / `F2` chocan con algo predefinido: usar otros nombres.
  - Los visuales con feedback no se ven bien con una sola captura (`ver_salida` cocina un cuadro): para revisarlos, un Execute DAT temporal que haga `cook(force=True)` cada cuadro.
  - `UI_VIEJA` de `setup_ui.py` traia `logic67` / `logic68`: son cadenas de pads (fila 49 de table1). Quitados de la lista.
  - `ui_bancos.py`: al destruir paneles, su DAT acoplado se va con ellos → revisar `c.valid` antes de destruir.
  - Companion cambia de carpeta por version (`%APPDATA%/companion/v5.0` → `v5.1`): buscar la `v*` mas nueva, no fijarla.
- Nombres/convenciones: CH9 = OTROS (no circulares) · CH10 = CIRCULARES · CH11 = LOGOS. El Stream Deck + XL usa una pagina por canal con el mismo 8x2 que la UI.

## 2026-11-15 — CASA BACARDI — audio que deja de llegar
- Sintoma: Energy en 0 en todos los visuales; `audioAnalysis` con `TypeError: float() argument ... NoneType` en Low/Mid/High/Kick/Snare/Rythm.
- Causa: la cadena interna de audioAnalysis se queda dormida (CHOPs con 0 canales). Como sus salidas truenan, nada vuelve a pedir el cook. La senal si entraba (audio_gain con pico 0.7).
- Fix: cook forzado de los CHOPs internos. Permanente: `audio_vigia` (cada 30 cuadros y al abrir) + `revisar_audio.py`. El error puede quedarse escrito aunque ya funcione: un cook del COMP lo borra.
- Habia un `audiovst` con neutone.vst3 dentro de audioAnalysis que no carga (fuera de la ruta activa, `Neutoneactive` False): en bypass.

## 2026-12-01 — PLANTILLA (UI_LAB) — IA de camara, puente MCP, git y labs
- **Nunca correr un modelo de IA dentro del proceso de TD.** onnxruntime + DirectML dentro de TD (RTX 2060) tumbo a TouchDesigner. Esquema que si funciona: un PROCESO APARTE (`worker.py` lanzado con el `python.exe` de la carpeta `bin` de TD = mismo Python 3.11 y numpy) + memoria compartida (archivo `mmap` en %TEMP%). TD escribe la imagen chica y lee el resultado; cada lado escribe SOLO sus campos de la cabecera (si los dos reescriben la cabecera entera, se pisan). Latido en los dos sentidos: si TD se cierra, el worker sale solo; si el worker truena, TD lo reinicia a los 5 s y sigue al aire (probado matandolo).
  - Windows no deja reescribir un archivo que sigue mapeado: un archivo de memoria nuevo por cada arranque del worker.
  - `TOP.numpyArray(delayed=True)` = 0.25 ms (lectura de la GPU sin frenar el cuadro); la directa tardaba 1-10 ms.
  - Medido en RTX 2060: Depth Anything V2 Small fp16 a 350x196 = 70-90 ms (~10 por segundo); Robust Video Matting mobilenetv3 a 640x360 = 14 ms. Las dos juntas pelean la GPU con TD: limitar la que va rapida (15 por segundo) y que trabajen solo con su escena AL AIRE (modo Automatico; el modelo espera cargado).
  - La profundidad atrasada (10 por segundo) deja una silueta fantasma cuando el artista se mueve: usar la mascara del recorte para "lo cercano" y la profundidad solo para graduar el fondo. El modelo de profundidad trabaja en parches de 14 px: difuminar la salida.
  - MediaPipe (torinmb) solo lee webcams; para un TOP de TD pide SpoutCam (camara virtual de sistema). Para capturadoras / cadena de la escena: modelos ONNX con el worker.
- **Ruido sin `fract(sin(dot(...)) * 43758.5)`**: en la RTX 2060 el value noise salia en CUADROS de bordes duros. Hash de Dave Hoskins (`fract(vec3(p.xyx) * .1031)` ...) lo arreglo.
- **El storage (`store`) se guarda con el .toe**: un estado "hoja abierta" guardado asi reaparece al reabrir. Para estados de sesion, guardar el pid (`os.getpid()`) y comparar.
- **Puente MCP con TD**: el token se generaba por carpeta del .toe abierto; al abrir otro .toe (lab vs plantilla) el MCP de la otra carpeta quedaba con "token invalido". Un token por computadora (`~/.td_mcp/token`), reusado. Herramientas que mas sirvieron: `ejecutar_python` (sin crear .py en Drive), `leer_red` (cableado en texto), `valores_chop`, `rendimiento`, `textport` (espejo de stdout/stderr + Error DAT agrupado) y `ver_red` (dibujo de la red con OpenCV: encontro modulos encimados y fuera de recuadro).
  - Un espejo de `sys.stdout` instalado mientras el MCP tiene la salida capturada (StringIO) se pierde al terminar la llamada: instalarlo con `run(..., delayFrames=1)`.
  - OpenCV no dibuja acentos ni "·": pasar a ASCII antes de `putText`.
- **Varias sesiones en el mismo lab** = UI encimada mientras otra la rehace y un crash de TD: un lab por tarea (`control/nuevo_lab.py`) y `control/llevar_al_lab.py` con huellas para no pisar lo que el otro lado edito.
- **Git en Google Drive**: el historial va FUERA de Drive (`git init --separate-git-dir`); en Drive solo queda el archivo `.git`. `core.autocrlf false` (la plantilla mezcla CRLF y LF). Con otras sesiones abiertas: `git add` solo de lo propio. Al espejo publico (claude-skills) solo lo COMMITEADO (`git archive HEAD`), nunca el disco: se habian publicado cambios a medias de otra sesion.
- Escenas que traen los modulos viven en el modulo, no en `builders/layouts/`: `build_all.py` mete TODO lo que hay ahi en cada show.
- `build_layout` avisa "uniform SIN asignar" antes de que `ia_escena.conectar()` agregue los uniforms de la IA: el aviso es falso si despues dice "IA conectada".
