# Catalogo de visuales: un paquete por visual

Cada visual de la plantilla vive en `visuales/<nombre>/` y se copia ENTERO de una carpeta a otra (plantilla <-> show).
Como usarlo (escoger, agregar, traer de un show, ms de GPU, hoja de contacto): `docs/visuales.md`.

```
visuales/<nombre>/
  visual.json    ficha (abajo)
  setup.py       el builder, sin base fija: usa BASE (lo pone el builder de builders/visuales/)
  <nombre>.glsl  shader(s); setup.py los nombra como 'visuales/<nombre>/<archivo>'
  thumb.jpg      320x180 (visuales/fotos.py + visuales/hoja.py); el unico .jpg que va a git
```

`builders/visuales/setup_baseN_<nombre>.py` = dos lineas que corren `visuales/<nombre>/setup.py` con `BASE='baseN'`. Lo escribe `colocar.py` (la primera linea lleva la marca `[catalogo] colocado desde visuales/<nombre>`). **Se edita el paquete, nunca ese archivo.** Un builder sin la marca es de un show (a mano) y nadie lo toca.

## visual.json

| Campo | Que es |
|---|---|
| `nombre` | igual a la carpeta; asi se pide en `proyecto.json` |
| `titulo` · `descripcion` | lo que ve el cliente en la hoja de contacto (una linea) |
| `mood` · `tags` | para el filtro (`proyecto.json -> visuales -> filtro -> tags` busca en los dos) |
| `sliders` | los 5 en orden de rol: intensidad · velocidad · distorsion · color · firma (`rol`, `nombre`, `uniform`, `min`, `max`, `default`, `hace`). Lo que pase de 5 son extras: viven en `setup.py` |
| `audio` | true si el shader usa `u_bass` / `u_low` / `u_mid` / `u_high` / `u_kick` |
| `feedback` | true si lee el cuadro anterior |
| `led` · `led_nota` | si se lee bien en pantalla LED (contraste, nada de lineas de 1 px) y por que |
| `licencia` | regla 8 de `modulos/LEEME.md`: nada no comercial; GPL no va en una plantilla que se venda; sin licencia = preguntar |
| `show` | de que show salio |
| `requiere` | lo que el paquete no trae: `.tox`, videos, funciones de un `_lib` propio |
| `gpu_ms` | `{"<COMPU>": {"ms", "total_ms", "fps", "fecha", "td", "lab"}}`: lo llena `costo_gpu.py` con la prueba de humo. `ms` = lo que cuesta la base sola |

## Reglas
1. Contrato de visuales de `CLAUDE.md`: 5 sliders en orden de rol + pagina Audio; el color sale de la paleta; ruido de `shaders/lib` (nada de `fract(sin(...))`).
2. Instalar un paquete no cambia otra base: `colocar.py` solo vacia las bases que el mismo habia llenado.
3. Un paquete nuevo o cambiado se prueba en un LAB (`docs/visuales.md`), con foto y ms, antes de subirlo a la plantilla.
