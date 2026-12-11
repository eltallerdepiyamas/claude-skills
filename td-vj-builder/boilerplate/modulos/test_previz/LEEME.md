# test_previz: PREVIZ del show

Muestra los visuales del show en un escenario 3D (pantalla LED, estructura, piso con reflejo y público en silueta) para que el cliente apruebe **antes** del show. Sirve para mandarle video y fotos y para enseñárselo en vivo en una ventana.

Viene de Corona x Future x Ultra (2026-10): de ahí salen la geometría en Python puro, la vista de una persona en el público, Halo + Humo, la luz con el color promedio de la pantalla y que solo cocine cuando se mira.

## Prender

`proyecto.json` → `"modulos": {"test_previz": true}` y correr `armar.py`, o solo este módulo:
`exec(open(project.folder + '/modulos/modulos.py', encoding='utf-8').read(), dict(globals(), ACCION='instalar', NOMBRES=['test_previz']))`

Queda en **`/project1/previz`** (`out1`). Instalarlo no cambia lo que sale y no gasta: solo cocina mientras alguien mira `out1`, está abierta la ventana o está grabando. **En show, ventana cerrada.**

## Usar

**Pestaña PREVIZ en SHOW** (`ui.py`, 2026-12-03, Tarabeva Morelia): el previz EN VIVO arriba (lo que está al aire, en el escenario) y debajo, en secciones: **VISTA** (Órbita · Frente · Público · FOH · Iso · Dron · Lado), **ESCENA** (un botón por carpeta de `PLANOS/` con `escena.json` + FÁBRICA) y **PARA EL CLIENTE** (Ventana · Fotos de las vistas · Grabar video · Reel). Solo cocina con la pestaña a la vista: oculta = 0 cuadros de render (probado). También se abre desde la página Previz de `/project1/previz` (**Abrir ventana**). Con la ventana abierta cuesta ~1.3 ms por cuadro (medido en UI_LAB, 1920x1080).

Página Previz:

| | |
|---|---|
| **Abrir ventana** | El previz en una ventana de 1280x720 (para el cliente en el ensayo). Se ve lo que está al aire, en vivo. |
| **Vista** | Órbita (se mueve sola) · Frente · Público (una persona entre la gente) · FOH / consola · Iso · Dron · Lado |
| **Grabar video** | MP4 H.264 de *Duración* segundos, con audio (`/project2/audio/audio_fuente`), con lo que esté al aire. Tú tocas el show mientras graba. |
| **Fotos de las vistas** | 5 JPG del mismo instante: frente, público, iso, dron, FOH. |
| **Foto de cada visual** | Un JPG por visual con contenido (o los de *Visuales*: `1 3 5`), cada uno en la pantalla del escenario, en la vista elegida. No toca lo que está al aire. |
| **Reel de visuales** | Un video donde cada visual dura *Reel: segundos por visual* en la pantalla. Es lo que más vende. |

Todo va a **`previz/`**, dentro de la carpeta del show: `<show>_previz_<vista|baseN|video|reel>_<fecha>.jpg/.mp4`. La leyenda de abajo a la izquierda sale de `proyecto.json` (artista · nombre · venue) y se puede editar o apagar.

## PLANOS DEL PROYECTO (lo normal: el previz de cada show sale de sus planos)

1. Prender el módulo cuando lleguen los planos.
2. Poner **todo lo que mande producción** en la carpeta `PLANOS/` del show (se puede cambiar en *Carpeta de planos*).
3. Página **Escenario** → **CARGAR PLANOS**. Arma `PLANOS/escena.json` y la escena con lo que encuentre:

| En la carpeta | Qué pasa |
|---|---|
| **Modelo 3D** (`.fbx` `.obj` `.dae` `.3ds`; de SketchUp / Vectorworks / Cinema 4D exportar a FBX) | Se carga tal cual (escala sola: m, cm o mm). Pantallas: las piezas con LED / SCREEN / PANTALLA en el nombre; si ninguna se llama así, **se detectan por forma** (piezas delgadas, verticales y colgadas) y quedan en `escena.json`. Lo demás = estructura oscura. Luces y cámaras del archivo no se usan. |
| **XML de Resolume** (Advanced Output) | Cada pantalla toma su pedazo de la salida (slice del mismo nombre, o en orden si hay tantas como slices). **Solo XML**: las pantallas se acomodan por su OutputRect × *Pitch del LED (mm)*, con su medida real. |
| **PDF / imagen** | TD no los lee solo: pídele a Claude **"arma el previz con los planos"**. Lee el plano (vistas, medidas, escala) y escribe `escena.json` en la carpeta; CARGAR PLANOS lo usa tal cual. Si el PDF no se deja leer, exportar la página a JPG. |
| `escena.json` | Se usa tal cual. La que arma CARGAR PLANOS lleva `"auto": true`; si la editas a mano, quítalo para que no se reescriba. |
| nada | Escenario de fábrica (abajo). |

