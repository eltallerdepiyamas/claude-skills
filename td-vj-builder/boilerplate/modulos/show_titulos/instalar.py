# ─────────────────────────────────────────────────────────────
# show_titulos — TITULOS y CREDITOS encima de la salida · hub /project2/show, pestaña "Titulos"
# Modulo del boilerplate (de Little Jesus · Metropolitan, builders/herramientas/setup_titulos.py del show).
#
# Dos pasos, para que nunca salga uno por accidente:
#   1. PREPARAR  elegir el titulo (menu Titulo, o la lista de la UI). Se ve en el preview, NO sale.
#   2. AL AIRE   lo mete con su animacion; otra vez lo saca.
# Que se puede preparar:
#   · CANCION ACTUAL   el nombre de la cancion del setlist (sigue sola al avanzar el setlist)
#   · TEXTO LIBRE      lo que se escriba en "Texto libre" (GRANDE | chico)
#   · CREDITOS         el bloque completo de control/creditos.txt, por cartas o en roll
#   · la lista         control/titulos.txt: una linea = un titulo; " | " separa renglon grande y chico
# Los .txt se editan desde TD (pulsos "Editar ...") y al guardar se recargan solos.
#
# Donde entra en la señal: /project1 · out1 -> titulos_sw -> color_final. Va ANTES del Master a negro:
# el BLACKOUT tambien apaga el titulo. Sin titulo al aire el switch deja pasar la imagen directa y la red
# de titulos ni se cocina (costo cero). Si algo falla en la animacion, el titulo sale solo del aire.
#
# Nodos: /project2/show/titulos (todo adentro) · /project1/titulos_in · /project1/titulos_sw.
# Shader: shaders/master/titulos.frag. La UI la pone modulos/show_titulos/ui.py (boton TITULOS y su panel).
# No graba: las grabaciones de ensayo salen de master_visuales, antes de los titulos.
# CANCION ACTUAL necesita show_setlist; sin el, ese titulo sale vacio (lo demas funciona).
#
# Idempotente: conserva lo que este puesto en la pestaña. Quitar: modulos/show_titulos/desinstalar.py
# ─────────────────────────────────────────────────────────────
import os

QUITAR = False
PLANTILLAS = {
    'control/titulos.txt': '''# TITULOS del show — una linea = un titulo. Se eligen en la UI (boton TITULOS) o en la pestaña
# Titulos del hub; elegir solo lo PREPARA (se ve en el preview): sale hasta tocar AL AIRE.
#
#   RENGLON GRANDE | renglon chico        (el " | " y el renglon chico son opcionales)
#
# Lineas vacias y las que empiezan con # no cuentan. Al guardar se recarga solo.
# Las canciones no van aqui: "CANCION ACTUAL" toma el nombre del setlist (modulo show_setlist).
# La UI muestra los primeros 12; del 13 en adelante se eligen en el menu "Titulo preparado" del hub.

Invitado especial | en vivo
Gracias | buenas noches
''',
    'control/creditos.txt': '''# CREDITOS del show — una CARTA por bloque; una linea vacia = carta nueva.
#   primer renglon  = el rol (sale chico) · los demas = los nombres (salen grandes, uno por renglon)
#   una carta de un solo renglon sale grande (sirve para "GRACIAS" o el nombre del artista)
#   CARTA EN COLUMNAS: renglones "Nombre | rol" -> nombre grande y rol chico debajo; "Crew | 4" fija 4 columnas.
# Las lineas que empiezan con # no cuentan. Al guardar se recarga solo.

Artista

Visuales
Nombre Apellido

Gracias
''',
}


def plantillas():
    hechos = []
    for rel, texto in PLANTILLAS.items():
        ruta = project.folder + '/' + rel
        if not os.path.exists(ruta):
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            with open(ruta, 'w', encoding='utf-8') as f:
                f.write(texto)
            hechos.append(rel)
    return hechos
TAG = 'tdvj_titulos'
SHADER = 'shaders/master/titulos.frag'
FUENTES = ('Helvetica Neue', 'Helvetica', 'Inter', 'Arial')        # la primera que este instalada = la de fabrica

