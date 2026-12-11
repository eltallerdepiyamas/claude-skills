# Rig, red y camaras

_Parte de `CLAUDE.md` (dividido el 2026-12-01 para no cargar todo en cada sesion). Las reglas que aplican siempre estan en `CLAUDE.md`; aqui el detalle._

## Rig

- Visuales `base1-16` -> `switch2` -> `master_visuales`.
- `base17` = escena limpia; FX `base18-32` -> `switch23` -> `master_fx`.
- FX de fabrica: SOLO base18 Trama (2026-12-01, decision del usuario). DISPONIBLES (no de fabrica) en `builders/efectos_disponibles/`: base19 Howler FX y el pack ISF de Vidvox (MIT, `tools/isf/pack_inicial.py`): 20 Mala senal · 21 JPEG roto · 22 Glitch de cortes · 23 Aberracion cromatica · 24 Caleidoscopio · 25 Onda de choque · 26 Caricatura · 27 Duotono (1 Mezcla · 2 Velocidad · 3 distorsion · 4 Tinte · 5 firma). Para usar uno en un show: copiar su builder a `builders/efectos/` y correr `build_all.py`. Con IA (necesitan `ia_pose`, efectos de camara / CCTV): base28 MANOS DE LUZ (las manos del artista pintan estelas de luz encima de la camara) · base30 FANTASMAS (feedback: el cuerpo deja estela de video que flota y se tuerce; Estrobo = copias sueltas) · base31 RAYO ENTRE MANOS (arcos electricos; manos juntas = bola de energia) · base32 CAMARA QUE SIGUE (zoom al artista · su cara en un recuadro · pantalla dividida cuerpo / cara) · base27 VIGILANCIA (con MANOS y CARA; comparte base27 con Duotono: va uno u otro): reconocimiento facial de CCTV · hilos de luz entre los dedos · mascara de neon con rayos de la boca · censura (barra en los ojos, cara pixeleada) · ventana con los dedos (zoom). Conexion con la pose: `_lib/fx_pose.py` (`entradas=('manos', 'cara')` para las manos y la cara). El GLSL TOP de un FX acepta 3 entradas: lo que necesite mas se empaca o va en un GLSL Multi. `actualizar_boilerplate.py` vacia las bases de FX sin builder (`vaciar_fx_sin_builder.py`). Libres: base19-32 (base29 sin FX disponible: CARA se quito el 2026-12-01, no convencio).
- `/project1`: `select47`, `select2` -> FX globales -> `color_final` -> `ndiout1`.
- Hub `/project2/show`: color, audio (siempre mono) y resolucion.
- Salidas: `master_<que manda>`. Acomodo: de arriba a abajo, una fila por cadena.
- **Acomodo de la red (regla del usuario):** por tipo de nodo y facil de ubicar al entrar. Todo lo que no es visual (MIDI, tablas, audio, hub, UI, control) va ARRIBA. Lo vertical es solo para los visuales (y FX si hay): bajan una fila por base, con su cadena de pad constant -> logic -> chopexec a la izquierda en la misma fila. Nada encimado. **Siempre con recuadros de titulo** (annotate `zona_*`) alrededor de cada grupo: `builders/herramientas/recuadros_project2.py` los dibuja sin mover nodos (acomodar_pads.py lo corre al final); si aparece un nodo sin grupo, agregarlo a `GRUPOS`. Visual nuevo: `builders/herramientas/acomodar_pads.py` lo pone en su fila. NO usar `ordenar_project2.py` para todo /project2.
- Bases vacias sin cook; `build_visual` / `build_effect` las prenden. Pads sin contenido no hacen nada.
- 5 sliders: intensidad · velocidad · distorsion · color · firma, + pagina Audio.
- Shaders de escena: usar `uPhase`; el color sale de la paleta, nunca hue ni RGB.
- En la UI se dice ESCENA; "layout" es termino interno.

## De Casa Bacardi y LJ Metropolitan (2026-11-15)

- Redes (`red`): sus shaders se cargan con el texto directo, sin syncfile (TD reescribe el archivo con BOM). Uniforms solo con `tdvj_core.bind_vectors`; poner vecN a mano dejaba los defaults 1,1,1,1.
- Camaras (LJ): `setup_devices_camaras.py` fija cada camara a su puerto USB y agrega Hay camara (`Hay1-6`); UI y Stream Deck solo muestran las que existen. Opcionales: `setup_lut_camaras.py`, `setup_feedback_salto.py`, `setup_salida_led.py`, `prueba_preshow.py` (un dia antes del show).
- Interior de cada base: `_lib/acomodo.py` lo acomoda solo al construir (bloques por tipo de nodo).
- Referencias: los visuales tienen que estar al nivel de festivales actuales (MUTEK, Sónar+D, CTM, Unsound, Ars Electronica, Decibel): ver research/referentes_contemporaneos.md; cada show suma sus referencias propias en research/.
