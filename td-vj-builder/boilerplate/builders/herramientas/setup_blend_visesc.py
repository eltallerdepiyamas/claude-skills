# setup_blend_visesc.py — BLEND de VISUAL + ESCENA en /project1 (como las columnas de Resolume).
# Idempotente. Toma master_visuales y master_fx (= switch23 = escena+FX bases), los combina con
# modo + opacidad + luma key, y entra como PRIMER FX GLOBAL (antes de FEEDBACK). Default OFF = pasa
# master_fx directo (sin cambio). Al prender: VISUAL arriba de ESCENA (o al reves con Arriba).
import os, json
F = project.folder
P1 = op('/project1')
P2 = op('/project2')


def nuevo(cont, tipo, nombre, x=0, y=0):
    o = cont.op(nombre) or cont.create(tipo, nombre)
    o.nodeX, o.nodeY = x, y
    return o


def en_show(c):
    pg = next((g for g in c.customPages if g.name == 'En show'), None) or c.appendCustomPage('En show')
    c.sortCustomPages('En show', *[g.name for g in c.customPages if g.name != 'En show'])
    return pg


def agregar(c, pg, tipo, nombre, defecto=None, menuNames=None, menuLabels=None, label=None, rango=(0.0, 1.0)):
    if hasattr(c.par, nombre):
        return
    if tipo == 'Toggle':
        pg.appendToggle(nombre, label=label or nombre)[0].val = bool(defecto)
    elif tipo == 'Menu':
        p = pg.appendMenu(nombre, label=label or nombre)[0]
        p.menuNames, p.menuLabels = menuNames, menuLabels or menuNames
        p.default = p.val = defecto if defecto in menuNames else menuNames[0]
    elif tipo == 'Float':
        p = pg.appendFloat(nombre, label=label or nombre)[0]
        p.default = p.val = float(defecto)
        p.min, p.max, p.normMin, p.normMax = rango[0], rango[1], rango[0], rango[1]
        p.clampMin, p.clampMax = True, True


# --------------------------------------------------- COMP del BLEND
C = P1.op('blend_vis_esc') or P1.create(baseCOMP, 'blend_vis_esc')
C.nodeX, C.nodeY = P1.op('select47').nodeX + 250, (P1.op('select47').nodeY + P1.op('select2').nodeY) // 2
C.comment = 'BLEND VISUAL + ESCENA (setup_blend_visesc.py)'

# parametros en la pagina "En show"
pg = en_show(C)
agregar(C, pg, 'Toggle', 'On', defecto=False, label='ON (al aire)')
agregar(C, pg, 'Menu', 'Preview', defecto='despues', menuNames=['despues', 'antes'],
        menuLabels=['CON blend', 'SIN blend (antes)'], label='Previo (A/B)')
agregar(C, pg, 'Menu', 'Arriba', defecto='visual', menuNames=['visual', 'escena'],
        menuLabels=['VISUAL arriba', 'ESCENA arriba'], label='Que va arriba')
MODOS = ['over', 'add', 'screen', 'multiply', 'difference', 'minimum', 'maximum', 'overlay',
         'softlight', 'hardlight', 'dodge', 'burncolor', 'subtract', 'exclude']
MODOS_LBL = [{'minimum': 'DARKEN', 'maximum': 'LIGHTEN', 'burncolor': 'BURN', 'exclude': 'EXCLUSION'}.get(m, m.upper()) for m in MODOS]
agregar(C, pg, 'Menu', 'Modo', defecto='screen', menuNames=MODOS, menuLabels=MODOS_LBL, label='Modo de mezcla')
_k = C.par.Modo.menuIndex                     # menus viejos (lighten, darken...): mismo lugar, nombre que si existe
C.par.Modo.menuNames, C.par.Modo.menuLabels = MODOS, MODOS_LBL
C.par.Modo.val = MODOS[_k] if 0 <= _k < len(MODOS) else 'screen'
agregar(C, pg, 'Float', 'Opacidad', defecto=1.0, label='Opacidad del de arriba')
agregar(C, pg, 'Toggle', 'Lumausar', defecto=False, label='Luma key (al de arriba)')
agregar(C, pg, 'Float', 'Lumamin', defecto=0.0, label='Luma min')
agregar(C, pg, 'Float', 'Lumamax', defecto=0.1, label='Luma max')
agregar(C, pg, 'Float', 'Soft', defecto=0.02, label='Softness del key')

# nodos internos (limpiar antes para idempotencia estricta)
for n in ('in_visual', 'in_escena', 'arriba_sw', 'abajo_sw', 'arriba_lev', 'arriba_lk', 'arriba_lk_shader', 'comp', 'bypass', 'out1'):
    o = C.op(n)
    if o is not None:
        o.destroy()