LIB = r'''# titulos_lib — titulos y creditos (lo escribe builders/herramientas/setup_titulos.py; no editar aqui)
import os

FIJOS = (('cancion', 'CANCION ACTUAL (setlist)'), ('libre', 'TEXTO LIBRE'), ('creditos', 'CREDITOS (bloque completo)'))
COLORES = {'crema': (0.93, 0.91, 0.86), 'amarillo': (0.96, 0.76, 0.06), 'verde': (0.09, 0.53, 0.36),
           'azul': (0.10, 0.33, 0.78), 'rojo': (0.87, 0.12, 0.13), 'negro': (0.06, 0.06, 0.07), 'blanco': (1.0, 1.0, 1.0)}
ANIMS = ('fundido', 'maquina', 'cortina', 'subir', 'corte')
RESPALDO = ('Helvetica Neue', 'HelveticaNeue', 'Helvetica', 'Inter', 'Arial', 'Verdana')   # si falta la fuente elegida
CANALES = ('activo', 'fase', 'fondo', 'modo', 'anim', 'cr', 'cg', 'cb', 'sombra', 'radio',
           'ax0', 'ay0', 'ax1', 'ay1', 'bx0', 'by0', 'bx1', 'by1', 'rx', 'ry', 'rw', 'rh',
           'clave', 'pfondo', 'pradio')
SEP = ' || '          # varios renglones dentro de una celda de la tabla
CRED_CHICO = 0.5      # en una carta de creditos, el rol va a la mitad del tamano de los nombres
ROLL_CHICO = 0.6      # el roll usa una sola medida: esta fraccion del tamano de los creditos
COL_SEG = 0.7         # segundos extra por persona en una carta en columnas
CARTA_PAUSA = 0.25    # segundos sin letras entre carta y carta
FONDO_SEG = 0.8       # segundos en que el fondo de los creditos entra y se va
TOPE_ROLL = 8192      # alto maximo de la textura del roll (px)


def S():
    return parent().parent()            # /project2/show


def est():
    e = parent().fetch('est', None, search=False, storeDefault=False)
    if not isinstance(e, dict):
        e = {'estado': 'fuera'}
        parent().store('est', e)
    return e


def _pv(i):
    c = op('estado')
    p = getattr(c.par, 'const%dvalue' % i, None)
    return p if p is not None else getattr(c.par, 'value%d' % i)


def canal(nombre, v):
    _pv(CANALES.index(nombre)).val = v


def lee(nombre):
    return _pv(CANALES.index(nombre)).eval()


def _ro(nombre, valor):
    """Escribe un parametro de solo lectura del hub (Preparado / Al aire ahora)."""
    p = getattr(S().par, nombre, None)
    if p is None or p.eval() == valor:
        return
    p.readOnly = False
    p.val = valor
    p.readOnly = True


# ───────── archivos ─────────
def _lineas(dat, archivo):
    d = op(dat)
    crudo = d.text if d is not None else ''
    if not crudo.strip():
        try:
            with open(project.folder + '/' + archivo, encoding='utf-8') as f:
                crudo = f.read()
        except Exception as x:
            debug('titulos: no pude leer ' + archivo + ': ' + str(x))
    return crudo.lstrip(chr(0xfeff)).splitlines()


def cargar():
    """control/titulos.txt -> tabla `lista` · control/creditos.txt -> tabla `cartas`. Rehace el menu Titulo."""
    t = op('lista')
    t.clear()
    t.appendRow(['n', 'grande', 'chico'])
    n = 0
    for l in _lineas('titulos_txt', 'control/titulos.txt'):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        partes = [x.strip() for x in l.split('|')]
        if not partes[0]:
            continue
        n += 1
        t.appendRow([n, partes[0], SEP.join([x for x in partes[1:] if x])])
    c = op('cartas')
    c.clear()
    c.appendRow(['n', 'cabeza', 'cuerpo'])
    k, bloque = 0, []
    for l in _lineas('creditos_txt', 'control/creditos.txt') + ['']:
        l = l.strip()
        if l.startswith('#'):
            continue
        if l:
            bloque.append(l)
            continue
        if bloque:
            k += 1
            cab, cuerpo = ('', bloque) if len(bloque) == 1 else (bloque[0], bloque[1:])
            c.appendRow([k, cab, SEP.join(cuerpo)])
            bloque = []
    p = S().par.Titulo
    actual = p.eval()
    nombres = [a for a, _ in FIJOS] + ['t%d' % i for i in range(1, n + 1)] + ['c%d' % i for i in range(1, k + 1)]
    p.menuNames = nombres
    p.menuLabels = ([b for _, b in FIJOS] + ['%02d  %s' % (i, etiqueta(i)) for i in range(1, n + 1)]
                    + ['CARTA %d  %s' % (i, (c[i, 'cabeza'].val or c[i, 'cuerpo'].val).split('|')[0].strip())
                       for i in range(1, k + 1)])
    p.val = actual if actual in nombres else 'cancion'
    preparar()
    return n, k


def vigilar():
    """Si cambio el texto de alguno de los .txt (edicion en TD o recarga del archivo), rehace las tablas."""
    txt = (op('titulos_txt').text, op('creditos_txt').text)
    if txt != parent().fetch('visto', None, search=False, storeDefault=False):
        parent().store('visto', txt)
        cargar()


def total():
    return max(op('lista').numRows - 1, 0)


def ncartas():
    return max(op('cartas').numRows - 1, 0)


def etiqueta(i):
    t = op('lista')
    i = int(i)
    if not (1 <= i < t.numRows):
        return ''
    g, c = t[i, 'grande'].val, t[i, 'chico'].val
    return g + ('  ·  ' + c.replace(SEP, ' / ') if c else '')


def rgb(clave):
    """Color de un boton de la UI: rojo = al aire · verde = preparado · gris = los demas."""
    nombres = list(S().par.Titulo.menuNames)
    i = nombres.index(clave) if clave in nombres else -2
    if op('estado')['activo'] > 0 and int(op('estado')['clave']) == i:
        return (0.85, 0.10, 0.10)
    if S().par.Titulo.eval() == clave:
        return (0.10, 0.55, 0.28)
    return (0.20, 0.20, 0.22)


# ───────── que dice cada titulo ─────────
def _partir(txt):
    partes = [x.strip() for x in str(txt).split('|')]
    return partes[0], chr(10).join([x for x in partes[1:] if x])


def carta(i):
    t = op('cartas')
    i = int(i)
    if 1 <= i < t.numRows:
        cuerpo = t[i, 'cuerpo'].val.replace(SEP, chr(10))
        return (t[i, 'cabeza'].val, cuerpo, 'columnas' if '|' in cuerpo else 'carta')
    return ('', '', 'carta')


def _cols(cab, cuerpo):
    """Carta en columnas -> (encabezado, [(nombre, rol)], columnas). `Encabezado | 3` fija las columnas."""
    partes = [x.strip() for x in cab.split('|')]
    ncol = next((int(x.split()[0]) for x in partes[1:] if x and x.split()[0].isdigit()), 0)
    items = []
    for l in cuerpo.split(chr(10)):
        q = [x.strip() for x in l.split('|')]
        if q[0]:
            items.append((q[0], ' / '.join([x for x in q[1:] if x])))
    n = len(items)
    if ncol < 1:
        ncol = 1 if n < 2 else (2 if n <= 4 else 3)
    return partes[0], items, max(1, min(ncol, n, 6))


def contenido(clave=None):
    """(arriba, abajo, tipo) de un titulo; sin `clave`, el preparado.
    tipo 'titulo' = arriba grande · abajo chico      tipo 'carta' = arriba chico (rol) · abajo grande (nombres)"""
    s = S()
    clave = clave or s.par.Titulo.eval()
    if clave == 'cancion':
        sl = s.op('setlist_lib')
        nom = ''
        if sl is not None and getattr(s.par, 'Cancion', None) is not None:
            nom = sl.module.nombre(s.par.Cancion.eval())
        sub = s.par.Titcancionsub.eval().strip()
        if nom.endswith(')') and '(' in nom:          # una nota entre parentesis del setlist baja al renglon chico
            nom, _, nota = nom[:-1].rpartition('(')
            sub = sub or nota.strip()
        return (nom.strip(), sub, 'titulo')
    if clave == 'libre':
        g, c = _partir(s.par.Titulolibre.eval())
        return (g, c, 'titulo')
    if clave == 'creditos':
        return carta(1)
    if clave.startswith('c') and clave[1:].isdigit():       # una carta de los creditos, sola, como titulo
        return carta(int(clave[1:]))
    if clave.startswith('t') and clave[1:].isdigit():
        t = op('lista')
        i = int(clave[1:])
        if 1 <= i < t.numRows:
            return (t[i, 'grande'].val, t[i, 'chico'].val.replace(SEP, chr(10)), 'titulo')
    return ('', '', 'titulo')


def _resumen(a, b):
    return a + ('  |  ' + b.replace(chr(10), ' / ') if (a and b) else b.replace(chr(10), ' / ') if b else '')


# ───────── letras: fuente, medida y lugar ─────────
def _fuente(t):
    s = S()
    arch = s.par.Titfuentearchivo.eval().strip()
    if arch:
        ruta = arch if os.path.isabs(arch) else project.folder + '/' + arch
        if not os.path.isfile(ruta):
            arch = ''             # un archivo que no existe dejaria la pantalla sin letras: se usa la fuente del menu
    t.par.fontfile = arch
    f = s.par.Titfuente.eval()
    menu = t.par.font.menuNames
    if f not in menu:             # la fuente elegida no esta en ESTA computadora: sin esto el texto sale vacio
        f = next((x for x in RESPALDO if x in menu), menu[0] if len(menu) else f)
    if t.par.font.eval() != f:
        t.par.font = f
    t.par.bold = False
    tf = getattr(t.par, 'typeface', None)       # peso / estilo: cada tipografia trae los suyos
    if tf is not None and len(tf.menuNames):
        tf.val = _peso(list(tf.menuNames))


def fuentes():
    """El menu de tipografias del hub = las que tiene ESTA computadora (cambia de una maquina a otra)."""
    menu = list(op('prep_a').par.font.menuNames)
    pf = S().par.Titfuente
    if menu and list(pf.menuNames) != menu:
        pf.menuNames = pf.menuLabels = menu


def _peso(nombres):
    quiero = S().par.Titpeso.eval()
    if quiero in nombres:
        return quiero
    return next((x for x in ('Bold', 'Medium', 'Regular') if x in nombres), nombres[0])


def pesos():
    """Pone en el menu "Peso" del hub los que trae la tipografia elegida."""
    t = op('prep_a')
    _fuente(t)
    tf = getattr(t.par, 'typeface', None)
    nombres = list(tf.menuNames) if tf is not None else []
    q = S().par.Titpeso
    if nombres:
        q.menuNames = q.menuLabels = nombres
        if q.eval() not in nombres:
            q.val = _peso(nombres)


def _mide(t, txt):
    """(ancho, alto) en px de `txt` (uno o varios renglones) con la fuente y el tamano que tiene `t`."""
    if not txt:
        return (0.0, 0.0)
    ls = txt.split(chr(10))
    w = max(t.evalTextSize(l or ' ')[0] for l in ls)
    h1 = t.evalTextSize('Hg')[1]
    hm = t.evalTextSize(txt)[1]
    h = hm if hm > h1 * (len(ls) - 0.5) else h1 * len(ls) + 0.10 * h1 * (len(ls) - 1)
    return (w, h)


def componer(cad, arriba, abajo, tipo, escribir=None):
    """Escribe los dos Text TOP de la cadena `cad` ('prep' = preparado · 'aire' = al aire): textos, tamanos y lugar.
    `escribir` = cuantas letras van tecleadas (maquina de escribir); None = el texto completo.
    Devuelve (caja de arriba, caja de abajo, radio de la sombra): cajas en UV, radio en fraccion del alto."""
    s = S()
    W, H = float(s.par.W), float(s.par.H)
    if s.par.Titmayus.eval():
        arriba, abajo = arriba.upper(), abajo.upper()
    if tipo == 'columnas':
        return _componer_cols(cad, arriba, abajo)
    for t in (op(cad + '_a'), op(cad + '_b')):
        t.par.specdat = ''
    g = (s.par.Tittamano.eval() if tipo == 'titulo' else s.par.Credtamano.eval()) * H
    pa, pb = (g, g * s.par.Titchico.eval()) if tipo == 'titulo' else (g * CRED_CHICO, g)
    pos = s.par.Titposicion.eval()
    hx = 'left' if pos.endswith('izq') else ('right' if pos.endswith('der') else 'center')
    vy = 'center' if pos == 'centro' else ('top' if pos.startswith('sup') else 'bottom')
    m = s.par.Titmargen.eval() * H
    esp = s.par.Titespaciado.eval()
    ta, tb = op(cad + '_a'), op(cad + '_b')
    med = []
    for t, txt, px in ((ta, arriba, pa), (tb, abajo, pb)):
        _fuente(t)
        t.par.fontsizex = px
        t.par.trackingx = esp * px
        med.append(_mide(t, txt))
    ancho = max(med[0][0], med[1][0])
    maxw = (W - 2 * m) if hx != 'center' else W * 0.94
    k = min(1.0, maxw / ancho) if ancho > 0 else 1.0
    if k < 1.0:                           # no cabe a lo ancho: se achica todo el titulo parejo
        pa, pb = pa * k, pb * k
        for t, px in ((ta, pa), (tb, pb)):
            t.par.fontsizex = px
            t.par.trackingx = esp * px
        med = [(w * k, h * k) for w, h in med]
    hueco = 0.20 * max(pa, pb) if (arriba and abajo) else 0.0
    alto = med[0][1] + hueco + med[1][1]
    techo = {'center': H / 2 + alto / 2, 'top': H - m, 'bottom': m + alto}[vy] + s.par.Titajustey.eval() * H
    ax = {'center': W / 2, 'left': m, 'right': W - m}[hx] + s.par.Titajustex.eval() * W
    cursor = bool(s.par.Titcursor.eval())
    cajas = []
    y = techo
    for t, txt, px, (w, h), ini in ((ta, arriba, pa, med[0], 0), (tb, abajo, pb, med[1], len(arriba))):
        cy = y - h / 2
        x0 = {'center': ax - w / 2, 'left': ax, 'right': ax - w}[hx]
        ver, fijo = txt, False
        if escribir is not None:
            van = escribir - ini
            ver = txt[:max(0, min(len(txt), van))]
            if cursor and txt and 0 <= van < len(txt):
                ver += '_'
            fijo = chr(10) not in txt     # un renglon: se ancla a la izquierda en su lugar final y no baila al teclear
        t.par.text = ver
        t.par.alignx = 'left' if fijo else hx
        t.par.positionx = x0 if fijo else {'center': ax - W / 2, 'left': ax, 'right': ax - W}[hx]
        t.par.aligny = 'center'
        t.par.positiony = cy - H / 2
        pad = 0.30 * px
        cajas.append(((x0 - pad) / W, (cy - h / 2) / H, (x0 + w + pad) / W, (cy + h / 2) / H) if txt
                     else (0.0, 0.0, 0.0, 0.0))
        y -= h + hueco
    return cajas[0], cajas[1], 0.09 * max(pa, pb) / H


def _componer_cols(cad, cab, cuerpo):
    """Carta en columnas: nombre grande y rol chico debajo, repartidos en filas de N columnas (la ultima, centrada).
    Cada Text TOP dibuja muchos textos sueltos desde su tabla (Specification DAT: text, x, y en px desde abajo-izq,
    x = orilla izquierda, y = linea base). `_a` = encabezado y roles (chico) · `_b` = nombres (grande)."""
    s = S()
    W, H = float(s.par.W), float(s.par.H)
    titulo, items, ncol = _cols(cab, cuerpo)
    pn = s.par.Credtamano.eval() * H
    pc = pn * CRED_CHICO
    esp = s.par.Titespaciado.eval()
    ta, tb = op(cad + '_a'), op(cad + '_b')
    for t, px in ((ta, pc), (tb, pn)):
        _fuente(t)
        t.par.fontsizex = px
        t.par.trackingx = esp * px
    wt = ta.evalTextSize(titulo)[0] if titulo else 0.0
    wn = [tb.evalTextSize(a)[0] for a, _ in items]
    wr = [ta.evalTextSize(b)[0] if b else 0.0 for _, b in items]
    roles = any(b for _, b in items)
    filas = [list(range(i, min(i + ncol, len(items)))) for i in range(0, len(items), ncol)]
    CAP = 0.72                                # alto de una mayuscula / tamano de letra

    def medidas(k):
        colw = max([max(a, b) for a, b in zip(wn, wr)] + [1.0]) * k
        paso = colw + 1.1 * pn * k
        ancho = max(paso * (ncol - 1) + colw, wt * k)
        fila = CAP * pn * k + ((0.32 * pn + CAP * pc) * k if roles else 0.0)
        alto = len(filas) * fila + (len(filas) - 1) * 0.95 * pn * k + ((CAP * pc + 0.95 * pn) * k if titulo else 0.0)
        return paso, ancho, fila, alto

    _, ancho, _, alto = medidas(1.0)
    k = min(1.0, W * 0.94 / max(ancho, 1.0), H * 0.86 / max(alto, 1.0))
    paso, ancho, fila, alto = medidas(k)
    pn, pc = pn * k, pc * k
    for t, px in ((ta, pc), (tb, pn)):
        t.par.fontsizex = px
        t.par.trackingx = esp * px
    cx = W / 2 + s.par.Titajustex.eval() * W
    y = H / 2 + alto / 2 + s.par.Titajustey.eval() * H
    chico, grande = [['text', 'x', 'y']], [['text', 'x', 'y']]
    if titulo:
        y -= CAP * pc
        chico.append([titulo, cx - wt * k / 2, y])
        y -= 0.95 * pn
    for f in filas:
        base = y - CAP * pn
        for j, i in enumerate(f):
            x = cx + (j - (len(f) - 1) / 2.0) * paso
            grande.append([items[i][0], x - wn[i] * k / 2, base])
            if items[i][1]:
                chico.append([items[i][1], x - wr[i] * k / 2, base - 0.32 * pn - CAP * pc])
        y -= fila + 0.95 * pn
    for t, filas_t in ((ta, chico), (tb, grande)):
        d = op(t.name + '_cols')
        d.clear()
        for r in filas_t:
            d.appendRow(r)
        t.par.text = ''
        t.par.specdat = d.name
    pad = 0.30 * pn
    caja = ((cx - ancho / 2 - pad) / W, (H / 2 - alto / 2 - pad) / H + s.par.Titajustey.eval(),
            (cx + ancho / 2 + pad) / W, (H / 2 + alto / 2 + pad) / H + s.par.Titajustey.eval())
    return caja, caja, 0.09 * pn / H


def preparar():
    """Deja en el preview el titulo elegido (no sale al aire)."""
    s = S()
    clave = s.par.Titulo.eval()
    a, b, tipo = contenido(clave)
    _, _, radio = componer('prep', a, b, tipo)
    canal('pradio', radio)
    canal('pfondo', s.par.Credfondo.eval() if clave == 'creditos' else s.par.Titfondo.eval())
    if clave == 'creditos':
        _ro('Titulopreparado', 'CREDITOS  ·  %d cartas  ·  %s' % (ncartas(), s.par.Credmodo.eval()))
    else:
        _ro('Titulopreparado', _resumen(a, b) or '(vacio)')


def aspecto():
    """Cambio algo del aspecto en el hub: color y sombra, el preview y, si hay titulo al aire, tambien ese."""
    s = S()
    c = COLORES.get(s.par.Titcolor.eval(), COLORES['crema'])
    canal('cr', c[0])
    canal('cg', c[1])
    canal('cb', c[2])
    canal('sombra', s.par.Titsombra.eval())
    pesos()
    preparar()
    e = est()
    if e.get('estado', 'fuera') != 'fuera' and e.get('modo') in ('titulo', 'cartas') and e.get('txt'):
        _aire(e, e.get('escrito'))


# ───────── al aire ─────────
def _aire(e, n=None):
    a, b, tipo = e['txt']
    ca, cb, radio = componer('aire', a, b, tipo, n)
    for k, v in zip(('ax0', 'ay0', 'ax1', 'ay1'), ca):
        canal(k, v)
    for k, v in zip(('bx0', 'by0', 'bx1', 'by1'), cb):
        canal(k, v)
    canal('radio', radio)
    for n in ('aire_a_s', 'aire_b_s'):          # la sombra se desenfoca a un cuarto de resolucion
        op(n).par.size = max(1.0, radio * float(S().par.H) / 4.0 * 1.6)


def _pasa(e, estado):
    e['estado'] = estado
    e['t0'] = absTime.seconds
    e['fondo0'] = e.get('fondo', 0.0)
    parent().store('est', e)


def _fondo(e, v):
    e['fondo'] = v
    canal('fondo', v)


def _nada(porque):
    debug('titulos: no sale nada: ' + porque)
    p = S().par.Tituloaire
    if p.eval():
        p.val = False


def _fuera(e):
    otra = e.get('reentra')
    e.clear()
    e['estado'] = 'fuera'
    parent().store('est', e)
    for k in ('activo', 'fase', 'fondo'):
        canal(k, 0.0)
    canal('clave', -1.0)
    _ro('Tituloenaire', '')
    r = op('roll_txt')
    r.par.text = ''
    r.par.resolutionw, r.par.resolutionh = 16, 16
    p = S().par.Tituloaire
    if otra and p.eval():
        entrar()
    elif p.eval():
        p.val = False


def _arma_roll(e):
    """Todas las cartas en una sola textura alta y angosta que sube por la pantalla."""
    s = S()
    W, H = float(s.par.W), float(s.par.H)
    t, c = op('roll_txt'), op('cartas')
    may = bool(s.par.Titmayus.eval())
    ls = []
    for i in range(1, c.numRows):
        cab, cuerpo = c[i, 'cabeza'].val, c[i, 'cuerpo'].val.replace(SEP, chr(10))
        if '|' in cuerpo:             # carta en columnas: en el roll va un renglon por persona
            cab, items, _ = _cols(cab, cuerpo)
            cuerpo = chr(10).join([a + ('  ·  ' + b if b else '') for a, b in items])
        if cab:
            ls.append(cab)            # el rol va como se escribio; los nombres en mayusculas si asi esta el hub
        ls += (cuerpo.upper() if may else cuerpo).split(chr(10))
        ls += ['', '']
    txt = chr(10).join(ls[:-2])
    px = s.par.Credtamano.eval() * H * ROLL_CHICO
    _fuente(t)
    w = h = 1.0
    for _ in (0, 1, 2):
        t.par.fontsizex = px
        t.par.trackingx = s.par.Titespaciado.eval() * px
        w, h = _mide(t, txt)
        h *= 1.04
        k = min(1.0, W * 0.94 / max(w, 1.0), (TOPE_ROLL - 2 * px) / max(h, 1.0))
        if k >= 1.0:
            break
        px *= k
    pad = px
    rw, rh = int(w + 2 * pad), int(h + 2 * pad)
    t.par.text = txt
    t.par.alignx, t.par.positionx = 'center', 0
    t.par.aligny, t.par.positiony = 'top', -pad
    t.par.resolutionw, t.par.resolutionh = rw, rh
    cx = W / 2 + s.par.Titajustex.eval() * W
    e['rollh'] = float(rh)
    e['rolldur'] = max(4.0, ncartas() * s.par.Credseg.eval())
    canal('rx', (cx - rw / 2) / W)
    canal('rw', rw / W)
    canal('rh', rh / H)
    canal('ry', -rh / H)
    canal('radio', 0.09 * px / H)


def entrar():
    """Mete al aire lo que este preparado."""
    s, e = S(), est()
    clave = s.par.Titulo.eval()
    nombres = list(s.par.Titulo.menuNames)
    e.clear()
    e.update(estado='fuera', clave=clave, t0=absTime.seconds, fondo=0.0)
    if clave == 'creditos':
        if ncartas() < 1:
            return _nada('control/creditos.txt no tiene cartas')
        e['modo'] = 'roll' if s.par.Credmodo.eval() == 'roll' else 'cartas'
        e['anim'] = 'fundido'
        e['carta'] = 0
        if e['modo'] == 'roll':
            _arma_roll(e)
        canal('modo', 1.0 if e['modo'] == 'roll' else 0.0)
        canal('anim', 0.0)
        e['estado'] = 'pre'
        _ro('Tituloenaire', 'CREDITOS')
    else:
        a, b, tipo = contenido(clave)
        if not (a or b):
            return _nada('el titulo preparado esta vacio')
        anim = s.par.Titanim.eval()
        e.update(modo='titulo', txt=(a, b, tipo), anim=anim, letras=len(a) + len(b), escrito=None)
        if anim == 'maquina':
            e['din'] = (len(a) + len(b)) / max(1.0, s.par.Tittecleo.eval())
            e['escrito'] = 0
        else:
            e['din'] = 0.0 if anim == 'corte' else s.par.Titentrada.eval()
        e['dout'] = 0.0 if anim == 'corte' else s.par.Titsalida.eval()
        canal('modo', 0.0)
        canal('anim', float(ANIMS.index(anim)))
        _aire(e, e['escrito'])
        e['estado'] = 'entra'
        _ro('Tituloenaire', _resumen(a, b))
    canal('fase', 0.0)
    canal('fondo', 0.0)
    canal('clave', float(nombres.index(clave)) if clave in nombres else -1.0)
    parent().store('est', e)
    tick()                      # el primer cuadro ya sale con su valor
    if e.get('estado', 'fuera') != 'fuera':
        canal('activo', 1.0)


def salir():
    """Saca del aire lo que haya, con su animacion."""
    e = est()
    st = e.get('estado', 'fuera')
    if st in ('fuera', 'sale', 'rev', 'cierra'):
        return
    if e.get('modo') == 'titulo':
        if st == 'entra' and e['anim'] != 'maquina':
            e['f0'] = lee('fase')         # iba entrando: se regresa por donde vino
            _pasa(e, 'rev')
        else:
            _pasa(e, 'sale')
        return
    e['corta'] = True                     # creditos cortados a la mitad
    if st == 'entra':
        e['f0'] = lee('fase')
        _pasa(e, 'rev')
    elif st == 'aire':
        _pasa(e, 'sale')
    else:                                 # pre · pausa · queda
        _pasa(e, 'cierra')


def aire(on):
    """Lo que hace el interruptor AL AIRE del hub."""
    reloj = op('/').time
    if not reloj.play:
        reloj.play = True                 # en pausa nada avanza cuadro a cuadro y el titulo se quedaria a medias
        debug('titulos: la linea de tiempo estaba en pausa; la puse a correr')
    e = est()
    st = e.get('estado', 'fuera')
    if on:
        if st == 'fuera':
            entrar()
        elif st in ('sale', 'rev', 'cierra'):
            e['reentra'] = True           # se esta yendo: en cuanto termine entra el preparado
    else:
        e['reentra'] = False
        salir()


def al_aire():
    return est().get('estado', 'fuera') != 'fuera'


def _tick_titulo(e, s, st, t):
    fondo = s.par.Titfondo.eval()
    if st == 'entra':
        d = e['din']
        p = 1.0 if d <= 0 else min(1.0, t / d)
        if e['anim'] == 'maquina':
            n = e['letras'] if p >= 1.0 else int(p * e['letras'])
            if n != e.get('escrito'):
                e['escrito'] = n
                _aire(e, n)
            canal('fase', 1.0)
            _fondo(e, fondo * min(1.0, t / 0.3))
        else:
            canal('fase', p)
            _fondo(e, fondo * p)
        if p >= 1.0:
            _pasa(e, 'aire')
    elif st == 'aire':
        canal('fase', 1.0)
        _fondo(e, fondo)
        d = s.par.Titduracion.eval()
        if d > 0 and t >= d:
            salir()
    elif st == 'sale':
        d = e['dout']
        p = 1.0 if d <= 0 else min(1.0, t / d)
        canal('fase', 1.0 + p)
        _fondo(e, fondo * (1.0 - p))
        if p >= 1.0:
            _fuera(e)
    elif st == 'rev':
        f = e['f0'] - t / max(e['dout'], 0.001)
        canal('fase', max(f, 0.0))
        _fondo(e, fondo * max(f, 0.0))
        if f <= 0:
            _fuera(e)


def _carta(e, i):
    e['carta'] = i
    e['txt'] = carta(i)
    e['escrito'] = None
    _aire(e, None)
    _ro('Tituloenaire', 'CREDITOS  %d / %d' % (i, ncartas()))
    _pasa(e, 'entra')


def _fin_creditos(e, s, fondo):
    canal('fase', 0.0)
    if s.par.Credquedar.eval() and fondo > 0 and not e.get('corta'):
        _ro('Tituloenaire', 'CREDITOS  ·  FIN (en negro hasta quitar AL AIRE)')
        _pasa(e, 'queda')
    else:
        _pasa(e, 'cierra')


def _cola(e, st, t, fondo):
    """Lo que comparten cartas y roll: entrada del fondo, quedarse en negro y la salida final."""
    if st == 'queda':
        canal('fase', 0.0)
        _fondo(e, fondo)
    elif st == 'cierra':
        p = min(1.0, t / FONDO_SEG)
        canal('fase', 0.0)
        _fondo(e, e.get('fondo0', 0.0) * (1.0 - p))
        if p >= 1.0:
            _fuera(e)


def _tick_cartas(e, s, st, t):
    fondo = s.par.Credfondo.eval()
    T = max(1.0, s.par.Credseg.eval())
    if e.get('txt') and e['txt'][2] == 'columnas':       # una carta con varias personas dura mas: hay mas que leer
        T += COL_SEG * len([l for l in e['txt'][1].split(chr(10)) if l.strip()])
    f = min(0.8, T * 0.25)                # fundido de cada carta
    if st == 'pre':
        d = FONDO_SEG if fondo > 0 else 0.0
        p = 1.0 if d <= 0 else min(1.0, t / d)
        canal('fase', 0.0)
        _fondo(e, fondo * p)
        if p >= 1.0:
            _carta(e, 1)
    elif st == 'entra':
        p = min(1.0, t / f)
        canal('fase', p)
        _fondo(e, fondo)
        if p >= 1.0:
            _pasa(e, 'aire')
    elif st == 'aire':
        canal('fase', 1.0)
        _fondo(e, fondo)
        if t >= T - 2 * f:
            _pasa(e, 'sale')
    elif st == 'sale':
        p = min(1.0, t / f)
        canal('fase', 1.0 + p)
        if p >= 1.0:
            if e.get('corta'):
                canal('fase', 0.0)
                _pasa(e, 'cierra')
            elif e['carta'] < ncartas():
                canal('fase', 0.0)
                _pasa(e, 'pausa')
            else:
                _fin_creditos(e, s, fondo)
    elif st == 'pausa':
        canal('fase', 0.0)
        if t >= CARTA_PAUSA:
            _carta(e, e['carta'] + 1)
    elif st == 'rev':
        g = e['f0'] - t / f
        canal('fase', max(g, 0.0))
        if g <= 0:
            _pasa(e, 'cierra')
    else:
        _cola(e, st, t, fondo)


def _tick_roll(e, s, st, t):
    fondo = s.par.Credfondo.eval()
    H = float(s.par.H)
    if st == 'pre':
        d = FONDO_SEG if fondo > 0 else 0.0
        p = 1.0 if d <= 0 else min(1.0, t / d)
        canal('fase', 0.0)
        _fondo(e, fondo * p)
        if p >= 1.0:
            e['tr0'] = absTime.seconds
            _pasa(e, 'aire')
        return
    if st in ('aire', 'sale'):
        p = (absTime.seconds - e['tr0']) / e['rolldur']
        canal('ry', (-e['rollh'] + p * (H + e['rollh'])) / H)
        if st == 'aire':
            canal('fase', 1.0)
            _fondo(e, fondo)
            if p >= 1.0:
                _fin_creditos(e, s, fondo)
        else:
            q = min(1.0, t / max(s.par.Titsalida.eval(), 0.001))
            canal('fase', 1.0 + q)
            if q >= 1.0:
                canal('fase', 0.0)
                _pasa(e, 'cierra')
        return
    _cola(e, st, t, fondo)


def tick():
    """Cada cuadro: avanza la animacion de lo que este al aire. Sin nada al aire no hace nada."""
    e = est()
    st = e.get('estado', 'fuera')
    if st == 'fuera':
        return
    try:
        t = absTime.seconds - e['t0']
        {'titulo': _tick_titulo, 'cartas': _tick_cartas, 'roll': _tick_roll}[e.get('modo', 'titulo')](e, S(), st, t)
    except Exception as x:
        debug('titulos: ' + repr(x))
        _fuera(e)               # ante cualquier falla el titulo sale del aire: la imagen queda limpia


def reiniciar():
    """Al abrir el proyecto (o al reconstruir): nada al aire y todo recargado."""
    e = est()
    e.clear()
    e['estado'] = 'fuera'
    parent().store('est', e)
    for k in ('activo', 'fase', 'fondo'):
        canal(k, 0.0)
    canal('clave', -1.0)
    _ro('Tituloenaire', '')
    p = S().par.Tituloaire
    if p.eval():
        p.val = False
    parent().store('visto', (op('titulos_txt').text, op('creditos_txt').text))
    fuentes()
    cargar()
    aspecto()
'''

