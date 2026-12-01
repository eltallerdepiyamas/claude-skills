# show_titulos

TITULOS y CREDITOS encima de la salida (de Little Jesus · Metropolitan). Para conciertos, presentaciones o shows con invitados; en un set de electronica no se instala.

## Usar
`proyecto.json` → `"modulos": {"show_titulos": true}` y correr `armar.py`. Con `show_setlist` tambien, el titulo **Cancion** toma el nombre de la cancion actual.

## Como sale un titulo (dos pasos, para que nunca salga uno por accidente)
1. **Preparar**: en la UI (boton **Titulos** de la barra → panel) tocar Cancion, Texto libre, Creditos o uno de la lista. Se ve en el preview, en verde; NO sale.
2. **AL AIRE**: lo mete con su animacion (fundido, maquina de escribir, cortina, subir, corte); otro toque lo saca. En rojo mientras esta al aire, y el boton de la barra dice "Al aire".

## Archivos (se editan desde TD: hub → Titulos → Editar ...; al guardar se recargan solos)
- `control/titulos.txt`: una linea = un titulo; `GRANDE | chico`.
- `control/creditos.txt`: una carta por bloque (linea vacia = carta nueva); primer renglon el rol, los demas los nombres. `Nombre | rol` = carta en columnas. Salen por cartas o en roll.
Si no existen, el instalador crea ejemplos.

## Donde entra
`/project1`: lo que alimenta `color_final` → `titulos_sw` → `color_final`. Va antes del Master: BLACKOUT tambien apaga el titulo. Sin titulo al aire la red no se cocina. Si algo falla en la animacion, el titulo sale solo del aire.

## Quitarlo
`modulos/show_titulos/desinstalar.py` (no borra los .txt).
