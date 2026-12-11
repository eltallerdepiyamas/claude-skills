# ia_pose

**La pose del cuerpo del artista con IA** (MoveNet Lightning): 17 puntos (nariz, ojos, orejas, hombros, codos, muñecas, caderas, rodillas, tobillos) de **cualquier TOP** (capturadora, video), no solo webcams como MediaPipe. Además **las MANOS** (21 puntos por mano, dedo por dedo) y **la CARA** (478 puntos). Corre en un proceso aparte: si la IA truena, TD sigue al aire. Issue #11.

## Usar

1. Una vez por computadora, fuera de TD: `python control/preparar_ia.py` (onnxruntime + el modelo en `D:/td_ia/modelos/pose`).
2. `proyecto.json` → `"modulos": {"ia_pose": true}` y `armar.py` (o a mano con `modulos.py`).
3. La escena **ESQUELETO** (SINGLE CAM) queda en el menú de escenas. **show → Pose**: Modo · Cámara (TOP) · Estado.
4. Salidas para cualquier otra cosa:
   - `op('/project2/ia_pose/out1')`: TOP 17×1 `rgba32float` (r = u, g = v, b = confianza; coordenadas de la cámara, 0-1, abajo-izquierda como TD). En GLSL: `texelFetch(sTD2DInputs[n], ivec2(i, 0), 0)`.
   - `op('/project2/ia_pose/pose')`: CHOP con `nariz_u`, `nariz_v`, `nariz_c` … `tobillo_der_c` (para instancing, mover cosas con las manos, MIDI...) y los gestos de manos y cara (abajo).
   - `op('/project2/ia_pose/manos')`: TOP 21x2 `rgba32float` (renglón 0 = mano izquierda, 1 = derecha; r = u, g = v, b = confianza, a = profundidad). Puntos de MediaPipe Hands: 0 muñeca, 4 pulgar, 8 índice, 12 medio, 16 anular, 20 meñique.
   - `op('/project2/ia_pose/cara')`: TOP 478x1 (malla de MediaPipe Face Mesh: 1 punta de la nariz, 13/14 labios, 33/263 rabillos de los ojos, 468-477 iris).

## Manos y cara

**show → Pose → Manos / Cara**: Apagado · Automático (default: solo cuando hay al aire algo con tag `usa_ia_manos` / `usa_ia_cara`) · Siempre. No usan un detector: el recuadro sale de la pose (muñeca + codo, nariz + ojos) y, ya encontradas, se siguen con sus propios puntos. Los recortes giran y se hacen en la GPU (un ONNX de GridSample que arma el worker).

Gestos en el CHOP `pose` (0-1): `mano_izq_c` / `mano_der_c` (hay mano) · `mano_*_u`, `_v` (centro) · `mano_*_indice_u`, `_v` · `mano_*_pellizco` (pulgar con índice) · `mano_*_abierta` · `cara_c` · `cara_u`, `cara_v` (nariz) · `cara_boca` (abierta) · `cara_ojos` (abiertos).

Lo que aprendimos (2026-12-01):
- **Si hay cara lo decide la pose**: las dos salidas de "hay cara" del modelo de cara (conversión de PINTO) no sirven; con un recuadro vacío inventa una cara y dice que sí. La malla vale si su nariz cae en la nariz de la pose y su tamaño cuadra con esa cabeza.
- La cara de perfil sale aproximada (el modelo pone una cara de frente); de frente o tres cuartos cae bien.
- Siguiendo la cara, el giro y el tamaño se frenan (60 % del giro, ±10 % de tamaño por cuadro, amarrado a la cabeza de la pose): sin freno el error se suma cuadro a cuadro y la pierde.
- Si la mano o la cara brinca (corte de cámara), entra sin suavizar: si no, quedan puntos fantasma a medio camino.

| Slider de ESQUELETO | Qué hace |
|---|---|
| 1 Brillo del cuerpo de luz | que tanto brilla (respira con el audio) |
| 2 Velocidad | pulsos que corren por los huesos |
| 3 Huesos que ondulan | los huesos vibran como cuerda |
| 4 Teñir la cámara | tiñe la cámara con la paleta |
| 5 Modo | 0 esqueleto neón · 1 constelación · 2 aura (halos; manos y pies más grandes) |
| extras | Color de la luz · Oscurecer la cámara · Grosor · Confianza mínima · Suavizado de la pose · Poses por segundo · Retrasar la cámara para que empate |

Los cuatro últimos extras son de la IA y mandan sobre show → Pose con la escena al aire (`ia_escena.ligar`).

## Lo que ya usa la pose