EXEC = '''# titulos_exec — lo que se mueve en la pestaña Titulos del hub
SOLO_LEE = ('Titulopreparado', 'Tituloenaire')


def onValueChange(par, prev):
    m = op('titulos_lib').module
    s = par.owner
    n = par.name
    if n in SOLO_LEE:
        return
    if n == 'Tituloaire':
        m.aire(bool(par.eval()))
    elif n == 'Titulolibre':
        if s.par.Titulo.eval() != 'libre':
            s.par.Titulo = 'libre'          # escribir un texto libre lo deja preparado
        else:
            m.preparar()
    elif n in ('Titulo', 'Cancion', 'Titcancionsub'):
        m.preparar()
    elif n == 'Titulosver':
        if par.eval() and getattr(s.par, 'Setlistver', None) is not None:
            s.par.Setlistver = False        # el panel de titulos y el del setlist ocupan el mismo lugar
    elif n == 'Setlistver':
        if par.eval():
            s.par.Titulosver = False
    else:
        m.aspecto()
    return


def onPulse(par):
    m = op('titulos_lib').module
    s = par.owner
    n = par.name
    if n in ('Titulocancion', 'Titulocreditos'):
        clave = 'cancion' if n == 'Titulocancion' else 'creditos'
        if s.par.Titulo.eval() != clave:
            s.par.Titulo = clave
        else:
            m.preparar()
    elif n == 'Tituloseditar':
        op('titulos_txt').par.edit.pulse()      # abre control/titulos.txt en el editor de TD; al guardar se recarga solo
    elif n == 'Creditoseditar':
        op('creditos_txt').par.edit.pulse()
    elif n == 'Titulosrecargar':
        for d in ('titulos_txt', 'creditos_txt'):
            op(d).par.loadonstartpulse.pulse()
        m.cargar()
    return
'''

