# setup_mezcla.py — MEZCLA de un toque sobre el BLEND (/project1/blend_vis_esc). Idempotente; no rehace la red.
#   Idea (pedido del usuario, 2026-11-26, como sus columnas de Resolume): el VISUAL siempre va de fondo y el CCTV
#   (la escena con sus FX) siempre ARRIBA; se elige COMO se mezclan con un solo toque:
#     SOLO VISUAL · SOLO CCTV  +  blending modes con su nombre en ingles (como en Resolume): ALPHA (over) · ADD ·
#     SCREEN · LIGHTEN · MULTIPLY · DIFFERENCE   +   LUMA KEY (quita lo oscuro del CCTV) / LUMA INVERTIDO (quita lo claro)
#   y la OPACIDAD del CCTV. mezcla_lib.poner(modo) lo usan la pestana MEZCLA de la UI (ui_mezcla.py) y el Stream
#   Deck (/td/xl/mezcla). Agrega al COMP: Solovisual, Lumainv. Lo corre setup_blend_visesc.py al final.
try:
    ParMode
except NameError:
    ParMode = type(op('/project2').pars()[0].mode)
C = op('/project1/blend_vis_esc')
if C is None:
    raise SystemExit('[alto] falta /project1/blend_vis_esc (setup_blend_visesc.py)')
pg = next(g for g in C.customPages if g.name == 'En show')
for n, lab in (('Solovisual', 'Solo el visual (CCTV oculto)'), ('Solocctv', 'Solo el CCTV (visual oculto)'),
               ('Lumainv', 'Luma invertido (quita lo claro)')):
    if not hasattr(C.par, n):
        pg.appendToggle(n, label=lab)
if not hasattr(C.par, 'Nivelvisual'):
    q = pg.appendFloat('Nivelvisual', label='Nivel del visual')[0]
    q.min, q.max, q.normMin, q.normMax, q.clampMin, q.clampMax = 0.0, 1.0, 0.0, 1.0, True, True
    q.default = q.val = 1.0
if not hasattr(C.par, 'Fxglobales'):
    q = pg.appendFloat('Fxglobales', label='FX globales')[0]
    q.min, q.max, q.normMin, q.normMax, q.clampMin, q.clampMax = 0.0, 1.0, 0.0, 1.0, True, True
    q.default = q.val = 1.0
C.par.Fxglobales.label = 'FX globales  (fader 3)'
C.par.Nivelvisual.label = 'Visual  (fader 1)'
_o = [q.tupletName for q in pg.pars if q.tupletName not in ('Nivelvisual', 'Fxglobales')]
_o = list(dict.fromkeys(_o))
_k = _o.index('Opacidad')
pg.sort(*(_o[:_k] + ['Nivelvisual', 'Opacidad', 'Fxglobales'] + _o[_k + 1:]))          # Visual (fader 1) arriba de CCTV (fader 2)
for n, lab in (('Opacidad', 'CCTV  (fader 2)'), ('Lumamin', 'Luma desde'), ('Lumamax', 'Luma hasta'), ('Soft', 'Suavidad del luma')):
    getattr(C.par, n).label = lab

# ORDEN (2026-12-01, pedido del usuario): normalmente el CCTV va ARRIBA del visual, pero se puede INVERTIR
# (Arriba = 'visual'). Cada capa sigue con SU fader en los dos ordenes: Visual = fader 1 (Nivelvisual) y
# CCTV = fader 2 (Opacidad); SOLO VISUAL / SOLO CCTV esconden la capa que toca, este arriba o abajo.
VA = "(op('..').par.Arriba.eval() == 'visual')"
C.par.Arriba.default = 'escena'                              # lo normal: CCTV arriba del visual
if not C.fetch('mezcla_orden_ok', False, search=False):      # antes poner() lo forzaba; ahora se respeta lo elegido
    C.par.Arriba = 'escena'
    C.store('mezcla_orden_ok', True)            # True = el visual va arriba (orden invertido)
