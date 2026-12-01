#!/usr/bin/env python3
"""RIDER TECNICO del show en PDF, a partir de proyecto.json (corre FUERA de TD).

Uso (desde la carpeta del show):
    python control/gen_rider.py                  -> exports/rider_<show>.pdf
    python control/gen_rider.py otro.json        -> lee otro proyecto.json
    python control/gen_rider.py --html           -> ademas deja el .html (para revisar)
    python control/gen_rider.py --lista          -> piezas de equipo que se pueden sumar

MODULAR: el equipo del rig sale de proyecto.json (camaras, audio, LED, NDI,
controladores). Lo que se lleva aparte (video synth, VHS, CRT, proyector, luces
DMX, Hokuyo...) se pide en rider -> equipo y sale solo en el diagrama, en la
lista del VJ y en lo que se pide a produccion. Las piezas viven en
control/rider/catalogo.json; una nueva = otra entrada ahi (o la definicion
completa dentro de rider -> equipo, solo para ese show).

Lee de proyecto.json: nombre, artista, fecha, venue, resolucion, salida_red
(NDI / Spout), modulos (led_*, escena_modular, ctl_gostream), led (pantalla /
tableros / slices), camaras, audio y midi. Lo que el json no dice sale como
campo PARA LLENAR, nunca inventado.

Bloque opcional en proyecto.json para lo que solo sirve al rider:
    "rider": {
      "contacto_vj": "Nombre · telefono · correo",   (default: control/rider/contacto.json)
      "contacto_produccion": "",
      "montaje": "", "prueba": "", "horario_show": "",
      "fps": 60,
      "conector_salida": "HDMI",          (lo que sale de la laptop)
      "entrada_destino": "",              (lo que recibe el procesador / proyector)
      "distancia_foh_m": 40,              (mesa del VJ -> procesador)
      "streamdeck_xl": true,              (default true)
      "equipo": {"crt": 2, "video_synth": 1},   (piezas de control/rider/catalogo.json)
      "notas": ["..."]
    }

Mismo diseno que las cotizaciones de El Taller de Piyamas (azul #1836FF,
barras de seccion, logo). Necesita Python con playwright + chromium
(pip install playwright && playwright install chromium).
"""
import sys, os, json, html, re, datetime, base64, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
AZUL = "#1836FF"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

FALTAN = []   # campos que no vienen en el json (se imprimen al final)


# ---------------------------------------------------------------- utilidades
def esc(t):
    return html.escape(str(t), quote=False)


def fecha_es(d=None):
    d = d or datetime.date.today()
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def llenar(nombre, ancho="medio"):
    """Hueco visible para escribir a mano / llenar despues."""
    FALTAN.append(nombre)
    return f'<span class="fill {ancho}">por llenar</span>'


def val(v, nombre, ancho="medio"):
    if v in (None, "", [], {}):
        return llenar(nombre, ancho)
    return esc(v)


def slug(t):
    t = re.sub(r"[^\w\- ]", "", str(t), flags=re.UNICODE).strip()
    return re.sub(r"\s+", "_", t) or "show"


def logo_b64():
    for p in (AQUI / "rider" / "logo.png",
              pathlib.Path.home() / ".claude/skills/cotizador-taller-de-piyamas/assets/logo.png"):
        if p.exists():
            return base64.b64encode(p.read_bytes()).decode()
    return None


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