INICIO = '''# titulos_inicio — al abrir el proyecto: nada al aire y todo recargado
def onStart():
    op('titulos_lib').module.reiniciar()
    return
'''

# OJO (2026-11-13): con la linea de tiempo de TD en PAUSA (basta un espacio en el teclado) no llega onFrameStart,
# ni un CHOP Execute, ni los run(delayFrames) (probado): el titulo se quedaba a medio entrar / salir. No hay
# evento por cuadro que sobreviva a la pausa, asi que titulos_lib.aire() la quita (play = True) en cada toque
# de AL AIRE. Lo mismo le pasa al fundido del BLACKOUT y a la recarga del setlist.
TICK = '''# titulos_tick — cada cuadro: mueve la animacion del titulo al aire y vigila los .txt
def onFrameStart(frame):
    m = op('titulos_lib').module
    m.tick()
    if absTime.frame % 15 == 0:
        m.vigilar()
    return
'''

POSICIONES = (('centro', 'Centro'), ('abajo', 'Tercio inferior · centro'), ('abajoizq', 'Tercio inferior · izquierda'),
              ('abajoder', 'Tercio inferior · derecha'), ('supizq', 'Esquina superior izquierda'),
              ('supder', 'Esquina superior derecha'), ('sup', 'Arriba · centro'))
