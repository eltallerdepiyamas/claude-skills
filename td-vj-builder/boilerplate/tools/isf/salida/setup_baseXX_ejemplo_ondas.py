# setup_baseXX_ejemplo_ondas.py — FX "ejemplo_ondas" traducido de ISF (ejemplo_ondas.fs) con tools/isf/isf_a_td.py.
# Credito: El Taller de Piyamas (ejemplo para probar tools/isf/isf_a_td.py)
# Licencia: MIT
# REVISAR antes de usar: base (baseXX), que los 5 slots queden en orden de rol (intensidad · velocidad ·
# distorsion · color · firma) y los rangos. Los colores van a mano: la regla del rig es color de la PALETA.
import sys, importlib
LIB = project.folder + '/_lib'
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import rig, tdvj_core
importlib.reload(rig)
importlib.reload(tdvj_core)

CONFIG = dict(
    base='baseXX',
    shader='shaders/efectos/ejemplo_ondas.frag',
    five_slots=[
        ('Amount', 'amount', 0.0, 1.0, 0.5, 'Cantidad'),
        ('Speed', 'speed', 0.0, 4.0, 1.0, 'Velocidad'),
        ('Frequency', 'frequency', 1.0, 60.0, 12.0, 'Frecuencia'),
        ('Invert', 'invert_f', 0.0, 1.0, 0.0, 'Invertir'),
        ('Ulibre1', 'uLibre1', 0.0, 1.0, 0.0, 'Libre')
    ],
    signature_extras=[

    ],
    color_uniforms=[
        ('Tint', 'tint_rgb', (1.0, 0.4, 0.2))
    ],
)


def run():
    op('/project2/' + CONFIG['base']).allowCooking = True
    tdvj_core.build_effect(**CONFIG)


run()