# ---------------------------------------------------------------- lectura
def leer(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return json.load(f)


def analizar(p):
    """Del proyecto.json saca lo que el rider necesita (sin inventar)."""
    mod = p.get("modulos", {}) or {}
    rider = p.get("rider", {}) or {}
    res = p.get("resolucion", {}) or {}
    led = p.get("led", {}) or {}
    cam = p.get("camaras", {}) or {}
    midi = p.get("midi", {}) or {}
    audio = p.get("audio", {}) or {}
    gs = p.get("gostream", {}) or {}

    s = {}
    s["w"], s["h"] = res.get("w"), res.get("h")
    s["fps"] = rider.get("fps")
    s["red"] = (p.get("salida_red") or "apagada").lower()   # apagada|ndi|spout|ambos
    s["led"] = bool(mod.get("led_salida") or mod.get("led_mapeo") or mod.get("led_slices"))
    modo = (led.get("modo") or "pantalla").lower()
    if s["led"] and not mod.get("led_salida") and mod.get("led_slices"):
        modo = "slices"
    s["led_modo"] = modo
    s["ledj"] = led
    s["slices"] = p.get("slices", {}) or {}
    s["camaras"] = int(cam.get("cuantas") or 0) if mod.get("escena_modular", True) else 0
    s["gostream"] = bool(mod.get("ctl_gostream")) and s["camaras"] > 0
    s["gs_entradas"] = gs.get("entradas")
    s["midimix"] = bool(midi.get("midimix"))
    s["beatstep"] = bool(midi.get("beatstep"))
    s["xl"] = rider.get("streamdeck_xl", True)
    s["audio_entrada"] = audio.get("entrada", "device")
    s["audio_disp"] = audio.get("dispositivo", "")
    s["rider"] = rider
    s["piezas"] = piezas_extra(rider)
    s["mod"] = mod
    return s


# ---------------------------------------------------------------- piezas (modular)
def cargar_catalogo():
    ruta = AQUI / "rider" / "catalogo.json"
    if not ruta.exists():
        return {}
    cat = leer(ruta)
    return {k: v for k, v in cat.items() if not k.startswith("_")}


def _sub(v, n):
    """Pone la cantidad en los textos de una pieza: {n} y {xn} (' ×n' solo si n > 1)."""
    if isinstance(v, str):
        return v.replace("{xn}", f" ×{n}" if n > 1 else "").replace("{n}", str(n))
    if isinstance(v, list):
        return [_sub(x, n) for x in v]
    if isinstance(v, dict):
        return {k: _sub(x, n) for k, x in v.items()}
    return v


def piezas_extra(rider):
    """rider.equipo = {"crt": 2, "mi_pieza": {...definicion completa...}} o ["crt", "vhs"]."""
    pedido = rider.get("equipo") or {}
    if isinstance(pedido, list):
        pedido = {k: 1 for k in pedido}
    cat = cargar_catalogo()
    out = []
    for k, v in pedido.items():
        if k.startswith("_") or v in (False, 0, None):
            continue
        if isinstance(v, dict):          # pieza propia del show (o ajuste de una del catalogo)
            base = dict(cat.get(k, {}))
            base.update(v)
            n = int(base.get("cantidad", 1))
        else:
            if k not in cat:
                print(f"[aviso] '{k}' no esta en control/rider/catalogo.json: se ignora "
                      f"(hay: {', '.join(cat)})")
                continue
            base = cat[k]
            n = 1 if v is True else int(v)
        pz = _sub(base, n)
        pz["id"], pz["n"] = k, n
        out.append(pz)
    return out


def cadenas(s):
    """Cadenas del diagrama: entradas (fuente -> laptop) y salidas (laptop -> destino).
    Cada cadena = {"nodos": [(texto, pone, sub, via)], "via_laptop": str}."""
    ent, sal = [], []
    if s["camaras"]:
        n = s["camaras"]
        cam = (f"Cámaras ×{n}" if n > 1 else "Cámara", "conf", "confirmar quién", "")
        if s["gostream"]:
            ent.append({"nodos": [cam, ("Switcher\nGoStream", "vj", "salida USB (UVC)", "SDI/HDMI")],
                        "via_laptop": "USB"})
        else:
            cap = (f"Capturadoras\nUSB ×{n}" if n > 1 else "Capturadora\nUSB", "vj", "una por cámara", "SDI/HDMI")
            ent.append({"nodos": [cam, cap], "via_laptop": "USB"})
    ent.append({"nodos": [("Mezcladora\nde audio", "prod", "envío L/R", ""),
                          ("Tarjeta\nde audio", "vj", "entrada de línea", "XLR / plug")],
                "via_laptop": "USB"})
    conector = s["rider"].get("conector_salida") or "HDMI"
    if s["led"]:
        sub = {"pantalla": "una pantalla", "tableros": "tableros", "slices": "slices"}.get(s["led_modo"], "")
        sal.append({"nodos": [("Procesador\nLED", "prod", sub, conector), ("Pantalla LED", "prod", "", "")]})
    if s["red"] in ("ndi", "ambos"):
        sal.append({"nodos": [("Red gigabit", "prod", "switch", "Ethernet"), ("Receptor NDI", "conf", "", "NDI")]})
    if s["red"] in ("spout", "ambos"):
        sal.append({"nodos": [("Spout", "vj", "misma compu", "Spout"), ("Resolume /\notra app", "vj", "", "")]})
    for pz in sorted(s["piezas"], key=lambda z: not z.get("principal")):
        nodos = [(c.get("caja", ""), c.get("pone", "vj"), c.get("sub", ""), c.get("via", ""))
                 for c in pz.get("cadena", [])]
        if not nodos:
            continue
        (ent if pz.get("lado") == "entrada" else sal).append(
            {"nodos": nodos, "via_laptop": pz.get("via_laptop", "")})
    principal = s["led"] or s["red"] != "apagada" or any(pz.get("principal") for pz in s["piezas"])
    if not principal:
        sal.insert(0, {"nodos": [("Proyector /\nswitcher /\npantalla", "conf", "", conector),
                                 ("Pantalla", "prod", "", "")]})
    return ent, sal


# ---------------------------------------------------------------- diagrama
def _partir(texto, maxc):
    out = []
    for linea in texto.split("\n"):
        if len(linea) <= maxc:
            out.append(linea)
            continue
        cur = ""
        for pal in linea.split(" "):
            if cur and len(cur) + 1 + len(pal) > maxc:
                out.append(cur)
                cur = pal
            else:
                cur = f"{cur} {pal}".strip()
        out.append(cur)
    return out


def caja(x, y, w, h, texto, tipo="vj", sub=""):
    """tipo: vj (lo pone el VJ) · prod (lo pone produccion) · conf (por confirmar)."""
    if tipo == "vj":
        fill, stroke, col, dash = AZUL, AZUL, "#fff", ""
    elif tipo == "prod":
        fill, stroke, col, dash = "#fff", "#111", "#111", ""
    else:
        fill, stroke, col, dash = "#fff", "#888", "#444", ' stroke-dasharray="5 4"'
    lineas = _partir(texto, max(8, int(w / 6.6)))
    subs = _partir(sub, int(w / 4.6)) if sub else []
    n = len(lineas) + len(subs)
    y0 = y + h / 2 - (n - 1) * 6.2 + 4
    t = "".join(f'<tspan x="{x + w / 2}" y="{y0 + i * 12.4}">{esc(l)}</tspan>' for i, l in enumerate(lineas))
    t += "".join(f'<tspan x="{x + w / 2}" y="{y0 + (len(lineas) + i) * 12.4}" font-size="8.5" '
                 f'font-weight="400" fill-opacity=".8">{esc(l)}</tspan>' for i, l in enumerate(subs))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="1.4"{dash}/><text text-anchor="middle" font-size="10.5" font-weight="700" '
            f'fill="{col}">{t}</text>')