# CADA FADER = CUANTO ESTA SU CAPA EN LA MEZCLA (2026-12-01). Antes cada fader OSCURECIA su capa antes de mezclar:
# en MULTIPLY (y otros) bajar el visual o el CCTV mandaba TODO a negro (x por negro = negro). Ahora las capas entran
# completas a la mezcla y los faders funden DESPUES (dos Cross TOP):
#   mez_x1 = de la capa de ABAJO sola a la mezcla completa, segun el nivel de la de ARRIBA
#   mez_x2 = de la capa de ARRIBA sola (con su nivel) a mez_x1, segun el nivel de la de ABAJO
#   -> visual en 0 = solo el CCTV · CCTV en 0 = solo el visual · los dos arriba = la mezcla · a medias = transicion
# SOLO VISUAL / SOLO CCTV = esa capa con nivel 0 (en cualquier orden).
# AL GOLPE (2026-12-01): un toggle por capa (Golpevisual · Golpecctv · Golpefx). Prendido, la capa esta apagada y con
# cada KICK salta al nivel de su fader y se desvanece en ~medio tiempo (sigue el BPM detectado o el del TAP). Apagado
# = factor 1 (como siempre). Envolvente: kick de master_audio -> Lag CHOP (sube al instante, baja con el tempo).
for _n, _l in (('Golpevisual', 'Visual al golpe (kick)'), ('Golpecctv', 'CCTV al golpe (kick)'), ('Golpefx', 'FX globales al golpe (kick)')):
    if not hasattr(C.par, _n):
        pg.appendToggle(_n, label=_l)
    getattr(C.par, _n).label = _l
    getattr(C.par, _n).default = False
gk = C.op('golpe_kick') or C.create(selectCHOP, 'golpe_kick')
gk.par.chops = '/project2/audio/master_audio'
gk.par.channames = 'kick'
gk.par.renameto = 'env'
ge = C.op('golpe_env') or C.create(lagCHOP, 'golpe_env')
ge.inputConnectors[0].connect(gk)
ge.par.lag1 = 0.0
_bpm = ("(op('/project2/show').par.Tempobpm.eval() if op('/project2/show').par.Tempoauto.eval() else "
        "op('/project2/show').par.Tempomanual.eval()) if hasattr(op('/project2/show').par, 'Tempobpm') else 120")
ge.par.lag2.expr = "0.5 * 60.0 / max(60.0, %s)" % _bpm          # baja en ~medio tiempo
gk.nodeX, gk.nodeY = C.op('comp').nodeX - 200, C.op('comp').nodeY - 400
ge.nodeX, ge.nodeY = gk.nodeX + 150, gk.nodeY
GOLPE = "(op('golpe_env')['env'] if op('golpe_env') is not None and op('golpe_env')['env'] is not None else 1)"


def _ef(fader, toggle):
    """Nivel efectivo de una capa: su fader, x la envolvente del kick si esta AL GOLPE."""
    return "(op('..').par.%s * (%s if op('..').par.%s else 1))" % (fader, GOLPE, toggle)


NIV_ARR = "(%s if %s else %s)" % (_ef('Nivelvisual', 'Golpevisual'), VA, _ef('Opacidad', 'Golpecctv'))
ESC_ARR = "(op('..').par.Solocctv if %s else op('..').par.Solovisual)" % VA      # se esconde la de arriba
NIV_ABA = "(%s if %s else %s)" % (_ef('Opacidad', 'Golpecctv'), VA, _ef('Nivelvisual', 'Golpevisual'))
ESC_ABA = "(op('..').par.Solovisual if %s else op('..').par.Solocctv)" % VA      # se esconde la de abajo
T_ARR = "(0 if %s else %s)" % (ESC_ARR, NIV_ARR)
T_ABA = "(0 if %s else %s)" % (ESC_ABA, NIV_ABA)
C.op('arriba_lev').par.opacity.expr = ''
C.op('arriba_lev').par.opacity = 1.0           # completa a la mezcla (el luma key sigue en arriba_lk)
# capa de ABAJO completa a la mezcla (abajo_lev se queda por compatibilidad; se reconecta siempre)
aba = C.op('abajo_sw')
al = C.op('abajo_lev') or C.create(levelTOP, 'abajo_lev')
al.nodeX, al.nodeY = aba.nodeX + 200, aba.nodeY - 120
for owner, idx in [(k.owner, k.index) for oc in aba.outputConnectors for k in oc.connections if k.owner != al]:
    owner.inputConnectors[idx].connect(al)
