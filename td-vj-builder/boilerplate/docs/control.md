# Control: MIDI, Stream Deck, Companion, rider y catalogo

_Parte de `CLAUDE.md` (dividido el 2026-12-01 para no cargar todo en cada sesion). Las reglas que aplican siempre estan en `CLAUDE.md`; aqui el detalle._

## Control

- Orden de ESCENAS (`_lib/escena_registro.py`, regla del usuario 2026-12-01): SINGLE CAM primero, MULTIVIEW despues: 9-1 = CAMARA UNICA, 9-2 = MULTIVIEW. Se aplica solo al construir escenas; a mano: `control/orden_escenas.py` (conserva la escena al aire). El Stream Deck manda el nombre, asi que reordenar no rompe sus botones (regenerar Companion si cambian los pads).
- MIDI en `/project2/midi_*`; Beatstep canal 9 escenas, 10 y 11 visuales y FX. Convencion: pads de arriba (n45-52) = visuales, pads de abajo (n37-44) = FX; CH10 cubre 1-8, CH11 cubre 9-16. Si un show necesita mas, se extiende hacia arriba (CH12, CH13, ...) con la misma estructura, nunca abajo del 9.
- Luces del Beatstep: ya no forman parte de los shows (no funcionaron). `control/quitar_beatstep_luces.py` las quita; armar.py lo corre.
- Companion: `python control/gen_companion.py` e importar `control/streamdeck.companionconfig`.
- RIDER TECNICO para produccion: `python control/gen_rider.py` (fuera de TD) lee `proyecto.json` y deja `exports/rider_<show>.pdf` (datos, resolucion y salida LED / NDI, diagrama de flujo de senal que se arma solo, lo que se pide a produccion, equipo del VJ; estilo de las cotizaciones). MODULAR: equipo que se lleva aparte (video synth, VHS, CRT, proyector, luces DMX, Hokuyo) en `proyecto.json -> rider -> equipo` (`{"crt": 2}`); piezas en `control/rider/catalogo.json` (`--lista`), una nueva = otra entrada ahi. Lo que el json no sabe sale "por llenar"; contactos, horarios, fps y distancia a FOH tambien van en `"rider"`.
- Al traer un visual de otro proyecto: `_lib/pal_norte.py` monta su `.tox`; el parametro que mas lo distingue va al slot 5 y lo que valga la pena como extra. Todo lo que pase de 5 aparece en la UI.
- CATALOGO DE VISUALES (2026-12-01): `python tools/catalogo/indexar.py` (fuera de TD, solo lee los shows de 2025-2027) junta visuales / FX / escenas en `tools/catalogo/catalogo.json`; `pagina.py` rehace la pagina (Artifact https://claude.ai/artifact/Kkr6cUH7Mkivcvg81W71m3, boton Copiar comando). Traer uno al show, en el Textport: `exec(open(project.folder + '/tools/catalogo/importar.py', encoding='utf-8').read()); importar('<id>')` (base libre, copia builder + shaders + `_lib` propio que falte, nunca pisa; `buscar('lzx')` lista ids). Formato viejo (Casa Bacardi 2026, Petite Amie, Depresion Sonora) sale en el catalogo pero se adapta a mano. Para que un visual se quede en la PLANTILLA como paquete reusable: `docs/visuales.md`.
- Barra de la UI: ACTUALIZAR THUMBS y RESET FEEDBACK (encuentra los Feedback nuevos solo).
- Show sin camaras ni FX: `modulos.escena_modular` y `fx` en false; `armar.py` deja solo visuales con pestana Paleta.
- Hub `/project2/show`, pestanas (orden: `setup_orden_pestanas.py`): Dispositivos · Resolucion · Salida · Audio · LUT · MIDI · Ensayo · Pantallas · Correccion de color. La UI muestra todas las que existan.
- Salida (`setup_salida.py`): NDI · Spout · NDI + Spout y el nombre; `spoutout1` sale de lo mismo que `ndiout1`. Su estado va en la pastilla de la barra (gris bien · ambar sin receptor · rojo apagada), no en el titulo.
- Resolucion: todo sigue a `show` -> Resolucion (W / H), tambien en vertical. `auditar_resolucion.py` dice que no la sigue; `aplicar_resolucion.py` lo liga. Un TOP con tamano propio a proposito lleva el tag `res_propia`.
- Pantallas (`setup_test_pantallas.py`): patrones de prueba antes de `ndiout1`; boton PANTALLAS y ABRIR UI en el Stream Deck.
- MIDI por nombre (`setup_midi_devices.py`): `midi_midiin1` = MIDI Mix, `midi_midiin2` = BeatStep, aunque TD los detecte en otro orden.
- Al correr el builder de una base, la UI de perform se rehace sola (thumb nuevo incluido). VISUAL y FX muestran todas sus filas; solo ESCENA se pagina.

## Stream Deck + XL = espejo de la UI (2026-12-01, UI_LAB)

- Cada tecla hace lo mismo que su boton en la UI: OSC `/td/xl/elegir "TIPO|dato"` -> `ui_lib.elegir` (VISUAL|0 · ESCENA|layout_... · FX|1 · MEZCLA|screen · MEZCLAGOLPE|Golpecctv · FXGON|fb · TAP| · DESHACER| ...). Se prende igual: `xl_feedback` + reloj `xl_reloj` mandan variables `xl_*` (al aire, mezcla, golpes, FX globales, BPM, deshacer) a Companion (`control/instalar_xl_osc.py`, armar.py lo corre).
- Paginas VISUAL · ESCENA · FX · MEZCLA (col 9 = pestanas; mueven las perillas a esa columna). Fila 3 fija: FEEDBACK · CIRCUIT · VVEB · FX OFF · GOLPE VISUAL / CCTV / FX · RESET FEEDBACK. Fila 4 fija: BLACKOUT · TAP (BPM) · BPM AUTO · DESHACER · MODO SHOW · ABRIR UI · THUMBS · RESET. Tira + perillas 1-5 = los 5 de lo enfocado; perilla 6 = Reaccion.
- Armar: setup_ui.py escribe `control/xl_datos.json` (`xl_exportar.py`); fuera de TD `python control/gen_companion_xl.py` e importar `control/streamdeck_xl.companionconfig` (reemplaza la config de Companion). AL IMPORTAR: destildar "Surfaces" (si no, Companion reinicia el XL y deja de leer sus teclas aunque las dibuje) y TERMINAR el asistente que se abre (OSC 12321 palomeado, sin password / PIN). Si dibuja pero no manda: desconectar y conectar el USB. (Probado 2026-12-01 en el XL.) Probar sin el aparato: `python control/osc_enviar.py /td/xl/elegir "TAP|"` (en Git Bash con MSYS_NO_PATHCONV=1). La version vieja por canales del Beatstep: Backup/gen_companion_xl_por_canales_antes_2026-12-01.py.
- MIDI Mix: pendiente confirmar los CC reales con el aparato (el codigo los infirio; ver control/midi_inventario.py). Propuesta: MUTE 1-3 = AL GOLPE, REC ARM 1-3 = FX globales, SOLO = TAP, BANK = deshacer / rehacer, perillas fila 1 VISUAL · 2 ESCENA · 3 FX, luces segun estado.

## Aprender MIDI (2026-12-01, Issue #1)

- Uso: AJUSTES > CONTROLES > Aprender MIDI. Prender APRENDER, tocar en la UI el parametro (slider de un visual / FX / escena, MEZCLA, AJUSTES...) y mover una perilla, fader o boton del MIDI Mix. Queda ligado SOLO en ese show: `proyecto.json -> "midi_aprendido"` (la plantilla no trae nada). Volver a aprender la misma perilla o el mismo parametro reemplaza lo anterior; BORRAR LA ULTIMA / BORRAR TODAS. La lista dice que mueve cada perilla.
- Perilla OCUPADA (casi todas lo estan en el mapa base: filas 1-2 VISUAL / FX, fila 3 y faders FX GLOBALES / MEZCLA / ESCENA): la UI dice que hace hoy ("FILA 1 · PERILLA 2 YA MUEVE VISUAL · PICA TOMAR"). Con TOMAR ESTA PERILLA, en ese show deja de llegarle al mapa base (se congela en su valor de ese momento) y solo mueve lo aprendido. Libres hoy: fila 3 perilla 7 (CC57), MUTE 1 y los 8 REC ARM (nombres de botones inferidos, Issue #3).
- Como lo hace sin tocar el mapa base: solo cuando hay perillas TOMADAS, el MIDI In real pasa a `midi_midiin1_crudo` y `midi_midiin1` es un Replace CHOP (crudo + Constant `midi_tomadas` con los congelados); todo lo que lee `/project2/midi_midiin1` sigue igual. Sin tomadas se deshace solo. `setup_midi_devices.py`, `ui_control_vivo.py` y `preshow_check.py` ya buscan `_crudo`.
- Mapeo: perilla / fader = rango del slider (normMin-normMax); boton = alterna (toggle, o min / max en un slider); pulse = al picar; menu = perilla recorre las opciones, boton pasa a la siguiente.
- Que parametro se toco: un Parameter Execute vigila los COMPs de `/project2` (solo mientras aprende); lo que se mueve solo en el primer 0.8 s (audio, estados) no cuenta.
- Piezas: `builders/herramientas/setup_midi_aprender.py` (armar.py lo corre; idempotente) y `midi_aprender_lib.py` (se copia al DAT `/project2/midi_aprender_lib`: editar el .py y volver a correr el setup). Al abrir el `.toe` se recarga de `proyecto.json`.

## De Casa Bacardi y LJ Metropolitan (2026-11-15)

- Stream Deck + XL: `armar.py` ya corre `control/instalar_xl_osc.py` (OSC callbacks + xl_feedback; APPLY se prende solo al correrse dentro de armar). Fuera de TD: `python control/gen_companion_xl.py` (una pagina por canal del Beatstep, de `control/bancos.json`) e importar `control/streamdeck_xl.companionconfig`. Shows con camaras: `gen_companion_xl_camaras.py`.
- Pads y bancos: `BANCOS` en `builders/herramientas/ui_bancos.py` (vacio en la plantilla = no toca nada). De ahi salen `table1`, thumbs por canal y `control/bancos.json`. Comprobar con `probar_pads_bancos.py`.
