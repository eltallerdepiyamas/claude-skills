# desencimar_project2.py — quita los nodos ENCIMADOS de /project2 (regla de acomodo del usuario; Issue #13).
# Para cada par encimado mueve el mas chico (el que no es el visor grande) hacia ABAJO hasta un lugar libre, en su
# misma columna; asi no salta a otra zona. No toca recuadros (annotate) ni nodos que no se enciman.
# Lo corren armar.py y actualizar_boilerplate.py al final, antes de recuadros_project2.py (que redibuja los recuadros).
# Revisar despues con la herramienta MCP ver_red.
R = op('/project2')
MARGEN = 20
nodos = [o for o in R.children if o.OPType != 'annotateCOMP']


def caja(o):
    return (o.nodeX, o.nodeY, max(o.nodeWidth, 40), max(o.nodeHeight, 30))


def tocan(a, b):
    ax, ay, aw, ah = caja(a)
    bx, by, bw, bh = caja(b)
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


movidos = []
for _ in range(200):                                  # tope de seguridad
    par = next(((a, b) for i, a in enumerate(nodos) for b in nodos[i + 1:] if tocan(a, b)), None)
    if par is None:
        break
    a, b = par
    chico = a if a.nodeWidth * a.nodeHeight < b.nodeWidth * b.nodeHeight else b
    grande = b if chico is a else a
    # primero A LA DERECHA en la misma fila (las filas de knobs / pads son horizontales: bajar lo metia en otra zona)
    x0, y0 = chico.nodeX, chico.nodeY
    chico.nodeX = grande.nodeX + grande.nodeWidth + MARGEN
    pasos = 0
    while any(o is not chico and tocan(chico, o) for o in nodos) and pasos < 6:
        chico.nodeX += chico.nodeWidth + MARGEN
        pasos += 1
    donde = 'a la derecha de'
    if any(o is not chico and tocan(chico, o) for o in nodos):      # la fila esta llena: abajo
        chico.nodeX, chico.nodeY = x0, grande.nodeY - chico.nodeHeight - MARGEN
        while any(o is not chico and tocan(chico, o) for o in nodos):
            chico.nodeY -= chico.nodeHeight + MARGEN
        donde = 'debajo de'
    movidos.append('%s (%s %s)' % (chico.name, donde, grande.name))

# zonas que quedan pegadas aunque sus nodos no se enciman: el recuadro lleva margen + titulo (recuadros_project2.py)
# y se montan. (de abajo, de arriba): el de abajo baja hasta dejar el espacio de los dos recuadros.
ESPACIO = 2 * 30 + 50 + 30
for abajo, arriba in (('control_p1', 'audio'),):
    a, b = R.op(abajo), R.op(arriba)
    if a is not None and b is not None and a.nodeY + a.nodeHeight + ESPACIO > b.nodeY and a.nodeX < b.nodeX + b.nodeWidth and b.nodeX < a.nodeX + a.nodeWidth:
        a.nodeY = b.nodeY - a.nodeHeight - ESPACIO
        movidos.append('%s (mas abajo de %s: sus recuadros se encimaban)' % (abajo, arriba))
print('[ok] desencimar /project2: %d movidos%s' % (len(movidos), (': ' + ', '.join(movidos)) if movidos else ''))