COLORES = (('crema', 'Crema'), ('amarillo', 'Amarillo'), ('verde', 'Verde'), ('azul', 'Azul'), ('rojo', 'Rojo'),
           ('negro', 'Negro'), ('blanco', 'Blanco'))
ANIMS = (('fundido', 'Fundido'), ('maquina', 'Maquina de escribir'), ('cortina', 'Cortina'), ('subir', 'Subir'),
         ('corte', 'Corte seco'))

# (nombre, etiqueta, tipo, de fabrica, minimo, maximo)
PARS = (
    ('Septitulo', 'TITULO', 'header', None, None, None),
    ('Titulo', 'Titulo preparado', 'menu', 'cancion', None, None),
    ('Titulopreparado', 'Preparado', 'str', '', None, None),
    ('Tituloaire', 'AL AIRE', 'toggle', False, None, None),
    ('Tituloenaire', 'Al aire ahora', 'str', '', None, None),
    ('Titulocancion', 'Preparar: cancion actual', 'pulse', None, None, None),
    ('Titulocreditos', 'Preparar: creditos', 'pulse', None, None, None),
    ('Titulolibre', 'Texto libre (GRANDE | chico)', 'str', '', None, None),
    ('Titcancionsub', 'Renglon chico bajo la cancion', 'str', '', None, None),
    ('Sepanim', 'ANIMACION', 'header', None, None, None),
    ('Titanim', 'Animacion', 'menu', 'fundido', None, None),
    ('Titentrada', 'Entrada (segundos)', 'float', 0.8, 0.0, 5.0),
    ('Titsalida', 'Salida (segundos)', 'float', 0.8, 0.0, 5.0),
    ('Titduracion', 'Duracion (0 = se queda)', 'float', 0.0, 0.0, 60.0),
    ('Tittecleo', 'Maquina: letras por segundo', 'float', 18.0, 4.0, 60.0),
    ('Titcursor', 'Maquina: cursor al teclear', 'toggle', True, None, None),
    ('Sepaspecto', 'ASPECTO', 'header', None, None, None),
    ('Titposicion', 'Posicion', 'menu', 'centro', None, None),
    ('Tittamano', 'Tamaño (alto de letra / alto de pantalla)', 'float', 0.16, 0.03, 0.5),
    ('Titchico', 'Renglon chico (proporcion)', 'float', 0.38, 0.2, 1.0),
    ('Titcolor', 'Color', 'menu', 'blanco', None, None),
    ('Titfuente', 'Tipografia (instalada)', 'strmenu', '', None, None),
    ('Titfuentearchivo', 'Tipografia por archivo (.otf / .ttf)', 'file', '', None, None),
    ('Titpeso', 'Peso / estilo', 'strmenu', '', None, None),
    ('Titmayus', 'Mayusculas', 'toggle', True, None, None),
    ('Titespaciado', 'Espacio entre letras', 'float', 0.04, -0.05, 0.5),
    ('Titmargen', 'Margen', 'float', 0.10, 0.0, 0.3),
    ('Titajustex', 'Ajuste X', 'float', 0.0, -0.5, 0.5),
    ('Titajustey', 'Ajuste Y', 'float', 0.0, -0.5, 0.5),
    ('Titsombra', 'Sombra', 'float', 0.3, 0.0, 1.0),
    ('Titfondo', 'Oscurecer la imagen de atras', 'float', 0.0, 0.0, 1.0),
    ('Sepcreditos', 'CREDITOS', 'header', None, None, None),
    ('Credmodo', 'Creditos', 'menu', 'cartas', None, None),
    ('Credseg', 'Segundos por carta (+0.7 por persona en columnas)', 'float', 6.0, 1.0, 20.0),
    ('Credtamano', 'Tamaño de los nombres', 'float', 0.11, 0.03, 0.4),
    ('Credfondo', 'Fondo negro de los creditos', 'float', 1.0, 0.0, 1.0),
    ('Credquedar', 'Al terminar: quedarse en negro', 'toggle', True, None, None),
    ('Separchivos', 'ARCHIVOS', 'header', None, None, None),
    ('Titulosver', 'Ver titulos en la UI', 'toggle', False, None, None),
    ('Tituloseditar', 'Editar titulos (control/titulos.txt)', 'pulse', None, None, None),
    ('Creditoseditar', 'Editar creditos (control/creditos.txt)', 'pulse', None, None, None),
    ('Titulosrecargar', 'Recargar titulos y creditos', 'pulse', None, None, None),
)
MENUS = {'Titposicion': POSICIONES, 'Titcolor': COLORES, 'Titanim': ANIMS,
         'Credmodo': (('cartas', 'Por cartas (fundido)'), ('roll', 'Roll vertical')),
         'Titulo': (('cancion', 'CANCION ACTUAL (setlist)'), ('libre', 'TEXTO LIBRE'), ('creditos', 'CREDITOS (bloque completo)'))}