def flecha(x1, y1, x2, y2, etiqueta=""):
    s = (f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="#111" stroke-width="1.4" '
         f'marker-end="url(#pf)"/>')
    if etiqueta:
        s += (f'<text x="{(x1 + x2) / 2}" y="{min(y1, y2) - 5}" text-anchor="middle" font-size="7.5" '
              f'fill="#555">{esc(etiqueta)}</text>')
    return s


def diagrama(s):
    """Se arma solo: entradas a la izquierda, laptop al centro (alta, recibe una flecha
    derecha por fila), salidas a la derecha, controladores arriba."""
    ent, sal = cadenas(s)
    W = 730
    L = max([len(c["nodos"]) for c in ent] + [0])
    R = max([len(c["nodos"]) for c in sal] + [0])
    cols = L + 1 + R
    gap = 56
    bw = min(135, (W - 20 - gap * (cols - 1)) / cols)
    x0 = (W - (cols * bw + (cols - 1) * gap)) / 2
    colx = lambda i: x0 + i * (bw + gap)
    ctl = [n for n, on in (("MIDI Mix", s["midimix"]), ("BeatStep", s["beatstep"]),
                           ("Stream Deck XL", s["xl"])) if on]
    top = 92 if ctl else 18
    row_h, bh = 78, 58
    N = max(len(ent), len(sal), 1)
    lap_x, lap_y, lap_h = colx(L), top, N * row_h - (row_h - bh)
    g = []
    if ctl:
        cw = max(bw + 60, 190)
        g.append(caja(lap_x + bw / 2 - cw / 2, 18, cw, 48, "Controladores", "vj", " · ".join(ctl)))
        g.append(flecha(lap_x + bw / 2, 66, lap_x + bw / 2, top - 2))
        g.append(f'<text x="{lap_x + bw / 2 + 6}" y="{(66 + top) / 2 + 3}" font-size="7.5" fill="#555">USB</text>')
    g.append(caja(lap_x, lap_y, bw, lap_h, "Laptop VJ\nTouchDesigner", "vj",
                  f"{s['w'] or '?'} × {s['h'] or '?'}"))

    def fila_y(i, k):
        return top + (N - k) * row_h / 2 + i * row_h

    for i, c in enumerate(ent):                      # pegadas a la laptop
        y = fila_y(i, len(ent))
        nod = c["nodos"]
        for j, (txt, pone, sub, via) in enumerate(nod):
            col = L - len(nod) + j
            g.append(caja(colx(col), y, bw, bh, txt, pone, sub))
            if j > 0:
                g.append(flecha(colx(col) - gap, y + bh / 2, colx(col) - 2, y + bh / 2, via))
        g.append(flecha(colx(L - 1) + bw, y + bh / 2, lap_x - 2, y + bh / 2, c.get("via_laptop", "")))
    for i, c in enumerate(sal):
        y = fila_y(i, len(sal))
        for j, (txt, pone, sub, via) in enumerate(c["nodos"]):
            col = L + 1 + j
            g.append(caja(colx(col), y, bw, bh, txt, pone, sub))
            g.append(flecha(colx(col) - gap, y + bh / 2, colx(col) - 2, y + bh / 2, via))
    H = top + lap_h + 34
    ly = H - 10
    c0 = W / 2
    g.append(f'<rect x="{c0 - 150}" y="{ly - 9}" width="12" height="10" rx="2" fill="{AZUL}"/>'
             f'<text x="{c0 - 134}" y="{ly}" font-size="9" fill="#333">pone el VJ</text>'
             f'<rect x="{c0 - 65}" y="{ly - 9}" width="12" height="10" rx="2" fill="#fff" stroke="#111"/>'
             f'<text x="{c0 - 49}" y="{ly}" font-size="9" fill="#333">pone producción</text>'
             f'<rect x="{c0 + 45}" y="{ly - 9}" width="12" height="10" rx="2" fill="#fff" stroke="#888" stroke-dasharray="3 2"/>'
             f'<text x="{c0 + 61}" y="{ly}" font-size="9" fill="#333">por confirmar</text>')
    defs = ('<defs><marker id="pf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker></defs>')
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Inter, Segoe UI, Roboto, sans-serif">{defs}{"".join(g)}</svg>')


