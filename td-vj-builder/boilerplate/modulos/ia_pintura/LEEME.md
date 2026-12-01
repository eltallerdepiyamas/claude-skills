# ia_pintura

**La cámara convertida en pintura con IA** (fast neural style): mosaico, caramelo, lluvia, cubista (Udnie) o puntillismo. Corre en un proceso aparte: si la IA truena, TD sigue al aire. Issue #19.

## Usar

1. Una vez por computadora, fuera de TD: `python control/preparar_ia.py` (onnxruntime + los 5 estilos con alto / ancho libres, en `D:/td_ia`). Solo los estilos, a mano: `modulos/ia_pintura/preparar_modelos.py`.
2. `proyecto.json` → `"modulos": {"ia_pintura": true}` y `armar.py` (o a mano con `modulos.py`).
3. **show → Pintura**: Modo · Cámara (TOP) · **Estilo** · Pinturas por segundo · Estado.
4. La escena **PINTURA** (SINGLE CAM) ya queda en el menú de escenas. Salida cruda: `op('/project2/ia_pintura/out1')` (640×360, estirada a la cámara).

| Slider de la escena | Qué hace |
|---|---|
| 1 Cuánta pintura | 0 = cámara · 1 = pintura completa |
| 2 Velocidad | qué tan rápido respira el trazo |
| 3 Trazo que se mueve | pinceladas que tiemblan (con el audio) |
| 4 Teñir con la paleta | tiñe con el Color del tinte |
| 5 Tinta en los bordes | línea oscura en los bordes, en el Color de la tinta |

Modo **Automático** (default): la IA solo trabaja con la escena PINTURA al aire; instalar el módulo no cambia lo que se ve.

## Rendimiento (RTX 2060)

~25 ms por imagen a 640×360 (DirectML). Default 15 pinturas por segundo para dejar GPU a TD. Con `ia_recorte` o `ia_profundidad` prendidos a la vez comparten la GPU: bajar Pinturas por segundo.

## Licencia

Modelos de `onnx/models` (Apache-2.0), entrenados con los ejemplos de PyTorch (BSD). Los modelos no van en el repo.
