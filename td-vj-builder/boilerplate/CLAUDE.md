# BOILERPLATE TouchDesigner

Plantilla para shows. **No trabajar aqui:** copiar la carpeta para cada show.

## Show nuevo
1. Copiar la carpeta, borrar `ES_BOILERPLATE` y renombrar el `.toe`. Desde la plantilla: `python control/marcar_show.py "<carpeta del show>"` (anota en el show con que version salio y la etiqueta en git: `show/<nombre>-<aaaa-mm>`).
2. Llenar `proyecto.json` y correr `armar.py` (Textport o MCP). Corre **un paso por cuadro** (todo en un cuadro tumbaba a TD con varios modulos, 2026-11-30 en UI_LAB): regresa al instante y sigue solo; guarda antes de los modulos y al final; avance en `control/armar_log.txt` (si TD truena, la ultima `-> ` dice el paso). No tocar TD hasta `==== listo`.
3. Visual: paquetes del catalogo `visuales/<nombre>/`, escogidos en `proyecto.json -> visuales` (`docs/visuales.md`); uno a mano: `builders/visuales/setup_baseN_*.py`. FX: `builders/efectos/`. Escena: `builders/layouts/`.
4. Correr `builders/build_all.py`; al final corre `setup_ui.py` y regenera los thumbs.

Poner al dia el `.toe` de la PLANTILLA (armar.py no corre aqui): `builders/herramientas/actualizar_boilerplate.py` (pasos genericos de armar, no guarda). Ejemplos de fabrica: base1 pulso neon · base2 howler (feedback por linea estilo LZX Videomancer, del skill `td-video-synth`) · base18 trama · escena camara unica · CAM 1 con video HAP (`camaras.stock_default`).

## Reglas de oro (aplican siempre)
- **Acomodo de la red (regla del usuario):** lo que no es visual (MIDI, tablas, audio, hub, UI, control, modulos) va ARRIBA; los visuales bajan una fila por base con su cadena de pad a la izquierda. Nada encimado y siempre con recuadros `zona_*` (`recuadros_project2.py`; nodo sin grupo -> agregarlo a `GRUPOS`). Modulos en `/project2`: `modulos/lugar_modulo.py`. Revisar con la herramienta MCP `ver_red`.
- **Contrato de visuales:** 5 sliders en orden de rol (intensidad · velocidad · distorsion · color · firma) + pagina Audio. Shaders de escena con `uPhase`; el color sale de la paleta, nunca hue ni RGB. En la UI se dice ESCENA ("layout" es interno).
- **UI:** app de Apple en modo oscuro, pensada para pantalla tactil; paginas en SECCIONES con titulo en MAYUSCULAS (`modulos/secciones.py`); nombres sin ambiguedad (SALIDA = la pantalla; NDI / Spout = el envio); un texto nunca se corta. Detalle: `docs/ui.md`.
- **Audio siempre al cien:** `builders/herramientas/revisar_audio.py` al abrir, antes de ensayar y antes del show; un audio nuevo no sale del ensayo sin `[ok] audio al cien`.
- **Modulos:** apagados por default; instalar nunca cambia lo que se ve. Catalogo y reglas: `modulos/LEEME.md`.
- **TouchDesigner:**
  - Trabajo largo = un paso por cuadro.
  - **Nunca** correr modelos de IA dentro del proceso de TD (lo tumbo): proceso aparte + memoria compartida, como `ia_profundidad`.
  - Shaders: ruido, formas (SDF) y color vienen de la libreria: `#include </project2/shader_lib/ruido>` (`shaders/lib/`). Nada de `fract(sin(...))` (sale en cuadros en la RTX 2060).
  - Leer un TOP desde Python con `numpyArray(delayed=True)` (no frena el cuadro).
  - El storage (`store`) se guarda con el `.toe`: un estado "abierto" se reabre al abrir el archivo (usar el pid).
  - En Drive el `.toe` sin numero puede quedar cortado: ante la duda, el numerado mas alto.
- **Trabajo con Claude:**
  - Se prueba en un LAB, nunca en el `.toe` de la plantilla: `python control/nuevo_lab.py <nombre>` crea uno por tarea; `python control/llevar_al_lab.py <lab>` lleva los cambios sin pisar lo que el lab tenga distinto.
  - Con otras sesiones abiertas: `git add` solo de los archivos propios.
  - Lo pendiente va en los Issues del repo, no aqui.
  - CI compila los shaders en cada push.
  - Despues de cambios grandes: `python control/sincronizar_skills.py --merge`.
  - Detalle: `docs/flujo.md`.

## Donde esta cada cosa
| Tema | Archivo |
|---|---|
| Rig (bases, switches, `/project1`, hub `show`), acomodo, camaras, redes | `docs/rig.md` |
| MIDI (Beatstep, MIDI Mix), Stream Deck + XL, Companion, escenas, rider, catalogo de visuales | `docs/control.md` |
| UI de perform: barra, columnas, MEZCLA, FX globales, deshacer, temas, guardar, modo show | `docs/ui.md` |
| Salida a LED (una pantalla · tableros · slices), ventanas de salida, NDI / Spout | `docs/salida.md` |
| Audio: regla del cien, audio global, golpes, la pista, audio de las bases, AL GOLPE | `docs/audio.md` |
| Modulos: setlist, titulos, piloto, logo, videos, previz, sinte, IA de camara, watchdog | `docs/modulos.md` y `modulos/LEEME.md` |
| Git, Issues, CI, espejo de skills, PRE-SHOW CHECK, labs, herramientas | `docs/flujo.md` |
| Puente con TD para Claude (herramientas MCP) | `tools/td_mcp/README.md` |
| Catalogo de visuales: paquetes `visuales/<nombre>/`, escoger por nombre o filtro, ms de GPU, hoja de contacto, traer de un show | `docs/visuales.md` y `visuales/LEEME.md` |
| Recetas y referentes para construir visuales | `research/recetario_tecnicas.md`, `research/referentes_contemporaneos.md` |
