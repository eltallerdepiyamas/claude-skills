# etiquetas_cortas.py — etiquetas de parametros cortas en los paneles de VISUAL / ESCENA / FX (2026-12-02, pedido del
# usuario: "no se ve el slider del parametro"). El panel de parametros de TD hace la columna de etiquetas tan ancha
# como la etiqueta MAS LARGA de la pagina: una sola como "5 Modo (0 vigilancia · 1 hilos · 2 mascara ...)" deja todos
# los sliders de ese panel en un pedacito. Aqui: etiqueta > MAX letras -> se corta en " (" o en " · " / " - " y el texto
# completo pasa a la ayuda del parametro (se ve al dejar el mouse encima). Lo original se guarda en la base
# (store 'etiquetas_largas'): idempotente, y ETIQUETAS_LARGAS = True las regresa. La corre setup_ui.py.
# Para visuales nuevos: escribir la etiqueta corta desde el builder (la explicacion va en help).
MAX = 22
try:
    ETIQUETAS_LARGAS
except NameError:
    ETIQUETAS_LARGAS = False


def corta(t):
    if len(t) <= MAX:
        return t
    for sep in (' (', ' · ', ' - ', ', ', ': '):
        if sep in t:
            c = t.split(sep)[0].strip()
            if 0 < len(c) <= MAX:
                return c
    return t                     # sin donde cortar: se queda entera (un texto nunca se corta a media palabra)


def bases():
    P2 = op('/project2')
    out = [b for b in P2.findChildren(type=COMP, depth=1) if b.name.startswith('base')]
    for b in list(out):
        out += [c for c in b.findChildren(type=COMP, depth=2) if c.name.startswith('layout_')]
    return out


cambios = 0
for b in bases():
    guard = dict(b.fetch('etiquetas_largas', {}, search=False))
    for p in b.customPars:
        if p.style == 'Header':
            continue
        if ETIQUETAS_LARGAS:
            if p.name in guard:
                p.label = guard.pop(p.name)
                cambios += 1
            continue
        larga = guard.get(p.name, p.label)
        c = corta(larga)
        if c != larga:
            guard[p.name] = larga
            if p.label != c:
                p.label = c
                cambios += 1
            if not p.help or p.help == larga or larga not in p.help:
                p.help = larga + (('\n' + p.help) if p.help and p.help != larga else '')
        elif p.name in guard:                  # ya no se corta (regla cambiada): regresa la original
            p.label = guard.pop(p.name)
            cambios += 1
    if guard:
        b.store('etiquetas_largas', guard)
    else:
        b.unstore('etiquetas_largas')
print('[ok] etiquetas cortas (max %d letras) en los paneles: %d %s' % (MAX, cambios, 'regresadas' if ETIQUETAS_LARGAS else 'cambiadas'))
