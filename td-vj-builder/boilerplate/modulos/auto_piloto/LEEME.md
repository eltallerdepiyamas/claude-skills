# auto_piloto

PILOTO AUTOMATICO + VIGIA DE VIDEO, para shows que corren **sin operador**. Apagado por default; ni siquiera se instala si no se pide.

## Usar
`proyecto.json` → `"modulos": {"auto_piloto": true}` y correr `armar.py` (o `modulos/instalar_proyecto.py`).

## Que instala (`builders/herramientas/setup_piloto.py`)
- `/project2/show/piloto`: `piloto_lib` (logica, de `builders/herramientas/piloto_lib.py`), `piloto_exec` (cada cuadro), pulsos, rendimiento y la salida reducida que mira el vigia.
- `/project2`: `piloto_b` + `piloto_cross` entre `switch2` y `level1` (el fundido entre dos visuales vivos).
- Paginas del hub: **Piloto** (encendido, ritmo, transicion) · **Repertorio** (un toggle y peso por canal de `BANCOS`, logo cada N, orden, excluir, deriva, registro) · **Vigia**.
- UI: pestana PILOTO en SHOW y chip AUTO en la barra (los pone `setup_ui.py`).

## Antes de un show sin operador
`revisar_visuales.py` (todos los pads con musica) y una noche con `noche.py` (soak: `control/soak_log.csv`, `control/piloto_log.txt`).

## Quitarlo
`modulos/auto_piloto/desinstalar.py`: reconecta `switch2 -> level1`, borra el COMP y las paginas, rehace la UI.
