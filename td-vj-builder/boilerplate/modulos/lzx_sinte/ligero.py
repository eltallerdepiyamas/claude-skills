# ligero.py — vuelve INSTRUMENTO a un visual normal del catalogo (2026-12-10, pedido del usuario: "si howler y
# sandin IP son sintes, que ya sean sintes y con su pestana de MIDI MIX"). Sin shader ni paginas nuevas: los
# parametros que el visual ya tiene (5 sliders + extras) se reparten en columnas del MIDI Mix y la base gana lo de
# cualquier instrumento: pagina Sinte (presets, aleatorio, cuando manda el MIDI Mix), mapa del MIDI Mix (que se toca
# en la UI) y la vista MIDI MIX de la columna VISUAL.
# Uso, en el setup.py del paquete (antes de build_visual):
#     exec(open(project.folder + '/modulos/lzx_sinte/ligero.py', encoding='utf-8').read())
#     CONFIG['extra'] = instrumento_ligero('Howler', 'visuales/howler/howler_ctl.py', COLS)
# COLS = hasta 8 columnas: (titulo, [(parametro, etiqueta) x 3], (parametro, etiqueta), mute, rec)
#     perillas 1-3 · fader · boton MUTE · boton REC ARM; None = ese control no hace nada (sale apagado en el mapa).
#     MASTER es siempre Intensity. Lo mismo (COLUMNAS, MUTE, REC) va en el <nombre>_ctl.py del paquete, que ademas
#     trae CURVAS, FABRICA / PROPIOS (presets) y PAGINAS_PRESET.
exec(open(project.folder + '/modulos/lzx_sinte/sinte.py', encoding='utf-8').read())


# PROCESADORES (VIDEOMANCER; 2026-12-10): el visual procesa su PATRON PROPIO o las CAMARAS del rig.
CAMARAS = '/project2/base17/switch1'       # la ESCENA (camaras) del rig


def fuente_camaras():
    """source= de build_visual: las camaras del rig, o un negro propio si el show no tiene (ver red_procesador)."""
    return CAMARAS if op(CAMARAS) is not None else 'sin_camaras'


def red_procesador(comp, par='Speed'):
    """Lo que un procesador necesita ademas del shader. Devuelve [(uniform, [expr])]:
    u_fase   = fase que AVANZA con la velocidad (constant -> Speed CHOP): mover la perilla no hace saltar la imagen
    u_haycam = 1 si hay camaras en el rig (si no, el menu Fuente no hace nada y sale el patron propio)."""
    hay = op(CAMARAS) is not None
    if not hay:
        n = T._new(comp, constantTOP, 'sin_camaras', -600, 0)
        for pn, v in (('colorr', 0), ('colorg', 0), ('colorb', 0), ('alpha', 1)):
            setattr(n.par, pn, v)
        print('[%s] no hay %s: solo patron propio' % (comp.name, CAMARAS))
    k = T._new(comp, constantCHOP, 'fase_vel', -600, -950)
    k.par.name0 = 'fase'
    k.par.value0.expr = 'parent().par.' + par
    mv = T._new(comp, speedCHOP, 'fase_mov', -400, -950)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = 0, 2000 * 3.141592653589793      # vueltas enteras: el salto no se ve
    mv.par.resetonstart = False
    return [('u_fase', ["op('fase_mov')['fase']"]), ('u_haycam', [1.0 if hay else 0.0])]


def fase_de(comp, par, y=-1100, vueltas=1000.0):
    """Fase que AVANZA con el parametro par (Speed CHOP): mover la perilla cambia la velocidad sin que la imagen salte.
    Devuelve la expresion para el uniform; da vueltas enteras (0..vueltas) para que el regreso a 0 no se vea."""
    k = T._new(comp, constantCHOP, 'fase_%s_vel' % par.lower(), -600, y)
    k.par.name0 = 'fase'
    k.par.value0.expr = 'parent().par.' + par
    mv = T._new(comp, speedCHOP, 'fase_%s' % par.lower(), -400, y)
    mv.inputConnectors[0].connect(k)
    mv.par.limittype = 'loop'
    mv.par.min, mv.par.max = 0, vueltas
    mv.par.resetonstart = False
    return "op('fase_%s')['fase']" % par.lower()


def instrumento_ligero(nombre, ctl, cols, botones=None, din=None, clase='generador', avisar=''):
    """Devuelve el gancho extra(comp) de build_visual."""
    cols = list(cols) + [('-', [None, None, None], None, None, None)] * (8 - len(cols))

    def extra(comp):
        global NOMBRE, CTL_EXTRA, MAPA_INST, PULSOS_EXTRA, CLASE
        CLASE = clase                       # 'generador' (hace su imagen) o 'procesador' (trabaja sobre video)
        NOMBRE = nombre
        CTL_EXTRA = project.folder + '/' + ctl
        PULSOS_EXTRA = avisar               # parametros cuyo cambio avisa a al_cambiar(nombre) del _ctl.py
        MAPA_INST = dict(
            nombre=nombre.upper(),
            cols=[(t, [(k[1] if k else '-') for k in kn], (fd[1] if fd else '-'), mu, rc) for t, kn, fd, mu, rc in cols],
            pars=[[(k[0] if k else None) for k in kn] + [fd[0] if fd else None] for t, kn, fd, mu, rc in cols],
            botones=dict({'Resetfb': 'RESET FB'}, **(botones or {})),
            din=din,                        # etiquetas que cambian con un menu (ver mapa.py)
        )
        pagina_instrumento(comp)
        comp.store('ui_paginas', ('Sinte',))
        _control(comp)
        return []
    return extra