# ---------------------------------------------------------------- secciones
def tabla(filas, cols=("", "")):
    h = '<table class="t">'
    if any(cols):
        h += "<tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"
    for f in filas:
        h += "<tr>" + "".join(f'<td class="{"c1" if i == 0 else ""}">{c}</td>' for i, c in enumerate(f)) + "</tr>"
    return h + "</table>"


def contacto_vj():
    """Contacto fijo del VJ (control/rider/contacto.json); lo que falte sale por llenar."""
    ruta = AQUI / "rider" / "contacto.json"
    c = leer(ruta) if ruta.exists() else {}
    if not any(c.get(k) for k in ("nombre", "telefono", "correo")):
        return llenar("contacto del VJ", "largo")
    partes = [f"<b>{esc(c['nombre'])}</b>" if c.get("nombre") else llenar("nombre del VJ")]
    partes.append(f"Tel. {esc(c['telefono'])}" if c.get("telefono") else "Tel. " + llenar("teléfono del VJ", "corto"))
    if c.get("correo"):
        partes.append(esc(c["correo"]))
    if c.get("instagram"):
        partes.append("IG " + esc(c["instagram"]))
    return "<br>".join(partes)


def sec_datos(p, s):
    r = s["rider"]
    return tabla([
        ("Show", val(p.get("nombre"), "nombre del show", "largo")),
        ("Artista", val(p.get("artista"), "artista", "largo")),
        ("Fecha", val(p.get("fecha"), "fecha")),
        ("Venue", val(p.get("venue"), "venue", "largo")),
        ("Contacto VJ", esc(r["contacto_vj"]) if r.get("contacto_vj") else contacto_vj()),
        ("Contacto producción", val(r.get("contacto_produccion"), "contacto de producción", "largo")),
        ("Montaje", val(r.get("montaje"), "hora de montaje")),
        ("Prueba de video", val(r.get("prueba"), "hora de prueba")),
        ("Horario del show", val(r.get("horario_show"), "horario del show")),
    ])


