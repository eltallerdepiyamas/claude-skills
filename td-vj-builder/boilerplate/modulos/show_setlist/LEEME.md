# show_setlist

SETLIST para conciertos con canciones (de Little Jesus · Metropolitan). En un evento de electronica no se instala.

## Usar
`proyecto.json` → `"modulos": {"show_setlist": true}` (y opcional `"setlist": ["Cancion 1 | bloque", ...]`) y correr `armar.py`.

## La lista
`control/setlist.txt`: una cancion por linea, en orden; opcional ` | bloque` (cualquier palabra). Cada bloque distinto toma un color de la paleta en el orden en que aparece. Se edita desde TD: hub → **Setlist** → *Editar setlist*; al guardar se recarga sola (y si cambio el numero de canciones, la UI se rehace sola). Si el archivo no existe, el instalador lo crea con `proyecto.json` → `setlist` o con un ejemplo.

## En la UI
- **Barra**: `● 03 / 28  LA LUNA · Sigue · Golden Choice` (el punto es el color del bloque) y el boton **Setlist**.
- **Columna SHOW**: con *Setlist* prendido, el panel con Anterior · cancion actual · Siguiente y la lista (clic = ir a esa cancion). Ocupa el mismo lugar que el panel de TITULOS (`show_titulos`): prender uno apaga el otro.

Solo informa en que cancion vamos; no cambia nada solo. A futuro: columnas extra (escena, camara) = cues por cancion.

## Quitarlo
`modulos/show_setlist/desinstalar.py` (no borra `control/setlist.txt`).
