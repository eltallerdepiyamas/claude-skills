# setup_al_abrir.py — VALORES AL ABRIR (2026-12-01, UI_LAB). Idempotente; lo corren armar.py y actualizar_boilerplate.py.
# El .toe guarda como estaba todo al guardar: si se guardo con Reaccion en 2, un FX de camara al aire, el MASTER abajo
# o el feedback prendido, asi arrancaba el show (de ACHAL: reaccion_al_abrir.py, solo la Reaccion). Ahora es una lista:
#   proyecto.json -> "al_abrir": {"/ruta/del/op:Parametro": valor, ...}
# Se aplica sola 3 s despues de abrir (despues de MIDI y Companion). Se lee del json AL ABRIR: cambiar la lista no
# necesita volver a correr esto. Sin "al_abrir" en el json = la lista de abajo. Lo que no existe en el show se salta.
# Probar sin cerrar TD: op('/project2/show/al_abrir').module.aplicar()
import json

S = op('/project2/show')
if S is None:
    raise SystemExit('[alto] no encuentro /project2/show')

DEFAULT = {
    '/project2/show:Reaccion': 1,              # audio: reaccion normal (llego a abrir en 2, muy intenso)
    '/project2/show:Master': 1,                # MASTER al 100 % (sin negro ni fundido a medias)
    '/project2/show:Modoshow': False,          # sin candado: el soundcheck se hace con todo libre
    '/project2/switch23:index': 0,             # Sin FX de camara (pastilla FX CAMARA en gris)
    '/project1/feedback_HSV1:On': False,       # FX globales apagados: la salida arranca limpia
    '/project1/curcuitBending1:On': False,
    '/project2/show:Vvebon': False,
}

TEXTO = r'''# al_abrir — VALORES AL ABRIR (lo escribe builders/herramientas/setup_al_abrir.py)
# Lista: proyecto.json -> "al_abrir" {"/ruta:Parametro": valor}. Sin la llave: DEFAULT. Probar: me.module.aplicar()
import json

DEFAULT = %s


def lista():
    try:
        with open(project.folder + '/proyecto.json', encoding='utf-8') as f:
            d = json.load(f).get('al_abrir')
        if isinstance(d, dict):
            return {k: v for k, v in d.items() if not k.startswith('_')}
    except Exception as e:
        print('[al_abrir] no pude leer proyecto.json (%%s): uso la lista de fabrica' %% e)
    return dict(DEFAULT)


def aplicar():
    hechos, faltan = [], []
    for k, v in lista().items():
        ruta, _, nombre = k.rpartition(':')
        o = op(ruta)
        p = getattr(o.par, nombre, None) if o is not None else None
        if p is None:
            faltan.append(k)
            continue
        try:
            if p.mode != ParMode.CONSTANT:          # ligado a otra cosa (expresion / export): no se toca
                faltan.append(k + ' (ligado)')
                continue
            p.val = v
            hechos.append('%%s=%%s' %% (nombre, v))
        except Exception as e:
            faltan.append('%%s (%%s)' %% (k, e))
    print('[al_abrir] ' + ' · '.join(hechos) + (('   | saltados: ' + ', '.join(faltan)) if faltan else ''))
    return hechos, faltan


def onStart():
    run("op('/project2/show/al_abrir').module.aplicar()", delayFrames=90)
    return
'''

d = S.op('al_abrir') or S.create(executeDAT, 'al_abrir')
d.text = TEXTO % json.dumps(DEFAULT, indent=4).replace('false', 'False').replace('true', 'True')
d.par.start = True
for p in ('create', 'exit', 'framestart', 'frameend', 'playstatechange', 'devicechange', 'projectpresave', 'projectpostsave'):
    if hasattr(d.par, p):
        setattr(d.par, p, False)
d.par.active = True
d.nodeX, d.nodeY = -1000, -1600
d.comment = 'VALORES AL ABRIR: proyecto.json -> al_abrir'

viejo = S.op('audio_al_abrir')          # reaccion_al_abrir.py de ACHAL: ya va en esta lista
if viejo is not None:
    viejo.destroy()
try:
    S.par.Reaccion.default = 1.0
except Exception:
    pass

with open(project.folder + '/proyecto.json', encoding='utf-8') as f:
    tiene = 'al_abrir' in json.load(f)
print('[ok] al_abrir: %d valores %s · se aplican 3 s despues de abrir' % (
    len(DEFAULT), 'de proyecto.json' if tiene else 'de fabrica (sin "al_abrir" en proyecto.json)'))
