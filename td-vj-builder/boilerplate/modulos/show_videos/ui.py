# ui_videos.py — pestana VIDEOS en la columna SHOW de la UI: CONVERTIR · ABRIR CARPETA · thumbs de los clips (clic = al aire).
# Idempotente. setup_ui.py la corre al final; videos_lib la vuelve a correr sola cuando termina una conversion.
# Modulo show_videos: la base es la que tenga videos_lib (la elige modulos/show_videos/instalar.py).
try:
    ParMode
except NameError:          # al rehacer la UI desde tdvj_core no viene en el contexto
    ParMode = type(op('/project2').pars()[0].mode)
U = op('/project2/ui_perform')
B = next((op('/project2/base%d' % n) for n in range(1, 33) if op('/project2/base%d/videos_lib' % n) is not None), None)
L = B.op('videos_lib') if B is not None else None
ACENTO = (0.25, 0.78, 0.85)            # SHOW
VIS = (0.75, 0.35, 0.95)               # VISUAL: el clip al aire
CTRL, BG, TXT, TXT2 = (0.17, 0.17, 0.18), (0.07, 0.07, 0.08), (0.93, 0.93, 0.95), (0.60, 0.61, 0.64)
BP = B.path if B is not None else ''
LV = "op('%s/videos_lib').module" % BP

ELEGIR = '''# uimod_videos — clics de la pestana VIDEOS (lo escribe builders/herramientas/ui_videos.py; no editar aqui)
import os


def elegir(tipo, dato):
    L = op(%r + '/videos_lib')
    if L is None or tipo not in ('VIDEO', 'VIDCONV', 'VIDCARPETA'):
        return False
    if tipo == 'VIDEO':
        L.module.elegir(str(dato))
    elif tipo == 'VIDCONV':
        L.module.convertir()
    else:
        os.makedirs(L.module.CARPETA, exist_ok=True)
        os.startfile(L.module.CARPETA)
    return True
''' % BP


def copia(src, nombre):
    o = U.op(nombre)
    if o is not None:
        o.destroy()
    o = U.copy(src, name=nombre)
    for t in list(o.tags):
        o.tags.remove(t)
    return o


def colores(o, bg, tinta=TXT):
    for k, c in enumerate('rgb'):
        for pre, v in (('bgcolor', bg), ('fontcolor', tinta)):
            p = getattr(o.par, pre + c, None)
            if p is not None:
                p.expr = ''
                p.mode = ParMode.CONSTANT
                p.val = v[k]


if U is None or L is None or U.op('btn_tab_show_hub') is None:
    print('[--] show_videos/ui: falta la UI o la base de videos (modulos/show_videos/instalar.py)')