iv = nuevo(C, inTOP, 'in_visual', 0, 200)
ie = nuevo(C, inTOP, 'in_escena', 0, 0)
# Arriba / Abajo: elige quien va arriba segun el menu (0 = visual arriba, 1 = escena arriba)
arr = nuevo(C, switchTOP, 'arriba_sw', 250, 200)
aba = nuevo(C, switchTOP, 'abajo_sw', 250, 0)
arr.inputConnectors[0].connect(iv); arr.inputConnectors[1].connect(ie)
aba.inputConnectors[0].connect(ie); aba.inputConnectors[1].connect(iv)
arr.par.index.expr = "1 if op('..').par.Arriba.eval() == 'escena' else 0"
aba.par.index.expr = "1 if op('..').par.Arriba.eval() == 'escena' else 0"
# Luma key en el de arriba (TD no tiene lumakeyTOP: glslTOP con smoothstep sobre la luma)
LK_SHADER = r'''uniform vec4 uKey;     // x=min, y=max, z=soft, w=usar (0/1)
out vec4 fragColor;
void main() {
    vec4 c = texture(sTD2DInputs[0], vUV.st);
    float L = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
    float a = smoothstep(uKey.x - uKey.z, uKey.y + uKey.z, L);
    float final = mix(c.a, c.a * a, uKey.w);
    fragColor = TDOutputSwizzle(vec4(c.rgb, final));
}
'''
lk = nuevo(C, glslTOP, 'arriba_lk', 450, 200)
lk.inputConnectors[0].connect(arr)
sh = C.op('arriba_lk_shader') or C.create(textDAT, 'arriba_lk_shader')
sh.text = LK_SHADER
sh.nodeX, sh.nodeY = 450, 350
lk.par.pixeldat = sh.name
lk.par.name0 = 'uKey'
lk.par.value0x.expr = "op('..').par.Lumamin"
lk.par.value0y.expr = "op('..').par.Lumamax"
lk.par.value0z.expr = "op('..').par.Soft"
lk.par.value0w.expr = "1 if op('..').par.Lumausar else 0"
# Opacidad del de arriba (usa alpha)
lev = nuevo(C, levelTOP, 'arriba_lev', 650, 200)
lev.inputConnectors[0].connect(lk)
lev.par.opacity.expr = "op('..').par.Opacidad"
# Composite con el modo elegido
cm = nuevo(C, compositeTOP, 'comp', 850, 100)
cm.inputConnectors[0].connect(lev); cm.inputConnectors[1].connect(aba)
cm.par.operand.expr = "op('..').par.Modo.eval()"     # sin eval() pasa la posicion, no el nombre
# Bypass: ON = comp · OFF = escena sola (sin cambio)
by = nuevo(C, switchTOP, 'bypass', 1050, 0)
by.inputConnectors[0].connect(ie); by.inputConnectors[1].connect(cm)
by.par.index.expr = "1 if op('..').par.On else 0"
# salida
ot = nuevo(C, outTOP, 'out1', 1250, 0)
ot.inputConnectors[0].connect(by)

# --------------------------------------------------- insertar en /project1 (BLEND antes de FEEDBACK)
sel_v = P1.op('select47')      # lee master_visuales
sel_e = P1.op('select2')       # lee master_fx (= escena + FX bases)
fb_sw = P1.op('feedback_bypass') or P1.op('feedback_HSV1')     # lo que antes recibia select2
for ic in C.inputConnectors:              # por nombre del In TOP: el orden de los conectores no es fijo
    ic.connect((sel_v if ic.inOP.name == 'in_visual' else sel_e).outputConnectors[0])
# feedback_bypass antes leia select2: ahora lee el out del BLEND
if P1.op('feedback_bypass') is not None:
    P1.op('feedback_bypass').inputConnectors[0].connect(C.outputConnectors[0])
    P1.op('feedback_bypass').inputConnectors[1].connect(P1.op('feedback_HSV1').outputConnectors[0])
    P1.op('feedback_HSV1').inputConnectors[0].connect(C.outputConnectors[0])
else:
    P1.op('feedback_HSV1').inputConnectors[0].connect(C.outputConnectors[0])

# --------------------------------------------------- agregar BLEND al indice fx_globales.json (de primero)
cfg = F + '/control/fx_globales.json'
fx = json.load(open(cfg, encoding='utf-8'))['fx'] if os.path.exists(cfg) else []
fx = [f for f in fx if f['clave'] != 'bl']
fx.insert(0, {'clave': 'bl', 'nombre': 'BLEND'})
json.dump({'fx': fx}, open(cfg, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

# --------------------------------------------------- ruta OSC y avisos a Companion
cb = op('/project2/base17/escena_modular/oscin1_callbacks')
if cb is not None and "'bl':" not in cb.text and 'FXG = {' in cb.text:
    cb.text = cb.text.replace("FXG = {", "FXG = {'bl': '/project1/blend_vis_esc', ")

A = P1.op('fxg_avisos')
if A is not None:
    ctl = A.op('fxg_ctl')
    if ctl is not None and "'bl':" not in ctl.text:
        ctl.text = ctl.text.replace("FX = {", "FX = {'bl': '/project1/blend_vis_esc', ")
    # un parameterexecute por FX (como el de fb/cb)
    if A.op('avisos_bl') is None:
        d = A.create(parameterexecuteDAT, 'avisos_bl')
        d.par.op, d.par.pars, d.par.valuechange = C.path, '*', True
        d.nodeX, d.nodeY = 200, -450
        d.text = ("def onValueChange(par, prev):\n"
                  "    op('fxg_ctl').module.avisar('bl', par)\n"
                  "    return\n")
    if ctl is not None:
        ctl.module.avisar_todo()

print('[ok] BLEND VISUAL+ESCENA: /project1/blend_vis_esc · On=%s · Modo=%s · Arriba=%s' % (
    C.par.On.eval(), C.par.Modo.eval(), C.par.Arriba.eval()))

# MEZCLA de un toque (Solovisual, Lumainv, mezcla_lib, faders 1-2-3, cantidad de FX): encima de lo anterior (de ACHAL)
_p = F + '/builders/herramientas/setup_mezcla.py'
if os.path.exists(_p):
    exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), {'__file__': _p})
