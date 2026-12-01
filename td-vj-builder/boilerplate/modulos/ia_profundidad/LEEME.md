# ia_profundidad

**Profundidad desde una cámara normal**, con IA (Depth Anything V2 Small). Blanco = cerca, negro = lejos. Sirve para niebla, desplazamiento, partículas que salen del artista, recortar lo que está cerca, etc.

## Usar

1. Una vez por computadora, fuera de TD: `python control/preparar_ia.py` (onnxruntime + modelos en `D:/td_ia` o `C:/td_ia`, revisados con su huella). Antes de un show: `python control/preparar_ia.py --revisar`. `_recursos_td/ia` en Drive queda de respaldo: ahi los archivos grandes se cortaron (2026-12-01).
2. `proyecto.json` → `"modulos": {"ia_profundidad": true}` y `armar.py` (o instalar a mano con `modulos.py`).
3. **show → Profundidad → Modo**. **Cámara (TOP)**: por default la Camara unica (`SLOT_UNICA`), la misma de las escenas SINGLE CAM.
4. En un shader o escena: `op('/project2/ia_profundidad/out1')` (350×196, r16float; muestrear con filtro lineal).

| Parámetro | Qué hace |
|---|---|
| Suavizado en el tiempo | La IA da ~10 cuadros por segundo; esto la hace fluida (0 = nada, 0.3 default; mas = mas atrasada) |
| Contraste | 1 = normal; más = solo lo cercano queda blanco |
| Invertir | blanco = lejos |
| Estado | APAGADO · ARRANCANDO · GPU CORRIENDO · 10 por segundo · 80 ms |

## Modo y escena (1.1)

| Modo | Que hace |
|---|---|
| Apagado | nada |
| **Automatico** (default) | el modelo espera cargado y la IA solo trabaja mientras su escena esta AL AIRE (no gasta GPU el resto del show) |
| Siempre | trabaja todo el tiempo (para usar `out1` en otro lado) |

Al instalarse construye su escena SINGLE CAM **NIEBLA** (sobre la Camara unica, `SLOT_UNICA`). NIEBLA tambien usa el recorte si esta instalado (la profundidad va ~10 por segundo y dejaba una silueta fantasma).
Si la IA aun no tiene imagen (cargando, apagada), la escena enseña la camara normal: nunca negro.

## Cómo funciona (y por qué así)

La IA corre en un **proceso aparte** (`worker.py`, con el `python.exe` de TouchDesigner). TD y el proceso comparten una memoria (archivo en `%TEMP%`): TD escribe la imagen chica (350×196) y lee la profundidad. Así:

- **Si la IA truena, TD sigue al aire** y la vuelve a arrancar a los 5 s (probado matando el proceso).
- Si TD se cierra o se traba, el proceso se apaga solo a los 10 s.
- A TD le cuesta ~0.3 ms por cuadro (lectura diferida de la GPU).

Correrla DENTRO de TD (2026-12-01, DirectML en el proceso de TD) tumbó a TouchDesigner: no volver a hacerlo así.

Medido en la RTX 2060: 70-90 ms por imagen = ~10 por segundo, 300 MB de RAM. Solo Windows por ahora (DirectML); en Mac hace falta onnxruntime con CoreML.

Log del proceso: `%TEMP%/td_ia_profundidad.log`.
