# Módulos

Piezas que se agregan a un show **solo si se usan**. Viven en el boilerplate (`BOILERPLATE_TD/modulos/`) y cada show nuevo las trae, pero no se instalan hasta que se piden.

## Usar

1. En `proyecto.json` → `"modulos"`, poner en `true` los que quieras (por ejemplo `"ledfx_chaser": true`). Las dependencias se instalan solas. `detecta` en `modulo.json` puede ser una lista de rutas (basta una).
2. Correr `armar.py`, o solo `modulos/instalar_proyecto.py`.
3. `modulos/lista.py` muestra qué hay, la versión y qué está instalado en el `.toe`.

Para instalar o actualizar uno a mano:
`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['ledfx_chaser']))`

Reinstalar es actualizar: todos los instaladores son idempotentes y conservan los valores.

## Nombres

**Familia + una palabra en español que diga qué hace (no cómo se ve).** Si el término de la industria se entiende mejor, va en inglés (chaser). Si el nombre pide tres palabras, probablemente son dos módulos.

| Prefijo | Qué es |
|---|---|
| `lzx_` | Patches de síntesis de video estilo LZX importados como .tox (VVeb, DreamWeaver, FKG3, Topogram, RGBbander) |
| `show_` | Lo propio de un concierto con canciones o presentacion (setlist, titulos); en un set de electronica no va |
| `led_` | Infraestructura de pantallas LED: siempre va si hay LED, no se toca en show |
| `ledfx_` | Efectos sobre los tableros LED: opcionales, se prenden y apagan |
| `fx_` | FX global sobre la salida principal (NDI) |
| `audio_` | Análisis del audio en vivo |
| `vig_` | Vigilancia y protección |
| `auto_` | Lo que corre solo |
| `ctl_` | Control externo (Stream Deck, MIDI) |
| `ui_` | Agregados a la UI |
| `test_` | Pruebas de pantalla y ensayo |
| `rec_` | Grabar y renderizar |

## Reglas de un módulo

