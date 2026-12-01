# lzx_vveb

VVeb (LZX memory palace / feedback) como **FX global** del show. Se mete entre `curcuitBending1` y `color_final` en `/project1`; cuando `Vvebon = False` el switch pasa la senal **dry**, apagado por default.

## Que es VVeb
Patch de sintesis de video al estilo LZX de @fakekey (ver `_referencia/LZX/README.md`): procesador recursivo con feedback (Delaytime), simetria (mirror / tile / reflect), scan, zoom, rotacion, hue y matte. Cada parametro animable trae su propio LFO + S&H + Random adentro (paginas Hue, Center, Zoom and Aspect, Rotation, X, Y, X mirror, Y mirror, Color matte dentro del `.tox`).

## Que instala
1. Copia `_referencia/LZX/VVeb.tox` a `assets/tox_lzx/VVeb.tox` (cada show carga su propia copia).
2. Crea el contenedor `/project1/lzx_vveb` con:
   - `in1` (inTOP) → `vveb` (el .tox cargado)
   - `bypass` (switchTOP: 0 = dry, 1 = vveb)
   - `out1` (outTOP)
3. Reconecta `color_final` para que lea desde `/project1/lzx_vveb/out1` (si ya estaba conectado a otra fuente, la toma como entrada del contenedor).
4. Agrega las paginas en `/project2/show`:
   - **VVeb** (lo que se toca en show): on/off, Freeze, Clear, Hue/Sat/Contrast, Zoom/Rotation/X/Y, Delaytime, Softness.
   - **VVebmodos** (ajustes): simetria (X/Y mirror, Reflect, Tile), movimiento (Spin, X/Y scroll, Scan), color y key (Colorize, Invert, Patchmode, Keytype).
5. Enlaza `show.par.Vveb*` → parametros internos del `.tox` por expresion.

## Control (como lo tenia Macario Martinez con el Beatstep CH11, pasado al MIDI Mix y al Stream Deck XL)
- **MIDI Mix, modo VVEB**: mientras la pestana VVEB de la UI esta abierta (hub → VVeb → *MIDI Mix filas 2-3*: con la pestana / siempre / nunca), las filas 2 y 3 de perillas dejan el visual y el FX y mueven el VVeb:
  - fila 2 (CC 17 21 25 29 47): Hue · Saturacion · Contraste · Width · Center
  - fila 3 (CC 18 22 26 30 48): Softness · Delay · Rotacion · X · Y
  Toma suave: la perilla no brinca el valor hasta pasar por donde esta. Al salir de la pestana regresan al visual / FX.
- **Stream Deck XL, pagina VVEB** (`control/gen_companion_gostream.py` la arma junto a SWITCHER): VVEB ON, Freeze, Clear, A/B, los interruptores de simetria / movimiento / color, Patch, Key y el modo MIDI Mix; en la tira y las perillas Hue · Delay · Zoom · Rotacion · X · Y (girar ±2 %, apretar = valor de fabrica). TD le manda a Companion las variables `vveb_*` (`/project1/lzx_vveb/vveb_ctl`) para que cada tecla diga como esta.

## En show
Un toque a **Vvebon** manda la salida por VVeb; apagar lo deja en dry sin retrasos. **Vvebclear** limpia el feedback (util cuando se queda saturado); **Vvebfreeze** congela el estado actual.

## Para que no este
Poner `"lzx_vveb": false` en `proyecto.json` → `"modulos"`. Desinstalar manual: borrar `/project1/lzx_vveb` y reconectar `color_final` de nuevo a `/project1/curcuitBending1/out1`.

## Futuro
Esta es la primera pieza de la familia `lzx_`. Siguientes candidatos: DreamWeaver, FKG3, Topogram, RGBbander (ver `_referencia/LZX/`).