def sec_salida(s):
    w, h = s["w"], s["h"]
    filas = []
    if w and h:
        g = gcd(int(w), int(h))
        orient = "vertical" if h > w else "horizontal"
        filas.append(("Resolución del show", f"<b>{w} × {h} px</b> · {orient} · {w // g}:{h // g}"))
    else:
        filas.append(("Resolución del show", llenar("resolución")))
    filas.append(("Cuadros por segundo", f"{esc(s['fps'])} fps" if s["fps"] else llenar("fps")))
    filas.append(("Conector de la laptop", esc(s["rider"].get("conector_salida") or "HDMI (o DisplayPort con adaptador)")))
    filas.append(("Entrada en el destino", val(s["rider"].get("entrada_destino"),
                                               "entrada del procesador / proyector")))
    if s["led"]:
        L = s["ledj"]
        m = s["led_modo"]
        if m == "pantalla":
            pw, ph = L.get("pantalla_w"), L.get("pantalla_h")
            pant = f"{pw} × {ph} px" if pw and ph else llenar("resolución de la pantalla LED")
            filas.append(("Salida a LED", "<b>UNA PANTALLA</b> en el lienzo del procesador"))
            filas.append(("Pantalla LED (píxeles reales)", pant))
            lw, lh = L.get("lienzo_w"), L.get("lienzo_h")
            filas.append(("Lienzo del procesador", f"{lw} × {lh} px · posición X {L.get('x', 0)}, Y {L.get('y', 0)}"
                          if lw and lh else llenar("lienzo del procesador")))
            filas.append(("Pixel map del venue", esc(os.path.basename(L["pixelmap"])) if L.get("pixelmap")
                          else llenar("pixel map del venue (pedir a producción)")))
        elif m == "tableros":
            c, f, t = L.get("columnas"), L.get("filas"), L.get("tablero")
            filas.append(("Salida a LED", "<b>TABLEROS</b> (banner)"))
            filas.append(("Tableros", f"{c} columnas × {f} filas de {t} × {t} px · total {c * t} × {f * t} px"
                          if c and f and t else llenar("tableros")))
            lw, lh = L.get("lienzo_w"), L.get("lienzo_h")
            filas.append(("Lienzo del procesador", f"{lw} × {lh} px" if lw and lh else llenar("lienzo del procesador")))
        else:
            xml = s["slices"].get("xml")
            filas.append(("Salida a LED", "<b>SLICES</b> (Advanced Output de Resolume)"))
            filas.append(("Archivo de slices", esc(os.path.basename(xml)) if xml
                          else llenar("XML de slices (Resolume)")))
    if s["red"] in ("ndi", "ambos"):
        filas.append(("Envío NDI", f"{w} × {h} px por red · nombre de la fuente: " + llenar("nombre NDI", "corto")))
    if s["red"] in ("spout", "ambos"):
        filas.append(("Envío Spout", "dentro de la misma compu (Windows), a Resolume u otra app"))
    if s["red"] == "apagada" and not s["led"]:
        filas.append(("Envío por red", "no se usa (sin NDI / Spout)"))
    return tabla(filas)


def equipo_vj(s):
    f = [("Laptop con TouchDesigner", "1", "con cargador; corre todo el show")]
    if s["midimix"]:
        f.append(("Controlador Akai MIDI Mix", "1", "USB"))
    if s["beatstep"]:
        f.append(("Controlador Arturia BeatStep", "1", "USB"))
    if s["xl"]:
        f.append(("Stream Deck XL", "1", "USB · Companion"))
    f.append(("Tarjeta de audio", "1", esc(s["audio_disp"]) or "entrada de línea estéreo · USB"))
    if s["camaras"]:
        if s["gostream"]:
            ent = s["gs_entradas"]
            f.append(("Switcher OSEE GoStream", "1", f"{ent} entradas · a la laptop por USB" if ent else "a la laptop por USB"))
        else:
            f.append(("Capturadora de video USB", str(s["camaras"]), "una por cámara"))
    for pz in s["piezas"]:
        f += [tuple(esc(x) for x in fila) for fila in pz.get("equipo", [])]
    f.append(("Hub USB con corriente", "1", "para controladores y capturadoras"))
    f.append(("Cable de video de la laptop", "1", esc(s["rider"].get("conector_salida") or "HDMI") + " · 2 m"))
    f.append(("Regleta / multicontacto", "1", "para la mesa del VJ"))
    return tabla(f, ("Equipo", "Cant.", "Nota"))