- Escena **ESQUELETO** (este modulo).
- Visual **Estela del cuerpo** (`visuales/estela_cuerpo`, catalogo): el cuerpo pinta luz con estela, sin camara.
- FX **MANOS DE LUZ** (`builders/efectos_disponibles/setup_base28_manos_de_luz.py`): las manos pintan estelas encima de la camara.
- FX **FANTASMAS** (base30, feedback): el cuerpo deja una estela de video que se desvanece, flota y se tuerce, y envejece hacia el color 2 de la paleta. Estrobo = copias sueltas en lugar de estela continua.
- FX **RAYO ENTRE MANOS** (base31): arcos electricos entre las manos (o a la cabeza / al cuerpo).
- FX **CAMARA QUE SIGUE** (base32): camarografo virtual: zoom al artista, su cara en recuadro o pantalla dividida.
- FX **VIGILANCIA** (`setup_base27_vigilancia.py`, con manos y cara): 0 reconocimiento facial de CCTV (recuadros, malla, escaneo, esqueleto de las manos) · 1 hilos de luz entre los dedos de las dos manos · 2 máscara de neón de la cara con rayos de la boca abierta · 3 censura (barra negra en los ojos y la cara pixeleada) · 4 ventana (marco con los dedos de las dos manos: adentro zoom tenido; una mano = lupa).

FX nuevo con la pose: `fx_pose.conectar(comp, 'Nombre')` despues de `build_effect` (camara retrasada en la entrada 0, pose en la 1). Con manos y cara: `fx_pose.conectar(comp, 'Nombre', entradas=('manos', 'cara'))` (manos en la 1, cara en la 2; el GLSL TOP acepta 3 entradas).

Los FX de camara retrasan la camara lo que tarda la pose (`ia_pose.retraso()`), igual que la escena. Al volver al aire el retraso arranca en 0 y sube conforme el Cache TOP se llena (`retraso_de(me)`): fuera del aire no se cocina y guardaba cuadros viejos, que salian un instante al cambiar de FX (2026-12-01). Las estelas de feedback (MANOS DE LUZ, FANTASMAS) arrancan en negro (`fx_pose.limpiar_al_volver`).

Un visual o FX que use la pose lleva el tag `usa_ia_pose`: en Modo Automatico la IA trabaja mientras esta al aire
(escena, visual en `switch2` o FX en `switch23`). La pose llega como `/project2/ia_pose/out1` (TOP 17x1).

## Calibrar en el venue

show → Pose → **CALIBRAR**, con el artista enfrente de la cámara y el visual que usa la pose al aire (o Modo / Manos / Cara en *Siempre*):

1. **Ver puntos**: encima de la SALIDA (también sale por NDI / Spout) se dibuja lo que ve la IA: cuerpo amarillo, mano izquierda verde, derecha azul, cara magenta; cruz al centro y marco. Lo mismo hace `/project2/ia_pose/vista`, que entra a `/project1/test_switch` como entrada 2 (`cal_puntos`). Apagado no se cocina.
2. **Retraso: ajuste** (cuadros): si el dibujo va antes o después que el artista. Se suma a lo medido; total entre 0 y 8.
3. **Mover / Escala / Espejo**: si la SALIDA no muestra la cámara entera (recorte, otra lente) o sale volteada. Se aplica al leer (`ia_lib.puntos()`, `manos()`, `cara()`, el CHOP y los TOPs): todo lo que usa la pose se mueve junto.
4. **Suavizado** por separado de cuerpo, manos (0.25) y cara (0.4): más alto = más quieto, pero más atrás.
5. Apagar **Ver puntos** antes del show. Click derecho → *Reset* en cada parámetro regresa a fábrica.

En LECTURA, **GPU CARGADA** = menos de 20 poses por segundo: el visual o las cámaras le quitan GPU a la IA. Bajar el visual o Poses por segundo. Con manos y cara, el visual pesado del lab subió las manos y la cara de ~5 a ~70 ms.

## Rendimiento (RTX 2060, 2026-12-01)

~2.6 ms por pose (DirectML), 22-30 poses por segundo; manos y cara +3-7 ms en el mismo proceso (no en el de TD); el FX VIGILANCIA ~3 ms de GPU a 1080p; la escena ~0.4 ms de GPU; TD a 30 fps. La pose llega ~2 cuadros tarde: **Retrasar la cámara para que empate** (en la escena y en show → Pose, prendido por default) retrasa la cámara de la escena esos cuadros medidos (`out3`, tope 5) y el esqueleto cae encima. El suavizado agrega un poco más de atraso en movimientos rápidos.

## Licencia

MoveNet (Google, Apache-2.0), conversión ONNX de PINTO_model_zoo (MIT). Manos: MediaPipe Hands (Apache-2.0) de OpenCV Zoo. Cara: MediaPipe Face Mesh V2 (Apache-2.0), conversión de PINTO. Los modelos no van en el repo (`control/preparar_ia.py`).
