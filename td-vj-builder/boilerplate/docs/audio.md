# Audio

_Parte de `CLAUDE.md` (dividido el 2026-12-01 para no cargar todo en cada sesion). Las reglas que aplican siempre estan en `CLAUDE.md`; aqui el detalle._

## Audio siempre al cien (regla)

- El audio tiene que llegar a todos los visuales siempre. Al abrir un show, antes de ensayar y antes del show: `builders/herramientas/revisar_audio.py` (fuente -> audioAnalysis -> master_audio -> Energy; dice donde se corta).
- `audio_vigia` (`setup_vigia_audio.py`, lo instala armar.py) despierta `audioAnalysis` cuando su cadena interna se queda sin canales (Energy en 0 en todo, salidas con float(None)).
- Audio nuevo en un show (VST, otra fuente): no sale del ensayo si `revisar_audio.py` no dice `[ok] audio al cien`. Un VST que no carga (p.ej. neutone.vst3) va en bypass.

## Audio global (2026-11-15)

- Audio global (`setup_audio_global.py`, hub -> Audio): Autonivel, Reaccion y Suavizado para todo a la vez; pestana AUDIO EN VIVO en SHOW.

## Golpes (2026-11-26, de ACHAL)

- GOLPES (`setup_golpes_audio.py`, lo corren armar.py y actualizar_boilerplate.py): el snare de audioAnalysis se quedaba prendido con hats; ahora es onset (agudo - promedio 0.6 s) + re-disparo 0.2 s. Umbrales en hub -> Audio -> GOLPES. Medir: `control/muestrear_golpes.py` (dos veces).

## La pista, audio de las bases y AL GOLPE (2026-12-01)

- LA PISTA (`setup_audio_pista.py` de ACHAL + marcas; UI `ui_pista.py`; ESCONDIDA por default: `proyecto.json -> "pista": true`): en EN VIVO, transporte (PAUSA · -10 s · +10 s) y linea de tiempo de toda la pista (tocar / arrastrar = brincar). Solo con Fuente = Archivo (ensayar sobre el set grabado). Con setlist: MARCAR = la cancion actual empieza aqui (`control/pista_marcas.json`, por archivo de audio y nombre de cancion); SETLIST SIGUE ON = al cruzar una marca el setlist cambia solo (y AUTO pone su cue) y elegir cancion lleva la pista a su marca. Probar: `control/prueba_pista.py`.
- AUDIO de las bases (2026-12-01, `_lib/tdvj_core.py` y `layout_core.py`), pagina Audio en dos rutas, en las paginas "graves (low) / medios (mid) / agudos (high)" (nunca "bajos"); las BARRAS de audio en ingles: LOW · MID · HIGH · KICK · SNARE · RHYTHM (como se dice en cabina): AUDIO 1 = escucha graves / medios / agudos -> Mueve un slider (`Audiotarget`, Cuanto = `Audiomult`; suma `Energy x rango x AUDIO_ESCALA` 0.5, antes el rango completo = muy intenso). AUDIO 2 · SOLO GRAVES = los graves -> otro slider (`Bajotarget`, `Bajocant` 0.35; se apaga con "nada", NO con "Audio (prendido)", que es solo de AUDIO 1); por default el de warp / distorsion / fold de la base o el slot 5 (comodin); escenas en "nada". Las dos al mismo slider se suman. Solo cambiaron etiquetas: los nombres internos siguen igual. Los shaders ademas usan u_low / u_mid / u_high / u_kick por su cuenta. MEZCLA: lo elegido en gris claro + linea fina de color (ORDEN = color de la capa de arriba); Reset del luma.
- AL GOLPE (MEZCLA, `setup_mezcla.py` + `ui_mezcla.py`): boton a la derecha de cada fader (VISUAL · CCTV · FX GLOBALES; `Golpevisual` / `Golpecctv` / `Golpefx`). Prendido = la capa esta apagada y con cada KICK salta al nivel de su fader y se desvanece en ~medio tiempo (envolvente `golpe_env`: Lag CHOP con el BPM detectado o el del TAP). Apagado = como siempre. Con AL GOLPE la barra del fader muestra el nivel que de verdad sale (late con el kick) y dice "· AL GOLPE". `control/prueba_golpe.py`.