1. **Apagado por default.** Instalarlo nunca cambia lo que se ve.
2. **Su propia página de parámetros** y nodos con su nombre; nada se mezcla.
3. **Se conecta en una cadena con orden, no a mano.** Los efectos LED llevan tag `ledfx` y `store('orden', n)`; `slices_cadena.encadenar()` (en `led_slices`) o `led_cadena.encadenar()` (en `led_salida`) los conecta (cascada 5, giro 7, chaser 10, barrido 20, EQ 30, onda 40, respira 50). Lo comun de los efectos (donde van, paginas, registro y aviso a `auto_capa`) esta en `modulos/ledfx_comun.py`.
4. **Sale solo en la UI**: si trae `ui` en `modulo.json`, `setup_ui.py` lo corre al final. Lugares libres que deja `setup_ui.py`: `ui_perform.fetch('barra_x')` (la barra, a la izquierda de los chips; quien pone algo la recorre) y `fetch('show_area')` (columna SHOW debajo de BLACKOUT). Sus botones se llaman `btn_*` (o van dentro de un `*_panel`) y sus clics los atiende un Text DAT `uimod_<nombre>` con `elegir(tipo, dato)` → True. Con `"ui_tarde": true` su `ui.py` corre despues de `ui_sliders_vivo.py` (para colgarse de las pestanas PARAMETROS / EN VIVO, que ese paso borra y rehace; asi va `lzx_sinte`). **Nunca** `tdvj_core.refresh_ui()` desde un instalador: `modulos.py` rehace la UI al terminar (la diferida colgo a TD con `show_titulos`).
5. **Lo propio de cada show va en parámetros o en `proyecto.json`, no en el código** (por ejemplo la cuadrícula LED: `"led": {"columnas", "filas", "tablero", ...}`).
6. **Legible y fácil de navegar** (regla del usuario): cada página se parte en secciones con título en MAYÚSCULAS (Header = separador con nombre) con `modulos/secciones.py`, en orden de uso: lo que se toca en show arriba, ajustes después, lecturas al final. Etiquetas claras con unidades ("Decaimiento (s)", "X (px desde la izquierda)"). Nada amontonado: si una página no cabe sin scroll, se parte en dos.
7. Carpeta = `modulo.json` (nombre, versión, familia, requiere, opcional, detecta, ui, origen) + `instalar.py` + `LEEME.md` (+ `ui.py` si toca la UI).
8. **Licencia de lo que viene de fuera** (Issue #21): si un modulo trae codigo, `.tox` o modelos de otra persona, `modulo.json` lleva `"licencia"`. Los shows son trabajo pagado: nada **no comercial** (Shadertoy por default es CC BY-NC-SA; lygia pide pago). GPL se puede usar en shows pero no puede ir en una plantilla que se venda. Sin licencia declarada = todos los derechos reservados: preguntar al autor. `control/sincronizar_skills.py` se detiene si algo dice "no comercial" y avisa de lo dudoso.

## Cómo crece

Se hace en un show; si sirve, se sube aquí como módulo (y a su espejo `td-vj-builder/boilerplate/modulos/` del repo `claude-skills`), con el show de origen en `modulo.json`. Al mejorarlo, se sube la versión.

## Catálogo

| Módulo | Qué hace | Requiere |
|---|---|---|
| `show_videos` | VIDEOS del artista como visual: carpeta VIDEOS_ARTISTA → CONVERTIR a HAP → clic = al aire; pestaña VIDEOS, Empieza en (min), audio | — |
| `led_mapeo` | Visual → tableros (Columnas × Filas × Tablero) en el orden del procesador. Modos cuadros / franja / bloque del centro | — |
| `led_salida` | Ventana al procesador (lienzo + X/Y), armada con vigía, pixel map de prueba, MODO SHOW apaga la prueba, chip y pestaña SALIDA LED | `led_mapeo` |
| `ledfx_chaser` | Luz por tablero / slice en secuencia, 8 patrones, con BPM detectado, kick o BPM fijo. v2: segunda capa sobre `led_slices` | `led_slices` o `led_salida` (`audio_tempo` opcional) |
| `ledfx_barrido` | Rampa con halo que barre la pantalla, en tinta de la paleta o blanco; v2.1 al beat (tiempo / compás / kick) y con la energía. Segunda capa sobre `led_slices` | `led_slices` o `led_salida` |
| `ledfx_eq` | EQ de bocinas: cada slice / tablero es una banda (12 bocinas = 12 bandas, autonivel por banda); brillo, anillo o nivel tipo VU | `led_slices` o `led_salida` |
| `ledfx_onda` | Onda de kick: un pulso de luz que viaja de bocina en bocina con cada kick | `led_slices` o `led_salida` |
| `ledfx_cascada` | Cascada de tiempo: cada bocina ensena el visual unos cuadros despues que la anterior (eco que corre) | `led_slices` o `led_salida` |
| `vig_watchdog` | Si TD truena o se congela, el vigilante externo (`control/watchdog.py`) lo reabre y regresa a lo que estaba al aire; aviso al cel por ntfy | — (`ctl_celular` opcional) |
| `ia_profundidad` | Profundidad de una cámara normal con IA (Depth Anything V2), en proceso aparte; blanco = cerca | `_recursos_td/ia` |
| `ia_recorte` | Recorta al artista de la cámara sin pantalla verde (Robust Video Matting), en proceso aparte; máscara y cámara recortada | `_recursos_td/ia` |
| `ia_pintura` | La cámara PINTADA con IA (fast neural style: mosaico, caramelo, lluvia, cubista, puntillismo), en proceso aparte; trae la escena PINTURA | onnxruntime (`D:/td_ia` o `_recursos_td/ia`) + `preparar_modelos.py` |
| `ia_pose` | Pose del cuerpo con IA (MoveNet, 17 puntos), MANOS (21 puntos por mano) y CARA (478 puntos) de cualquier TOP, en proceso aparte; TOPs + CHOP con gestos (pellizco, mano abierta, boca, ojos); trae la escena ESQUELETO | `control/preparar_ia.py` |
| `ui_memorias` | Memorias por visual: guardar el visual al aire en 4 lugares y regresar de golpe o con morph de 1-8 compases al BPM; Stream Deck `MEMORIA|n` | — (`audio_tempo` opcional) |
| `ledfx_giro` | Giro por bocina: cada slice gira su contenido como un disco (igual, alternado, ola, paso por kick), recorte circular | `led_slices` o `led_salida` |
| `ledfx_respira` | Respiración: la luz sube y baja con el compás (suave, latido, ola por las bocinas), sin strobe | `led_slices` o `led_salida` |
| `audio_tempo` | BPM y fase de tiempos desde el kick; sigue en los breaks | — |
| `audio_auto` | Micro <-> canción solo: el micro escucha siempre; arriba de un umbral N s pasa a EN VIVO, abajo de otro N s regresa al ARCHIVO (histéresis). Página Audio + pestaña AUDIO del cel | cadena de `setup_show.py` (`ctl_celular` opcional) |
| `led_slices` | Advanced Output de Resolume rehecho en TD desde su XML (alternativa / respaldo): slices, prueba, avisos de lo que no reproduce, ventana armada con vigía, pestaña SLICES y chip TD. **El proceso** (armar en TD → mapear en Resolume en sitio → probar → sacar el XML → cargarlo) está en su LEEME | — |
| `ctl_celular` | Control desde el celular (página web de TD, misma red): anterior / siguiente, tamaño, PAUSA, piloto y sus ajustes, slices, patrón, guardar, audio, ESTADO y avisos ntfy | — (`auto_piloto`, `led_slices` opcionales) |
| `auto_capa` | Alterna sola la segunda capa (chaser, barrido, los dos o solo el visual) cada N compases con el BPM detectado o cada N segundos; varía patrón / forma al entrar. Página Capa | un `ledfx_*` (`audio_tempo` opcional) |
| `auto_piloto` | PILOTO AUTOMATICO + VIGIA DE VIDEO para shows sin operador; pestaña PILOTO y chip AUTO. Quitar: `desinstalar.py` | — |
| `show_setlist` | Setlist: cancion actual y la que sigue en la barra, panel con la lista (clic = ir), Anterior / Siguiente. Lista en `control/setlist.txt` | — |
| `show_titulos` | Titulos y creditos encima de la salida: preparar y AL AIRE, cancion actual, texto libre, lista y creditos por cartas o roll | (`show_setlist` opcional) |
| `ctl_gostream` | Switcher OSEE GoStream: pagina SWITCHER del XL (`control/gen_companion_gostream.py`, con VIDEO MAP) y AUTOCORTE desde TD via Companion | — |
| `lzx_sinte` | MAINBOW (antes SINTE): instrumento de síntesis de video (4 generadores, mezcla, key, paleta, feedback) en una base de visuales; MIDI Mix entero con mapa fijo y toma suave cuando está al aire, presets, aleatorio y mapa visual del MIDI Mix | — |
| `lzx_rutt_etra` | RUTT/ETRA: instrumento que vuelve la entrada (cámara, escena o MAINBOW) un barrido de líneas levantadas por el brillo, en plano o 3D (GLSL MAT); MIDI Mix entero (líneas, relieve, giro, cámara, entrada A / B, color, estela, audio) con el motor de `lzx_sinte` | `lzx_sinte` (opcional) |
| `lzx_waaaves` | WAAAVES: instrumento de feedback de video (estilo VIDEO_WAAAVES): dos entradas caen en un bucle con zoom, giro, vórtice, delay de hasta 30 cuadros, paleta, negativo, warp, espejo / caleido y key; MIDI Mix entero con el motor de `lzx_sinte` | `lzx_sinte`, `lzx_rutt_etra` (opcionales) |
| `lzx_eyesy` | EYESY: instrumento de osciloscopio, la onda del audio dibuja la imagen en 11 modos (línea, rayos, área, barras, paneles, espectro, anillo, rejilla) con la paleta del show y estela; viene del proyecto EYESY del usuario (modes del EYESY de Critter & Guitari) | `lzx_sinte` (opcional) |
| `lzx_hypno` | HYPNO: instrumento de dos osciladores de formas (barras, círculos, polígono, ráfaga, cuadrícula, espiral) con FM cruzada, mezcla de 5 modos, paleta, feedback (HYPER), espejo / caleido y audio; MIDI Mix entero con el motor de `lzx_sinte` | `lzx_sinte` (opcional) |
| `lzx_vveb` | VVeb como FX global (memory palace / feedback) entre curcuitBending1 y color_final; páginas VVeb y VVebmodos en /project2/show | — |
| `test_previz` | PREVIZ: la salida del show en un escenario 3D (pantalla LED, truss, reflejo, público en silueta, 7 vistas) para que el cliente apruebe; CARGAR PLANOS lo arma con los planos del proyecto (modelo 3D, XML de Resolume, `escena.json` desde PDF); ventana, video, fotos de las vistas, foto y reel de cada visual en `previz/` | — |

Pendientes para convertir en módulo: `fx_circuit_bending`, `fx_feedback_hsv`, `vig_audio`, `vig_video`, `test_pantallas` (Little Jesus), `rec_reel`, `ctl_streamdeck_xl`.