def pedidos(s):
    r = s["rider"]
    dist = r.get("distancia_foh_m")
    f = []
    f.append(("Señal de audio",
              "Envío estéreo (L/R) de la mezcladora a la mesa del VJ, nivel de línea, por XLR o plug 1/4\" "
              "balanceado. Que sea un envío propio (aux o matriz) que <b>no dependa del volumen de sala</b>. "
              "Los visuales reaccionan al audio: sin señal no hay show."))
    f.append(("Corriente",
              "2 contactos regulados 127 V en la mesa del VJ, del mismo circuito que audio (no el de iluminación), "
              "con tierra física."))
    f.append(("Mesa del VJ",
              "Mesa de 1.2 × 0.6 m como mínimo, en FOH con vista directa a la pantalla, con luz de trabajo y "
              "techada si es al aire libre."))
    tirada = (f"Tirada de video de la mesa del VJ al destino ({dist} m). " if dist
              else "Tirada de video de la mesa del VJ al destino (distancia: " + llenar("distancia FOH", "corto") + " m). ")
    tirada += "HDMI hasta 15 m; más lejos, SDI o fibra con sus conversores (a cargo de producción)."
    f.append(("Video a la pantalla", tirada))
    if s["led"]:
        f.append(("Pantalla y procesador",
                  "Procesador LED operando, con su lienzo configurado y el <b>pixel map del venue</b> "
                  "(medidas en píxeles de cada pantalla) al menos una semana antes."))
    if s["camaras"]:
        n = s["camaras"]
        f.append(("Cámaras",
                  f"Tirada SDI o HDMI de {n} cámara{'s' if n > 1 else ''} hasta la mesa del VJ y "
                  "quién las pone y opera: " + llenar("cámaras: quién", "corto") + "."))
    if s["red"] in ("ndi", "ambos"):
        f.append(("Red",
                  "Cable de red gigabit dedicado de la mesa del VJ al receptor NDI (sin wifi, sin internet "
                  "del venue en medio)."))
    else:
        f.append(("Red", "No hace falta red ni internet para el show."))
    for pz in s["piezas"]:
        for a, b in pz.get("pide", []):          # mismo "que" = se suma a esa fila
            i = next((k for k, fila in enumerate(f) if fila[0] == esc(a)), None)
            if i is None:
                f.append((esc(a), esc(b)))
            else:
                f[i] = (f[i][0], f[i][1] + " " + esc(b))
    f.append(("Tiempo de prueba",
              "Al menos 1 hora con pantalla y audio funcionando antes de abrir puertas: " +
              (esc(r["prueba"]) if r.get("prueba") else llenar("hora de prueba", "corto")) + "."))
    return tabla(f, ("Qué", "Detalle"))


# ---------------------------------------------------------------- html / pdf
CSS = f"""
@page {{ size: letter; margin: 0 }}
body {{ font-family: 'Inter','Segoe UI','Roboto',sans-serif; font-size: 10pt; color:#111; line-height:1.4; margin:0 }}
.top {{ display:flex; justify-content:space-between; align-items:flex-start }}
.logo {{ height: 54pt; display:block; margin-bottom: 10pt }}
.marca {{ font-size:16pt; font-weight:800; color:{AZUL} }}
.folio {{ text-align:right; font-size:8.5pt; color:#555; padding-top:6pt }}
.folio b {{ display:block; font-size:15pt; color:{AZUL}; letter-spacing:.4pt }}
.bar {{ background:{AZUL}; color:#fff; font-weight:700; padding:5pt 10pt; margin:12pt 0 6pt; font-size:10.5pt; break-after: avoid }}
p {{ margin: 4pt 10pt }}
p.meta {{ color:#555; font-size:9pt }}
.sec {{ break-inside: avoid-page }}
table.t {{ width:100%; border-collapse:collapse; margin:4pt 0 }}
table.t th {{ text-align:left; font-weight:700; padding:4pt 10pt; border-bottom:1.2pt solid #000 }}
table.t td {{ padding:5pt 10pt; border-bottom:.8pt solid #bbb; vertical-align:top }}
table.t td.c1 {{ font-weight:600; width:30% }}
.fill {{ display:inline-block; border-bottom:1pt dashed #999; color:#aaa; font-size:8pt; font-style:italic;
         padding:0 4pt; min-width:110pt }}
.fill.corto {{ min-width:50pt }} .fill.largo {{ min-width:220pt }}
.diag {{ border:1pt solid #ddd; border-radius:6pt; padding:6pt; break-inside:avoid }}
ul {{ margin:2pt 10pt 6pt 28pt; padding:0 }} li {{ margin:2pt 0 }}
.pie {{ margin-top:14pt; font-size:8pt; color:#777; border-top:.8pt solid #ccc; padding-top:5pt }}
"""