SOLO_LECTURA = ('Titulopreparado', 'Tituloenaire')


def pagina(s):
    pg = next((g for g in s.customPages if g.name == 'Titulos'), None) or s.appendCustomPage('Titulos')
    hacer = {'header': pg.appendHeader, 'menu': pg.appendMenu, 'str': pg.appendStr, 'toggle': pg.appendToggle,
             'pulse': pg.appendPulse, 'float': pg.appendFloat, 'strmenu': pg.appendStrMenu, 'file': pg.appendFile}
    for nombre, label, tipo, fab, mn, mx in PARS:
        p = getattr(s.par, nombre, None)
        nuevo = p is None
        if nuevo:
            p = hacer[tipo](nombre, label=label)[0]
        p.label = label
        if nombre in MENUS and (nuevo or nombre != 'Titulo'):       # el menu Titulo lo rehace titulos_lib.cargar()
            p.menuNames = [a for a, _ in MENUS[nombre]]
            p.menuLabels = [b for _, b in MENUS[nombre]]
        if tipo == 'float':
            p.min = p.normMin = mn
            p.max = p.normMax = mx
            p.clampMin = p.clampMax = True
        if fab is not None and tipo not in ('strmenu', 'file'):
            p.default = fab
            if nuevo:
                p.val = fab
    for n in SOLO_LECTURA:
        getattr(s.par, n).readOnly = True
    viejo = getattr(s.par, 'Titnegrita', None)          # lo reemplazo "Peso / estilo"
    if viejo is not None:
        viejo.destroy()
    pg.sort(*[x[0] for x in PARS])
    return pg