al.inputConnectors[0].connect(aba)
al.par.brightness1.expr = ''
al.par.brightness1 = 1.0
cm, by = C.op('comp'), C.op('bypass')
x1 = C.op('mez_x1') or C.create(crossTOP, 'mez_x1')
x1.inputConnectors[0].connect(al)                # nivel de arriba 0 = la de abajo sola
x1.inputConnectors[1].connect(cm)                # nivel de arriba 1 = la mezcla completa
x1.par.cross.expr = T_ARR
ma = C.op('mez_arriba') or C.create(levelTOP, 'mez_arriba')
ma.inputConnectors[0].connect(C.op('arriba_lev'))
ma.par.opacity.expr = T_ARR                      # la de arriba sola, con su nivel (sobre negro)
x2 = C.op('mez_x2') or C.create(crossTOP, 'mez_x2')
x2.inputConnectors[0].connect(ma)                # nivel de abajo 0 = la de arriba sola
x2.inputConnectors[1].connect(x1)                # nivel de abajo 1 = lo de mez_x1
x2.par.cross.expr = T_ABA
by.inputConnectors[1].connect(x2)                # la salida de la MEZCLA ya es esto (antes: comp directo)
for o, (dx, dy) in ((x1, (150, -150)), (ma, (150, 150)), (x2, (300, 0))):
    o.nodeX, o.nodeY = cm.nodeX + dx, cm.nodeY + dy
# en SOLO VISUAL / SOLO CCTV la mezcla es ALPHA (over): un modo como multiply con un lado apagado daria negro
C.op('comp').par.operand.expr = ("'over' if (op('..').par.Modo.eval() == 'recorte' or op('..').par.Solovisual or op('..').par.Solocctv)"
                                 " else op('..').par.Modo.eval()")
# CANTIDAD DE FX GLOBALES (fader 3): cruce entre la mezcla limpia (antes de FEEDBACK / CIRCUIT B. / VVEB) y la
# salida de esa cadena. 1 = los FX completos (como antes) · 0 = sin FX globales. El cielo (humo, UFO, avion) va despues.
P1 = op('/project1')
fin = P1.op('lzx_vveb') or P1.op('curcuitBending1')
cr = P1.op('fxg_cantidad')
if fin is not None:
    if cr is None:
        cr = P1.create(crossTOP, 'fxg_cantidad')
        cr.nodeX, cr.nodeY = fin.nodeX + 200, fin.nodeY - 150
        cr.comment = 'CANTIDAD de FX globales (fader 3) · setup_mezcla.py'
    # lo que salia del ultimo FX ahora sale del cruce (idempotente: se puede correr a medias y otra vez)
    for owner, idx in [(k.owner, k.index) for oc in fin.outputConnectors for k in oc.connections if k.owner != cr]:
        owner.inputConnectors[idx].connect(cr)
    cr.inputConnectors[0].connect(C.outputConnectors[0])            # limpio (la mezcla)
    cr.inputConnectors[1].connect(fin.outputConnectors[0])          # con FX
if cr is not None:
    cr.par.cross.expr = ("op('/project1/blend_vis_esc').par.Fxglobales * ((op('/project1/blend_vis_esc/golpe_env')['env'] "
                         "if op('/project1/blend_vis_esc/golpe_env') is not None else 1) if op('/project1/blend_vis_esc').par.Golpefx else 1)")
