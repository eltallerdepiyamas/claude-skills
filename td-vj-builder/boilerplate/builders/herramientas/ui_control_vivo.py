# ui_control_vivo.py — CONTROLES EN VIVO (2026-12-01, UI_LAB; APAGADO por default: proyecto.json -> "ui_controles_vivo"): pastillas en la barra de arriba que dicen si llega senal
# de cada control: ● MIX (MIDI Mix) · ● XL (Stream Deck XL por OSC de Companion) · ● BEATSTEP (solo si esta conectado).
#   gris = conectado, quieto · verde un instante = llego algo (fader, pad, tecla) · ambar = no esta conectado (MIDI).
#   Toque = AJUSTES > CONTROLES > MIDI. setup_ui.py lo corre antes de ui_barra.py (la barra las acomoda con los estados).
# Actividad: CHOP Execute sobre los MIDI In y DAT Execute sobre el OSC In del Stream Deck (no toca sus callbacks).
U = op('/project2/ui_perform')
P2 = op('/project2')
OSC = '/project2/base17/escena_modular/oscin1'
CTL = [('mix', 'MIX', '/project2/midi_midiin1'),
       ('xl', 'XL', OSC),
       ('bs', 'BEATSTEP', '/project2/midi_midiin2')]
VERDE = (0.20, 0.85, 0.45)

MOD = r'''# uimod_control — CONTROLES EN VIVO (lo escribe builders/herramientas/ui_control_vivo.py)
RUTA = %r
DESTELLO = 0.25          # segundos que se queda verde despues de una senal


def toco(k):
    parent().store('ctl_t_' + k, absTime.seconds)


def conectado(k):
    o = op(RUTA[k] + '_crudo') or op(RUTA[k])     # _crudo = el MIDI In real si el modo aprender tomo perillas
    if o is None:
        return False
    if o.type == 'midiin':                       # MIDI In CHOP: avisa "Could not open the MIDI interface"
        return 'Could not open' not in (o.warnings() or '')
    return True                                  # OSC: no hay manera de saber si Companion esta conectado


def estado(k):
    """0 = quieto · 1 = llego senal · 2 = sin conectar."""
    if not conectado(k):
        return 2
    return 1 if absTime.seconds - parent().fetch('ctl_t_' + k, -9, search=False) < DESTELLO else 0


def texto(k, nombre):
    return '●  ' + ('SIN ' + nombre if estado(k) == 2 else nombre)     # ambar + SIN = no esta conectado


def elegir(tipo, dato):
    return False          # sus pastillas van por TAB (ui_lib); todo uimod_* necesita elegir()
'''

for k, nombre, ruta in CTL:
    viejo = U.op('btn_ctl_' + k)
    if viejo is not None:
        viejo.destroy()
for n in ('ctl_midi', 'ctl_osc', 'uimod_control'):
    if U.op(n) is not None:
        U.op(n).destroy()

hay = [(k, n, r) for k, n, r in CTL if op(r) is not None]
# el Beatstep ya no es el control principal: solo sale si esta conectado
hay = [(k, n, r) for k, n, r in hay if k != 'bs' or 'Could not open' not in (op(r).warnings() or '')]
m = U.create(textDAT, 'uimod_control')
m.text = MOD % ({k: r for k, _n, r in CTL},)
m.nodeX, m.nodeY = -600, -300

H = U.height
L = "op('uimod_control').module"
for k, nombre, ruta in hay:
    b = texto(U, 'btn_ctl_' + k, 0, H - 48, 90 if k != 'bs' else 120, 40,
              "%s.texto('%s', '%s')" % (L, k, nombre), CTRL, 13, expr=True)
    for i, ch in enumerate('rgb'):
        getattr(b.par, 'fontcolor' + ch).expr = "[%g, %g, %g][%s.estado('%s')]" % (TXT2[i], VERDE[i], AMBAR[i], L, k)
    b.store('tipo', 'TAB')
    b.store('dato', 'show:hub:MIDI')

midis = [r for k, _n, r in hay if op(r).type in ('midiin', 'replace')]   # replace = MIDI Mix con perillas tomadas
if midis:
    cx = U.create(chopexecuteDAT, 'ctl_midi')
    cx.par.chop = ' '.join(midis)
    cx.par.valuechange = True
    cx.par.offtoon = cx.par.ontooff = cx.par.whileon = cx.par.whileoff = False
    cx.text = ('# ctl_midi — llego senal de un control MIDI (ui_control_vivo.py)\n'
               'K = %r\n\n\ndef onValueChange(channel, sampleIndex, val, prev):\n'
               "    op('uimod_control').module.toco(K.get(channel.owner.path, '?'))\n    return\n"
               % {r: k for k, _n, r in hay})
    cx.nodeX, cx.nodeY = -600, -450
if op(OSC) is not None and any(k == 'xl' for k, _n, _r in hay):
    dx = U.create(datexecuteDAT, 'ctl_osc')
    dx.par.dat = OSC
    dx.par.tablechange = True
    dx.text = ("# ctl_osc — llego senal del Stream Deck XL (OSC de Companion; ui_control_vivo.py)\n"
               "def onTableChange(dat):\n    op('uimod_control').module.toco('xl')\n    return\n")
    dx.nodeX, dx.nodeY = -600, -600
print('[ok] CONTROLES EN VIVO: %s' % ' · '.join(n for _k, n, _r in hay))

# 2026-12-01: por default NO van (estorbaban en la barra). Se prenden con proyecto.json -> "ui_controles_vivo": true.
import json as _json
try:
    _on = bool(_json.load(open(project.folder + '/proyecto.json', encoding='utf-8')).get('ui_controles_vivo', False))
except Exception:
    _on = False
if not _on:
    for _n in ('btn_ctl_mix', 'btn_ctl_xl', 'btn_ctl_bs', 'uimod_control', 'ctl_midi', 'ctl_osc'):
        if U.op(_n) is not None:
            U.op(_n).destroy()
    print('[--] CONTROLES EN VIVO apagados (proyecto.json -> "ui_controles_vivo": true para verlos)')