- **Usar solo estas pantallas** (`3 4 5`, de izquierda a derecha): cuando el detector agarra de más (PA, banners). Ed Maverick: 8 detectadas, 3 reales.
- Sin `canvas` ni `slice`, cada pantalla muestra la salida completa **sin deformar** (recorte al centro con su proporción).
- **Escenario de fábrica**: regresa al de fábrica sin borrar nada.

`escena.json` (todo en metros, Y arriba, Z hacia el público; ver `previz_escena.py`):

```json
{"pantallas": [{"nombre": "Central", "centro": [0, 4.5, -6], "ancho": 12, "alto": 6.75, "giro": [0, 0, 0],
                "canvas": [0, 0, 1920, 1080]}],
 "slices_xml": "advanced.xml",
 "cajas": [{"nombre": "escenario", "min": [-9, 0, -8], "max": [9, 1.2, 0], "tipo": "deck"}],
 "barras": [{"de": [-7, 0, -6.5], "a": [-7, 9, -6.5], "grueso": 0.3}],
 "publico": {"zona": [-14, 2.5, 14, 22], "personas": 400},
 "modelo": {"archivo": "venue.fbx", "escala": "auto"},
 "vistas": {"balcon": {"ojo": [0, 8, 30]}}}
```

`canvas` = x, y, w, h en px de la salida (arriba-izquierda, como Resolume); o `"slice": "nombre"`. `giro` = [inclinar, voltear, rodar] en grados. `"usar": false` quita una pantalla.

Probado (UI_LAB, 2026-12-01): FBX de Ed Maverick (Vectorworks → C4D, 80 piezas en mm, pantallas fundidas con el audio: detectadas por forma) y XML de Casa Bacardi x Corona Capital (12 bocinas, pitch 5.9 mm).

## Medidas del escenario de fábrica (página Escenario)

- **Ancho de la pantalla (m)**: el alto sale de la relación en px (`Pantalla W / H`, que se toma de `led.pantalla_w/h` o de la resolución del show).
- Altura de la pantalla sobre el escenario, alto y fondo del escenario, cuánto público hay y cuántos con las manos arriba.
- **Luz**: Brillo de la pantalla, Reflejo en el piso del escenario, Halo (bloom), Humo, Luz de la pantalla en el escenario (spill) y Ambiente.

Lo de cada show va en `proyecto.json` → `"previz"` y se lee al instalar (si no está, se usan los valores de fábrica):

```json
"previz": {"ancho_m": 12, "elevacion_m": 1.5, "escenario_alto_m": 1.4, "escenario_fondo_m": 10, "publico": 500, "geo": ""}
```

## Otra geometría (booth, varias pantallas, columnas, techo)

`previz.geo` = un `.py` dentro de la carpeta del show con las **mismas funciones** que `previz_geo.py`; las que no tenga salen de fábrica. Cada una recibe `d` (medidas) y regresa quads `[((p0, p1, p2, p3), (uv0..uv3) o None)]` en metros (Y arriba, Z hacia el público). Las funciones son `pantallas` (con uv = de qué parte de la salida del show toma cada panel), `marco`, `estructura`, `deck`, `piso`, `publico`, `mira`, `vistas` y, opcional, `altura_deck` (dónde se refleja). El reflejo se arma solo, a partir de `pantallas`. Ejemplo: `booth_geo.py` de Corona x Future (columnas + techo con uv por panel).

## Piezas

- `previz_geo.py`: geometría de fábrica en Python puro (se puede probar fuera de TD).
- `previz_escena.py`: la escena desde `escena.json` (mismas funciones que `previz_geo.py`; se prueba fuera de TD: `python previz_escena.py escena.json`).
- `previz_planos.py`: CARGAR PLANOS (revisa la carpeta y arma `escena.json`; fuera de TD: `python previz_planos.py PLANOS 3.9`).
- `previz_lib.py`: cámara, Script SOPs, grabar, fotos y reel, CARGAR PLANOS, modelo 3D (`modelo`, FBX COMP) y detector de pantallas. El instalador lo copia a `/project1/previz/previz_lib`.
- `instalar.py`: páginas Previz · Escenario · Cámara y la red: `entrada` (select de la Fuente) → MATs → `geo_*` (Script SOPs) → `render` (tag `res_propia`: tamaño propio a propósito) → `halo` + humo → leyenda → `out1` → `ventana` / `grabar`.

## Pendiente

- Leer los PDF directo (hoy hace falta poppler o exportar a JPG).
- Marcar con número cada pantalla detectada en la vista, para elegir más fácil.