else:
    for c in [c for c in U.children if c.name.startswith(('th_vid_', 'lab_vid_', 'btn_vid_', 'txt_vid_'))]:
        c.destroy()
    d = U.op('uimod_videos') or U.create(textDAT, 'uimod_videos')
    d.text = ELEGIR
    d.nodeX, d.nodeY = -600, -300
    hub = U.op('btn_tab_show_hub')
    plantilla = U.op('btn_thumbs')
    hecho = []

    # pestana VIDEOS y reparto parejo de las de SHOW
    t = copia(hub, 'btn_tab_show_videos')
    t.par.text = 'VIDEOS'
    t.store('tipo', 'TAB')
    t.store('dato', 'show:videos')
    t.store('rgb', ACENTO)
    orden = ['hub', 'audio', 'piloto', 'led', 'fxg', 'videos']
    tabs = [U.op('btn_tab_show_' + k) for k in orden if U.op('btn_tab_show_' + k) is not None]
    tabs += [c for c in U.children if c.isPanel and c.name.startswith('btn_tab_show_') and c not in tabs]
    x3 = hub.par.x.eval()
    cw = int(U.op('tit_show').par.w.eval()) if U.op('tit_show') is not None else 626
    w = cw // len(tabs)
    for i, b in enumerate(tabs):
        b.par.x, b.par.w = x3 + i * w, w - 2

    # area libre de la columna SHOW (debajo de BLACKOUT)
    ax, ay, aw, ah = U.fetch('show_area', [x3, 10, cw, 560], search=False)
    top = ay + ah
    hb = 40
    bw = (aw - 4) // 2
    cv = copia(plantilla, 'btn_vid_conv')
    cv.par.x, cv.par.y, cv.par.w, cv.par.h = ax, top - hb, bw, hb
    cv.par.text.expr = LV + ".estado() if absTime.frame >= 0 else ''"
    colores(cv, CTRL)
    for k, c in enumerate('rgb'):
        getattr(cv.par, 'fontcolor' + c).expr = ("(%g if %s.EST['corriendo'] else (%g if %s.EST['errores'] else %g)) if absTime.frame >= 0 else 0.9"
                                                 % ((1.0, 0.62, 0.04)[k], LV, (1.0, 0.27, 0.23)[k], LV, TXT[k]))
    cv.store('tipo', 'VIDCONV')
    cv.store('dato', '')
    ca = copia(plantilla, 'btn_vid_carpeta')
    ca.par.x, ca.par.y, ca.par.w, ca.par.h = ax + bw + 4, top - hb, bw, hb
    ca.par.text = 'ABRIR CARPETA  ·  VIDEOS_ARTISTA'
    colores(ca, CTRL)
    ca.store('tipo', 'VIDCARPETA')
    ca.store('dato', '')
    hecho += [cv, ca]

    clips = L.module.clips()
    cols = 3
    tw = (aw - (cols - 1) * 6) // cols
    th = tw * 9 // 16
    alto = th + 22
    y0 = top - hb - 10
    if not clips:
        tx = copia(plantilla, 'txt_vid_vacio')
        tx.par.x, tx.par.y, tx.par.w, tx.par.h = ax, y0 - 90, aw, 80
        tx.par.text = 'Sin videos todavia.\nSuelta los archivos en VIDEOS_ARTISTA (ABRIR CARPETA) y pica CONVERTIR.'
        colores(tx, BG, TXT2)
        hecho.append(tx)
    filas = max(1, (y0 - ay) // alto)
    for i, s in enumerate(clips[:filas * cols]):
        px, py = ax + (i % cols) * (tw + 6), y0 - (i // cols + 1) * alto
        c = U.create(containerCOMP, 'th_vid_%d' % i)
        c.par.x, c.par.y, c.par.w, c.par.h = px, py + 18, tw, th
        activo = "(op(%r).par.Clipnombre.eval() == %r and %s.al_aire())" % (BP, s, LV)
        for k, ch in enumerate('rgb'):
            getattr(c.par, 'bgcolor' + ch).expr = '%g if %s else %g' % (VIS[k], activo, CTRL[k])
        c.par.bgalpha = 1
        im = c.create(containerCOMP, 'img_p')
        im.par.x, im.par.y, im.par.w, im.par.h = 3, 3, tw - 6, th - 6
        img = im.create(moviefileinTOP, 'img')
        img.par.file = L.module.HAP + '/' + s + '.jpg'
        im.par.top = img.path
        c.store('tipo', 'VIDEO')
        c.store('dato', s)
        lab = copia(plantilla, 'lab_vid_%d' % i)
        lab.par.x, lab.par.y, lab.par.w, lab.par.h = px, py, tw, 18
        lab.par.text = s.upper()
        colores(lab, BG, TXT2)
        for k, ch in enumerate('rgb'):
            getattr(lab.par, 'fontcolor' + ch).expr = '%g if %s else %g' % (TXT[k], activo, TXT2[k])
        lab.unstore('tipo')
        hecho += [c, lab]
    if len(clips) > filas * cols:
        print('[aviso] ui_videos: caben %d thumbs; hay %d clips' % (filas * cols, len(clips)))
    for o in hecho:
        o.tags.add('tab_show_videos')
    ul = U.op('ui_lib').module
    ul.tab('show', 'videos' if U.fetch('tab_show', 'hub', search=False) == 'videos' else U.fetch('tab_show', 'hub', search=False))
    print('[ok] pestana VIDEOS · %d clips · %s' % (len(clips), L.module.estado()))
