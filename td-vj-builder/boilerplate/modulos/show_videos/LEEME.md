# show_videos

Los VIDEOS del artista como un visual más, con su pestaña VIDEOS en la columna SHOW. Viene de ACHAL (Flow Fest 2026), donde el video del Morro Solar era el centro del show.

## Prender
1. `proyecto.json` → `"modulos": {"show_videos": true}`.
2. Opcional: `"videos": {"base": 5}` (qué base de VISUAL usa; sin esto toma la primera vacía) y `"videos_hap": "E:/MI_SHOW/HAP"` (los HAP pesan ~1.2 GB por minuto: disco local, fuera de Drive).
3. Correr `armar.py` (o `modulos/instalar_proyecto.py`).

## Usar
- Soltar los videos en `VIDEOS_ARTISTA/` (botón ABRIR CARPETA).
- CONVERTIR: ffmpeg los pasa a HAP 1920x1080 en segundo plano, uno a la vez (TD sigue andando). Un video cargado no se reconvierte: elige otro y vuelve a picar.
- Clic en el thumb = al aire.
- Videos muy largos (4K, 30 min): convertir a mano con ffmpeg a la carpeta de HAP con los mismos ajustes.

## Parámetros de la base
- 5 sliders: Intensity · Velocidad · Zoom · Tinte (0 original, 1 paleta) · Contraste. Extras: Grano · Golpe · Empuje · Pulsocolor · Calor · Ritmo.
- Pagina Videos: Clip al aire · **Empieza en (min)** (arranca y hace loop desde ahí).
- Audio: Audiotarget = Contraste con Audiomult 0.3 (con Intensity se quemaba). Audioreact apagado = sin audio.

Archivos: `instalar.py` (arma la base), `ui.py` (pestaña VIDEOS), shader `shaders/visuales/video.glsl`.
