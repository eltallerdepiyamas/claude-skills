# slices_acabado

Lo que se agrego en sitio a `/project1/slices` (Corona Capital, 2026-11-21) y que led_slices / ledfx_* no traen.
Instalar AL FINAL (proyecto.json lo pone despues de auto_capa). Re-instalar led_slices o un ledfx_* lo borra: volver a
instalar este. Pasos (cada uno idempotente, ver instalar.py): logo sobre el solido, fundido de todos los efectos
(fade_lib, `Fadeseg`), `Fxint` (intensidad global), blanco de efectos al 70 %, techo de blancos (`Techo`, `Techorodilla`)
entre `mascara` y `out_slices`.