def quitar(s, p1):
    sw, cf = p1.op('titulos_sw'), p1.op('color_final')
    if sw is not None and cf is not None and sw.inputs:
        fuente = sw.inputs[0]
        if fuente.parent() != p1:                 # la salida de un COMP (lzx_vveb...): se conecta el COMP
            fuente = fuente.parent()
        for c in cf.inputConnectors:
            try:
                c.disconnect()
            except Exception:
                pass
        cf.inputConnectors[0].connect(fuente.outputConnectors[0] if fuente.isCOMP else fuente)
    for o in (sw, p1.op('titulos_in'), s.op('titulos')):
        if o is not None:
            o.destroy()
    for g in list(s.customPages):
        if g.name == 'Titulos':
            g.destroy()
    print('[ok] titulos desmontados: /project1 queda como estaba.')


def run():
    s, p1 = op('/project2/show'), op('/project1')
    cf = p1.op('color_final') if p1 is not None else None
    if s is None or cf is None:
        print('[falla] no encuentro /project2/show o /project1/color_final')
        return
    if QUITAR:
        return quitar(s, p1)
    nuevos = plantillas()
    if nuevos:
        print('     archivos de ejemplo creados:', ', '.join(nuevos))
    for f in ('control/titulos.txt', 'control/creditos.txt', SHADER):
        if not os.path.isfile(project.folder + '/' + f):
            print('[falla] falta el archivo ' + f)
            return
    sw = p1.op('titulos_sw')
    fuente = (sw.inputs[0] if sw is not None and sw.inputs else None) or (cf.inputs[0] if cf.inputs else None)
    if fuente is not None and fuente.parent() != p1:      # sale de un COMP (lzx_vveb, curcuitBending1): su out1
        fuente = fuente.parent()                         # de adentro no se cablea desde afuera; se usa el COMP
    if fuente is None or fuente.name in ('titulos_sw', 'titulos_in'):
        print('[falla] no se que alimenta a /project1/color_final')
        return
    fuente_top = fuente.op('out1') if fuente.isCOMP else fuente     # lo que mira el preview (Select TOP)
    if sw is not None:
        sw.par.index.expr = ''
        sw.par.index = 0                       # mientras se rehace, la imagen pasa directa
    pagina(s)
    c = s.op('titulos')
    if c is not None:
        c.destroy()
    c = s.create(baseCOMP, 'titulos')
    c.tags.add(TAG)
    c.nodeX, c.nodeY = -500, -650
    c.comment = 'Titulos y creditos · builders/herramientas/setup_titulos.py'

    def nuevo(tipo, nombre, x, y):
        o = c.create(tipo, nombre)
        o.nodeX, o.nodeY = x, y
        return o

    # textos (sincronizados con sus archivos) y tablas
    for i, (nombre, archivo) in enumerate((('titulos_txt', 'control/titulos.txt'), ('creditos_txt', 'control/creditos.txt'))):
        d = nuevo(textDAT, nombre, -1000, 200 - 150 * i)
        d.par.file = archivo
        d.par.syncfile = True
        d.par.loadonstartpulse.pulse()
    nuevo(tableDAT, 'lista', -800, 200)
    nuevo(tableDAT, 'cartas', -800, 50)
    lib = nuevo(textDAT, 'titulos_lib', -600, 200)
    lib.text = LIB
    canales = lib.module.CANALES

    est = nuevo(constantCHOP, 'estado', -600, -150)
    try:
        est.seq.const.numBlocks = len(canales)
    except Exception:
        pass
    for i, n in enumerate(canales):
        pn = getattr(est.par, 'const%dname' % i, None)
        if pn is None:
            pn = getattr(est.par, 'name%d' % i)
        pn.val = n
        lib.module.canal(n, -1.0 if n == 'clave' else 0.0)

    # letras: blancas con alpha; el color lo pone el shader
    def letras(nombre, x, y, completo=True):
        t = nuevo(textTOP, nombre, x, y)
        t.par.outputresolution = 'custom'
        if completo:
            t.par.resolutionw.expr = "op('/project2/show').par.W"
            t.par.resolutionh.expr = "op('/project2/show').par.H"
        else:
            t.par.resolutionw, t.par.resolutionh = 16, 16
        t.par.text = ''
        t.par.bgalpha = 0
        for ch in 'rgb':
            getattr(t.par, 'fontcolor' + ch).val = 1
            getattr(t.par, 'bgcolor' + ch).val = 0
        t.par.fontalpha = 1
        t.par.fontsizexunit = 'pixels'
        t.par.keepfontratio = True
        t.par.positionunit = 'pixels'
        t.par.wordwrap = False
        t.par.fontautosize = 'nofit'
        t.par.alignymode = 'metrics'
        return t

    prep_a, prep_b = letras('prep_a', -300, 200), letras('prep_b', -300, 50)
    aire_a, aire_b = letras('aire_a', -300, -150), letras('aire_b', -300, -300)
    roll = letras('roll_txt', -300, -450, completo=False)
    for i, t in enumerate((prep_a, prep_b, aire_a, aire_b)):      # textos sueltos de las cartas en columnas
        nuevo(tableDAT, t.name + '_cols', -1000, -150 - 150 * i)

    prog = nuevo(selectTOP, 'prog', -300, 400)
    prog.par.top = fuente_top.path
    pix = nuevo(textDAT, 'pixel', 0, 400)
    pix.par.file = SHADER
    pix.par.syncfile = True
    pix.par.loadonstartpulse.pulse()

    E = "op('estado')['%s']"

    # sombra: cada bloque al aire desenfocado a un cuarto de resolucion (solo se cocina cuando cambia el texto)
    def halo(src, x, y):
        b = nuevo(blurTOP, src.name + '_s', x, y)
        b.inputConnectors[0].connect(src)
        b.par.outputresolution = 'quarter'
        b.par.size = 8
        return b

    aire_as, aire_bs = halo(aire_a, -100, -150), halo(aire_b, -100, -300)

    def glsl(nombre, x, y, fuentes, uniformes):
        g = nuevo(glslmultiTOP, nombre, x, y)
        g.par.pixeldat = pix.name
        for i, src in enumerate((prog,) + tuple(fuentes)):
            if i < len(g.inputConnectors):
                g.inputConnectors[i].connect(src)
            else:                               # el conector libre aparece al conectar el anterior
                src.outputConnectors[0].connect(g)
        try:
            g.seq.vec.numBlocks = len(uniformes)
        except Exception:
            pass
        for i, (uni, valores) in enumerate(uniformes):
            getattr(g.par, 'vec%dname' % i).val = uni
            for eje, v in zip('xyzw', valores):
                p = getattr(g.par, 'vec%dvalue%s' % (i, eje))
                if isinstance(v, str):
                    p.expr = v
                else:
                    p.val = v
        return g

    # el tamaño sale del hub y no de me.width: leer el propio tamaño en un parametro hace un ciclo de cocinado
    SW, SH = "op('/project2/show').par.W", "op('/project2/show').par.H"
    px = ['1.0 / max(%s, 1)' % SW, '1.0 / max(%s, 1)' % SH]
    asp = '%s / max(%s, 1)' % (SW, SH)
    comp = glsl('comp', 150, -150, (aire_a, aire_b, roll, aire_as, aire_bs), (
        ('uEstado', [E % 'fase', E % 'anim', E % 'fondo', E % 'modo']),
        ('uLook', [E % 'cr', E % 'cg', E % 'cb', E % 'sombra']),
        ('uCajaA', [E % k for k in ('ax0', 'ay0', 'ax1', 'ay1')]),
        ('uCajaB', [E % k for k in ('bx0', 'by0', 'bx1', 'by1')]),
        ('uRoll', [E % k for k in ('rx', 'ry', 'rw', 'rh')]),
        ('uPx', px + [E % 'radio', asp])))
    comp.par.outputresolution = 'useinput'
    out = nuevo(nullTOP, 'out', 350, -150)
    out.inputConnectors[0].connect(comp)
    # preview del titulo preparado (un cuarto de resolucion; solo se cocina cuando la UI lo muestra)
    # (sin sombra: el preview solo enseña que dice y donde cae)
    prev = glsl('prev', 150, 200, (prep_a, prep_b, roll, prep_a, prep_b), (
        ('uEstado', [1.0, 0.0, E % 'pfondo', 0.0]),
        ('uLook', [E % 'cr', E % 'cg', E % 'cb', 0.0]),
        ('uCajaA', [0.0, 0.0, 1.0, 1.0]),
        ('uCajaB', [0.0, 0.0, 1.0, 1.0]),
        ('uRoll', [0.0, 0.0, 0.0, 0.0]),
        ('uPx', ['4.0 / max(%s, 1)' % SW, '4.0 / max(%s, 1)' % SH, E % 'pradio', asp])))
    prev.par.outputresolution = 'custom'
    prev.par.resolutionw.expr = "max(16, int(op('/project2/show').par.W / 4))"
    prev.par.resolutionh.expr = "max(16, int(op('/project2/show').par.H / 4))"

    ex = nuevo(parameterexecuteDAT, 'titulos_exec', -600, 50)
    ex.par.op = s.path
    ex.par.pars = 'Tit* Cred* Cancion Setlistver W H'
    ex.par.valuechange = True
    ex.par.onpulse = True
    ex.text = EXEC
    ini = nuevo(executeDAT, 'titulos_inicio', -800, -50)
    ini.par.start = True
    ini.text = INICIO
    tk = nuevo(executeDAT, 'titulos_tick', -600, -50)
    tk.par.framestart = True
    tk.text = TICK

    # tipografia: la primera de FUENTES que este instalada, si no hay nada elegido
    menu = list(prep_a.par.font.menuNames)
    pf = s.par.Titfuente
    pf.menuNames = pf.menuLabels = menu
    if not pf.eval() or pf.eval() not in menu:
        pf.val = next((f for f in FUENTES if f in menu), prep_a.par.font.eval())
    pf.default = pf.eval()

    # /project1: la imagen pasa por el switch; con titulo al aire toma la que trae las letras
    ti = p1.op('titulos_in') or p1.create(selectTOP, 'titulos_in')
    ti.tags.add(TAG)
    ti.par.top = out.path
    ti.nodeX, ti.nodeY = cf.nodeX - 220, cf.nodeY - 180
    sw = sw or p1.create(switchTOP, 'titulos_sw')
    sw.tags.add(TAG)
    sw.nodeX, sw.nodeY = cf.nodeX - 220, cf.nodeY
    for o in (sw, cf):
        for k in o.inputConnectors:
            try:
                k.disconnect()
            except Exception:
                pass
    sw.inputConnectors[0].connect(fuente.outputConnectors[0] if fuente.isCOMP else fuente)
    sw.inputConnectors[1].connect(ti)
    cf.inputConnectors[0].connect(sw)

    lib.module.reiniciar()
    comp.cook(force=True)
    prev.cook(force=True)
    malos = [(g.name, (g.errors() or g.warnings())[:300]) for g in (comp, prev) if g.errors() or g.warnings()]
    if malos:
        print('[falla] el shader no compila; el switch se queda en la imagen directa:', malos)
        return
    sw.par.index.expr = "int(op('/project2/show/titulos/estado')['activo'])"
    m = lib.module
    raros = [(o.name, o.warnings()[:120]) for o in (prep_a, aire_a, roll) if o.warnings() or o.errors()]
    if raros:
        print('[ojo] letras:', raros)
    print('     peso:', s.par.Titpeso.eval(), '· pesos de esta tipografia:', list(s.par.Titpeso.menuNames)[:12])
    print('[ok] titulos: %d en la lista · %d cartas de creditos · fuente %s · entra en /project1 despues de %s'
          % (m.total(), m.ncartas(), pf.eval(), fuente.name))
    # la UI la rehace modulos.py al terminar (directo). NUNCA tdvj_core.refresh_ui() aqui: colgaba a TD.


run()