def render(p, s, origen):
    logo = logo_b64()
    out = []
    A = out.append
    nombre = p.get("nombre") or ""
    A('<div class="top">')
    A(f'<img class="logo" src="data:image/png;base64,{logo}">' if logo else '<div class="marca">El Taller de Piyamas</div>')
    A(f'<div class="folio"><span>RIDER TÉCNICO · VIDEO</span><b>{esc(nombre.upper()) if nombre else "SHOW"}</b>'
      f'{esc(p.get("fecha") or "")}</div></div>')
    A('<div class="bar">DATOS DEL SHOW</div>' + sec_datos(p, s))
    A('<div class="sec"><div class="bar">RESOLUCIÓN Y FORMATO DE SALIDA</div>' + sec_salida(s) + '</div>')
    A('<div class="sec"><div class="bar">FLUJO DE SEÑAL</div><div class="diag">' + diagrama(s) + '</div></div>')
    A('<div class="sec"><div class="bar">LO QUE SE PIDE A PRODUCCIÓN</div>' + pedidos(s) + '</div>')
    A('<div class="sec"><div class="bar">EQUIPO QUE PONE EL VJ</div>' + equipo_vj(s) + '</div>')
    notas = list(s["rider"].get("notas") or [])
    notas += [
        "Los visuales se generan en vivo en TouchDesigner y reaccionan al audio del show.",
        "Cualquier cambio de resolución, pantallas o cámaras se avisa antes del día del montaje.",
        "No incluye pantallas, procesadores, proyectores, estructuras, audio, iluminación ni planta de luz.",
    ]
    if FALTAN:
        notas.append("Los campos marcados <i>por llenar</i> se confirman con producción.")
    A('<div class="sec"><div class="bar">NOTAS</div><ul>' + "".join(
        f"<li>{n if '<i>' in n else esc(n)}</li>" for n in notas) + "</ul></div>")
    A(f'<div class="pie">El Taller de Piyamas · generado el {fecha_es()} desde {esc(origen)}</div>')
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(out)}</body></html>"


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if "--lista" in sys.argv:
        print("Piezas de control/rider/catalogo.json (proyecto.json -> rider -> equipo):")
        for k, v in cargar_catalogo().items():
            print(f"  {k:<12} {v.get('lado', ''):<8} {v.get('titulo', '')}")
        return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ruta = pathlib.Path(args[0]) if args else RAIZ / "proyecto.json"
    if not ruta.exists():
        sys.exit(f"No encuentro {ruta}")
    p = leer(ruta)
    s = analizar(p)
    html_str = render(p, s, ruta.name)
    nombre = p.get("nombre") or RAIZ.name
    salida_dir = RAIZ / "exports"
    salida_dir.mkdir(exist_ok=True)
    pdf = salida_dir / f"rider_{slug(nombre)}.pdf"
    if "--html" in sys.argv:
        pdf.with_suffix(".html").write_text(html_str, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Falta playwright: pip install playwright && playwright install chromium")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        pg.set_content(html_str)
        pg.pdf(path=str(pdf), format="Letter", print_background=True,
               margin={"top": "0.5in", "bottom": "0.55in", "left": "0.55in", "right": "0.55in"})
        b.close()
    print(f"[ok] rider: {pdf}")
    if FALTAN:
        vistos = list(dict.fromkeys(FALTAN))
        print(f"Por llenar ({len(vistos)}): " + ", ".join(vistos))
        print('Se llenan en proyecto.json (nombre, artista, fecha, venue) y en el bloque opcional "rider" '
              "(ver el encabezado de este script).")


if __name__ == "__main__":
    main()
