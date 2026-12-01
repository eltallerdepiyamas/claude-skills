# ui_memorias

**Memorias por visual** (Issue #2): encuentras un punto bueno de un visual en el ensayo, lo guardas, y en el show regresas a él de un toque. Con **morph**, el visual pasa de como está a la memoria en 1, 2, 4 u 8 compases al BPM del show (para build-ups). Es lo que en Resolume serían los presets de un clip.

## Usar

1. `proyecto.json` → `"modulos": {"ui_memorias": true}` y `armar.py` (o a mano con `modulos.py`).
2. **show → Memorias** (también en AJUSTES > CONTROLES de la UI):

| Sección | Qué hace |
|---|---|
| MEMORIAS DEL VISUAL AL AIRE | **IR A 1-4**: el visual al aire va a esa memoria |
| GUARDAR | **Guardar en 1-4**: guarda como está ahorita el visual al aire |
| AJUSTES | **Transición**: corte (de golpe) · 1 · 2 · 4 · 8 compases · **Incluir la página Audio** (apagado: solo sliders y extras) |
| LECTURA | qué visual está al aire y qué memorias tiene (`[1 - 3 -]`), y si va un morph |

3. Stream Deck / MIDI: la tecla manda `/td/xl/elegir "MEMORIA|2"` (ir a la 2) o `"MEMORIAGUARDAR|2"` (guardar en la 2).

## Detalles

- Cada visual tiene sus 4 memorias. Se guardan al momento en `control/memorias.json` del show (por el nombre del visual), así que no dependen de guardar el `.toe` y se pueden copiar de un show a otro.
- Solo se mueven parámetros **constantes** de la página del visual (los 5 sliders y los extras). Lo que está ligado a otra cosa (expresión, export) no se toca. Bypass y Reset no se guardan.
- Durante el morph los números se mezclan suave; los menús y switches cambian a la mitad. Si mueves un slider a mano mientras tanto, el morph no se pelea con lo que ligaste.
- El BPM es el del show (detectado o TAP). Sin `audio_tempo`, 120.
- DESHACER (Ctrl+Z) también deshace una memoria.
