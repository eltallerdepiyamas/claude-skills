# lugar_modulo.py — donde va un modulo que vive en /project2 (regla de acomodo del usuario, 2026-12-01).
# Fila de MODULOS a la derecha de AUDIO, uno tras otro; recuadros_project2.py le dibuja 'zona_modulos'.
# Uso en un instalar.py:
#   exec(open(project.folder + '/modulos/lugar_modulo.py', encoding='utf-8').read())
#   lugar_modulo(C)
# Solo mueve un COMP recien creado (en 0, 0): si ya lo acomodaron a mano, se respeta. Si su nombre no es ia_* / vig_*,
# agregar su patron a 'zona_modulos' en builders/herramientas/recuadros_project2.py.
import re as _re


def lugar_modulo(C, patron=r'ia_\w+|vig_\w+'):
    R = C.parent()
    if (C.nodeX, C.nodeY) != (0, 0):
        return
    a = R.op('audio')
    x0 = (a.nodeX + a.nodeWidth + 250) if a is not None else 0
    otros = [o for o in R.children if o is not C and _re.fullmatch(patron, o.name) and (o.nodeX, o.nodeY) != (0, 0)]
    C.nodeX = max([x0] + [o.nodeX + o.nodeWidth + 60 for o in otros])
    C.nodeY = a.nodeY if a is not None else 0
