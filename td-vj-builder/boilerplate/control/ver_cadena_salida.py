# de donde sale lo que se ve en SHOW: arbol hacia atras desde ndiout1 (todas las entradas, 10 niveles).
P1 = op('/project1')
vistos = set()


def arbol(o, nivel=0):
    if o is None or nivel > 10:
        return
    extra = ''
    if o.OPType == 'switchTOP':
        extra = ' index=%s' % o.par.index.eval()
    elif o.isCOMP and hasattr(o.par, 'On'):
        extra = ' On=%s' % o.par.On.eval()
    print('   ' * nivel + '<- %s (%s)%s' % (o.path, o.OPType, extra))
    if o.path in vistos:
        return
    vistos.add(o.path)
    ent = list(o.inputs)
    if o.OPType == 'inTOP' and not ent:            # entrada de un componente: sigue con lo que lo alimenta afuera
        c = o.parent()
        ins = sorted(c.findChildren(type=inTOP, depth=1), key=lambda t: t.nodeY, reverse=True)
        i = ins.index(o) if o in ins else 0
        ent = [c.inputs[i]] if i < len(c.inputs) else list(c.inputs[:1])
    elif o.OPType == 'outTOP' and o.parent().path == P1.path:
        pass
    for e in ent:
        arbol(e, nivel + 1)
    if o.isCOMP and o.OPType != 'containerCOMP':
        pass


arbol(P1.op('ndiout1'))
