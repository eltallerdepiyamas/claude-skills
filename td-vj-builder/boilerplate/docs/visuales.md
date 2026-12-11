# Catalogo de visuales (Issue #24)

_Parte de `CLAUDE.md`. Formato del paquete: `visuales/LEEME.md`._

Cada visual de la plantilla es un paquete `visuales/<nombre>/` (shader + `setup.py` + `visual.json` + `thumb.jpg`). Cada show escoge cuales lleva desde `proyecto.json`, y lo bueno de cada show regresa a la plantilla como paquete nuevo: asi la plantilla crece con cada show.

De fabrica (lo unico que trae puesto la plantilla): `pulso_neon` · `howler` · `sandin_ip` (base1-3).

**Los sintes de video son BIBLIOTECA (regla del usuario, 2026-12-10): no vienen puestos, cada show llama los que necesite.** Dos caminos, los dos desde `proyecto.json`: paquetes del catalogo en `visuales -> lista` (`videomancer`: once programas que procesan las camaras o un patron propio · `spectre` · `slitscan` · `smoothlife`) y modulos en `modulos` con `true` (`lzx_sinte` = MAINBOW · `lzx_rutt_etra` · `lzx_waaaves` · `lzx_hypno` · `lzx_eyesy`: cada uno se pone en la primera base libre). Por eso `builders/visuales/` de la plantilla solo trae base1-3. Ver la lista: `python visuales/catalogo.py`.

## Escoger los visuales de un show

En `proyecto.json -> "visuales"`:

```json
"visuales": {
  "lista": ["howler", "sandin_ip"],
  "filtro": {"tags": ["LZX"], "solo_led": true, "max_ms": 2.0},
  "cuantos": 8
}
```

- `lista`: por nombre, en orden -> base1, base2, ...
- `filtro`: agrega (despues de la lista) los paquetes que cumplan TODO: cada tag aparece en `tags` o `mood`; `solo_led`; `max_ms` = ms de GPU en ESTA compu (`gpu_ms` del `visual.json`; uno sin medir entra con aviso).
- `cuantos`: tope.
- Vacio (como viene) = los visuales de la plantilla como estan: el show sale igual que hoy.

`armar.py` corre `visuales/colocar.py` antes de `build_all.py`: escribe `builders/visuales/setup_baseN_<nombre>.py` y vacia las bases que quedaron sin visual. Las bases con builder a mano (sin la marca `[catalogo]`) se respetan. Ver que escogeria sin abrir TD: `python visuales/catalogo.py --escoger`.

## Agregar un visual nuevo

1. Hacerlo como siempre en un lab o show (`builders/visuales/setup_baseN_<nombre>.py` con `tdvj_core.build_visual`, skill `td-vj-builder`).
2. Empaquetarlo, desde la plantilla: `python visuales/empaquetar.py "<carpeta>/builders/visuales/setup_baseN_<nombre>.py" --show "<show>"`. Copia los shaders, cambia `base='baseN'` por `BASE` y deja `visual.json` con los 5 sliders leidos del builder.
3. Llenar lo `POR LLENAR` del `visual.json` (descripcion, mood, tags, LED, licencia).
4. En un lab: ponerlo en `proyecto.json -> visuales -> lista`, armar, y luego foto y ms (abajo).
5. Commit del paquete entero (incluye `thumb.jpg`).

## Traer uno de un show

- Show hecho con paquetes (de la plantilla de 2026-12 en adelante): copiar la carpeta `visuales/<nombre>/` del show a la plantilla y poner en `show` de donde salio. Si ya existe uno con ese nombre y es distinto, otro nombre (`<nombre>_<show>`).
- Show de antes (builder suelto): `empaquetar.py` como en "Agregar". Avisa lo que no copia (`.tox`, videos, `_lib` propio) para anotarlo en `requiere`.
- Para buscar entre todos los shows: `tools/catalogo` (`docs/control.md`, CATALOGO DE VISUALES) indexa los builders de 2025-2027; ya entiende los builders que vienen de un paquete.

## Costo de GPU (ms por compu)

1. En el lab, en TD: `control/prueba_humo.py` (pone al aire cada visual y mide; deja `control/prueba_humo.json` con la compu).
2. Fuera de TD, desde la plantilla: `python visuales/costo_gpu.py <lab>` (nombre como `_CATALOGO_LAB` o ruta). Escribe `gpu_ms[<COMPU>]` en el `visual.json` de cada paquete colocado en el lab. `--probar` solo dice que haria.

## Hoja de contacto (para escoger con el cliente)

1. En el lab, en TD: `exec(open(project.folder + '/visuales/fotos.py', encoding='utf-8').read())` (reusa `hoja_contacto.py`; espera a `control/hoja/listo.txt`).
2. Fuera de TD: `python visuales/hoja.py <lab>` -> copia las fotos a `visuales/<nombre>/thumb.jpg` y arma `exports/catalogo_visuales.html` (un solo archivo con las imagenes adentro: thumb, nombre, descripcion, mood, tags, LED, audio, ms). Sin lab = solo rehace la hoja. `--tags LZX --solo-led` = solo los que pasan.