# luma key con invertido (uKey.w: 0 apagado · 1 normal · 2 invertido)
C.op('arriba_lk_shader').text = r'''uniform vec4 uKey;     // x=min, y=max, z=soft, w=0 apagado / 1 quita lo oscuro / 2 quita lo claro
out vec4 fragColor;
void main() {
    vec4 c = texture(sTD2DInputs[0], vUV.st);
    float L = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
    float a = smoothstep(uKey.x - uKey.z, uKey.y + uKey.z, L);
    if (uKey.w > 1.5) a = 1.0 - a;
    float final = mix(c.a, c.a * a, step(0.5, uKey.w));
    fragColor = TDOutputSwizzle(vec4(c.rgb, final));
}
'''
C.op('arriba_lk').par.value0w.expr = "(2 if op('..').par.Lumainv else 1) if op('..').par.Lumausar else 0"

LIB = r'''# mezcla_lib — MEZCLA de un toque (lo escribe builders/herramientas/setup_mezcla.py; no editar aqui)
# orden = como salen en la UI: fila 1 SOLO VISUAL + 3 modos · fila 2 SOLO CCTV + 3 modos
MODOS = [('visual', 'SOLO VISUAL'), ('over', 'ALPHA'), ('add', 'ADD'), ('screen', 'SCREEN'),
         ('cctv', 'SOLO CCTV'), ('maximum', 'LIGHTEN'), ('multiply', 'MULTIPLY'), ('difference', 'DIFFERENCE')]
NOMBRE = dict(MODOS)


def actual():
    c = parent()
    if not c.par.On.eval() or c.par.Solocctv.eval():
        return 'cctv'
    if c.par.Solovisual.eval():
        return 'visual'
    return c.par.Modo.eval()


def poner(modo):
    """Un toque: deja la mezcla en ese modo (respeta el ORDEN elegido). Los faders siguen mandando
    (fader 1 = nivel del visual, fader 2 = nivel del CCTV), tambien en SOLO VISUAL y SOLO CCTV."""
    c = parent()
    modo = str(modo)
    c.par.On = True
    c.par.Solovisual = modo == 'visual'
    c.par.Solocctv = modo == 'cctv'
    if modo not in ('visual', 'cctv') and modo in c.par.Modo.menuNames:
        c.par.Modo = modo


def orden(arriba):
    """ORDEN de las capas: 'escena' = CCTV arriba del visual (lo normal) · 'visual' = visual arriba (invertido)."""
    parent().par.Arriba = 'visual' if str(arriba) == 'visual' else 'escena'


def visual_arriba():
    return parent().par.Arriba.eval() == 'visual'


def luma(inv=False):
    """LUMA KEY / LUMA INVERTIDO: otro toque al mismo lo apaga."""
    c = parent()
    inv = bool(inv)
    if c.par.Lumausar.eval() and bool(c.par.Lumainv.eval()) == inv:
        c.par.Lumausar = False
    else:
        c.par.Lumausar, c.par.Lumainv = True, inv


def luma_es(inv=False):
    c = parent()
    return bool(c.par.Lumausar.eval()) and bool(c.par.Lumainv.eval()) == bool(inv)


def opacidad(d):
    """Sube / baja la opacidad del CCTV en pasos de 5 % (d = +1 / -1; 0 = al 100 %)."""
    p = parent().par.Opacidad
    p.val = 1.0 if not d else max(0.0, min(1.0, p.eval() + 0.05 * float(d)))


def avisar():
    """Manda a Companion (Stream Deck) como esta la mezcla: asi la tecla encendida es la correcta aunque el
    cambio se haya hecho con el mouse en la UI o con el MIDI."""
    co = op('/project2/base17/escena_modular/companion_out')
    if co is None:
        return
    c = parent()
    lk = ('INV' if c.par.Lumainv.eval() else 'ON') if c.par.Lumausar.eval() else ''
    for nombre, valor in (('mezcla', actual()), ('mezcla_txt', NOMBRE.get(actual(), actual().upper())), ('mezcla_luma', lk),
                          ('mezcla_op', '%d%%' % round(c.par.Opacidad.eval() * 100)),
                          ('mezcla_vis', '%d%%' % round(c.par.Nivelvisual.eval() * 100)),
                          ('mezcla_fx', '%d%%' % round(c.par.Fxglobales.eval() * 100))):
        try:
            co.sendOSC('/custom-variable/%s/value' % nombre, [valor])
        except Exception:
            pass


def texto():
    c = parent()
    m = actual()
    if m == 'cctv':
        return 'SOLO CCTV  ·  %d %%' % round(c.par.Opacidad.eval() * 100)
    if m == 'visual':
        return 'SOLO VISUAL  ·  %d %%' % round(c.par.Nivelvisual.eval() * 100)
    lk = ('  ·  LUMA INV' if c.par.Lumainv.eval() else '  ·  LUMA KEY') if c.par.Lumausar.eval() else ''
    v, k = 'VISUAL %d %%' % round(c.par.Nivelvisual.eval() * 100), 'CCTV %d %%' % round(c.par.Opacidad.eval() * 100)
    abajo, arriba = (k, v) if visual_arriba() else (v, k)
    return '%s  +  %s arriba  ·  %s%s' % (abajo, arriba, NOMBRE.get(m, m.upper()), lk)
'''
d = C.op('mezcla_lib') or C.create(textDAT, 'mezcla_lib')
d.text = LIB
d.nodeX, d.nodeY = 0, 500
# cada cambio de la mezcla (UI, MIDI o Stream Deck) se le avisa al Stream Deck
av = C.op('mezcla_aviso') or C.create(parameterexecuteDAT, 'mezcla_aviso')
av.par.op = C.path
av.par.pars = 'On Modo Arriba Solovisual Solocctv Lumausar Lumainv Opacidad Nivelvisual Fxglobales'
av.par.valuechange = True
av.nodeX, av.nodeY = 200, 500
av.text = '''# mezcla_aviso — la mezcla cambio: se le avisa al Stream Deck (builders/herramientas/setup_mezcla.py)
def onValueChange(par, prev):
    op('mezcla_lib').module.avisar()
    return
'''
d.module.avisar()
# FADERS del MIDI Mix (canal 1): fader 1 (CC20) = nivel del VISUAL · fader 2 (CC24) = nivel del CCTV.
# Antes iban por OSC a Resolume (control_p1/select1). El MIDI Mix entra por la rama 'midiin1' de control_p1.
cp = op('/project2/control_p1')
if cp is not None and cp.op('midiin1') is not None:
    sel = cp.op('mezcla_faders_sel') or cp.create(selectCHOP, 'mezcla_faders_sel')
    sel.inputConnectors[0].connect(cp.op('midiin1'))
    sel.par.channames = 'ch1ctrl20 ch1ctrl24 ch1ctrl28'
    sel.nodeX, sel.nodeY = cp.op('midiin1').nodeX + 200, cp.op('midiin1').nodeY + 300
    fx = cp.op('mezcla_faders') or cp.create(chopexecuteDAT, 'mezcla_faders')
    fx.par.chops = sel.name
    fx.par.valuechange = True
    fx.par.offtoon = fx.par.ontooff = fx.par.whileon = fx.par.whileoff = False
    fx.nodeX, fx.nodeY = sel.nodeX + 200, sel.nodeY
    fx.text = '''# mezcla_faders — MIDI Mix fader 1 / 2 / 3 -> nivel del VISUAL / del CCTV / cantidad de FX globales (builders/herramientas/setup_mezcla.py)
MAPA = {'ch1ctrl20': 'Nivelvisual', 'ch1ctrl24': 'Opacidad', 'ch1ctrl28': 'Fxglobales'}


def onValueChange(channel, sampleIndex, val, prev):
    n = MAPA.get(channel.name)
    if n is not None:
        v = val / 127.0 if (val > 1.0001 or prev > 1.0001) else val      # el MIDI llega 0-127 o ya 0-1
        getattr(op('/project1/blend_vis_esc').par, n).val = max(0.0, min(1.0, v))
    return
'''
print('[ok] MEZCLA:', d.module.texto(), '· errores', C.op('arriba_lk').errors() or 'ninguno')
