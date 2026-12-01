# ia_recorte

**Recorta al artista de la cámara sin pantalla verde**, con IA (Robust Video Matting). Saca cabello y bordes suaves, no solo una silueta. Sirve para poner al artista encima de los visuales, darle un efecto solo a él (o solo al fondo) o hacer estelas de su silueta.

## Usar

1. Una vez por computadora, fuera de TD: `python control/preparar_ia.py` (onnxruntime + modelos en `D:/td_ia` o `C:/td_ia`, revisados con su huella). Antes de un show: `python control/preparar_ia.py --revisar`. `_recursos_td/ia` en Drive queda de respaldo: ahi los archivos grandes se cortaron (2026-12-01).
2. `proyecto.json` → `"modulos": {"ia_recorte": true}` y `armar.py` (o a mano con `modulos.py`).
3. **show → Recorte → Modo**. **Cámara (TOP)**: por default la Camara unica (`SLOT_UNICA`), la misma de las escenas SINGLE CAM. Lee cualquier TOP: capturadora, video o la cadena de la escena.
4. Salidas:
   - `op('/project2/ia_recorte/out1')`: MÁSCARA (640×360, blanco = persona).
   - `op('/project2/ia_recorte/out2')`: la cámara recortada, con alfa premultiplicado y a la resolución de la cámara (lista para un Over / Composite).

| Parámetro | Qué hace |
|---|---|
| Dureza del borde | 0 = suave (cabello), 1 = corte duro |
| Suavizado en el tiempo | quita temblor del borde (0.2 default) |
| Invertir | quita al artista y deja el fondo |
| Recortes por segundo | 15 default; más = borde más pegado al movimiento, pero menos GPU para TD |
| Estado | APAGADO · ARRANCANDO · GPU CORRIENDO · 10 por segundo · 23 ms |

## Rendimiento (RTX 2060, UI_LAB, 2026-12-01)

| Prendido | FPS de TD | Trabajo de TD por cuadro (mediana) |
|---|---|---|
| Nada | 30 | 18 ms |
| Solo recorte (sin límite, 26 por segundo) | 30 | 28 ms |
| Solo profundidad | 30 | 20 ms |
| Las dos, recorte sin límite | **20** (picos de 110 ms) | 32 ms |
| Las dos, recorte a 15 | 30 | 20 ms (p90 34 ms) |

Las dos IA comparten la GPU con TD: si se prenden juntas, el recorte no debe pasar de ~15 por segundo.

## Modo y escena (1.1)

| Modo | Que hace |
|---|---|
| Apagado | nada |
| **Automatico** (default) | el modelo espera cargado y la IA solo trabaja mientras su escena esta AL AIRE (no gasta GPU el resto del show) |
| Siempre | trabaja todo el tiempo (para usar `out1` en otro lado) |

Al instalarse construye su escena SINGLE CAM **SILUETA** (sobre la Camara unica, `SLOT_UNICA`). Contorno de luz, ecos de color y fondo plano / bandas / trama / camara oscura.
Si la IA aun no tiene imagen (cargando, apagada), la escena enseña la camara normal: nunca negro.

## Cómo funciona

Igual que `ia_profundidad`: la IA corre en un **proceso aparte** (`worker.py` con el `python.exe` de TD) y comparte una memoria con TD. Si truena, TD sigue y la reinicia a los 5 s; si TD se cierra, el proceso se apaga solo. RVM es recurrente (recuerda los cuadros anteriores y por eso el borde es estable): al cambiar de cámara, TD le dice que olvide.

La máscara llega ~2 cuadros después de la cámara. En movimientos rápidos puede verse un halo. Si molesta: retrasar la cámara 2 cuadros con un Cache TOP antes del Over.

Licencia del modelo: **GPL-3.0**. Se puede usar en los shows, pero no puede ir incluido si la plantilla se vende. Solo Windows por ahora (DirectML).

Log del proceso: `%TEMP%/td_ia_recorte.log`.
