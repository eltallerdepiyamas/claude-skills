# vig_watchdog

Si TouchDesigner **truena o se congela** en pleno show, se vuelve a abrir solo y regresa a lo que estaba al aire. Pensado para shows sin operador (`auto_piloto`), pero sirve en cualquiera.

## Usar

1. `proyecto.json` → `"modulos": {"vig_watchdog": true}` y correr `armar.py` (o instalarlo a mano con `modulos.py`).
2. En el hub: **show → Watchdog → ARMADO**.
3. **Abrir el vigilante**: botón de la misma página, o doble clic en `control/watchdog.bat` (en Mac: `python3 control/watchdog.py`). Es una ventana aparte que se queda abierta todo el show.
4. La lectura **Estado** dice si está VIGILANDO, ARMADO PERO SIN VIGILANTE o DESARMADO.

## Qué hace

| Pasa | El vigilante |
|---|---|
| TD se cierra sin avisar (truena) | Lo reabre con el `.toe` numerado más alto del show (el más reciente y completo) |
| TD congelado 30 s (sin latido) | Lo cierra a la fuerza y lo reabre |
| Cerraste TD tú (Archivo > Salir) o está desarmado | Nada |
| Ya van 3 reinicios en 15 min | Se rinde y lo dice: el problema está en el show, no en TD |

Al reabrir, 5 s después de abrir (después de VALORES AL ABRIR), regresa el visual, el FX, la escena y el MASTER que estaban al aire (**Al reabrir, regresar a lo que estaba al aire**, prendido por default).

Si el show tiene `ctl_celular` con **Avisos** prendido, el vigilante manda el aviso al cel por ntfy (TD ya no puede cuando truena) y TD avisa cuando regresa.

Todo queda en `control/watchdog_log.txt`.

## Cómo funciona

- TD (`/project2/vig_watchdog/latido`) escribe cada segundo `%TEMP%/td_latido.json`: armado, pid, .toe, carpeta, bin de TD, fps y lo que está al aire. Al salir normal escribe `salida: normal`.
- `control/watchdog.py` lo lee cada 2 s (Python normal, sin librerías extra). Al reabrir deja `td_retomar.json`; TD lo lee al arrancar y lo borra.
- El latido va a la carpeta temporal local, no a Google Drive.

## Probar

Con el vigilante abierto y ARMADO: en el Textport `import os; os._exit(1)` (simula que truena). En ~2 s el vigilante lo reabre; revisa el log.
