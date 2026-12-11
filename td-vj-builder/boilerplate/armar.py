# armar.py — aplica proyecto.json a la COPIA de un show y reconstruye todo. Idempotente.
# No corre en BOILERPLATE_TD (candado: ES_BOILERPLATE).
#   Textport:  exec(open(project.folder + '/armar.py', encoding='utf-8').read())
#
# UN PASO POR CUADRO (2026-11-30, UI_LAB): todo en un solo cuadro (bases + modulos + UI dos veces + ventanas)
# tumbaba a TD con varios modulos prendidos. Ahora cada paso corre en su propio cuadro con run(delayFrames),
# guarda el .toe antes de los modulos y al final, y deja rastro en control/armar_log.txt: si TD truena,
# la ultima linea "-> " dice en que paso iba. Se puede correr por el MCP: regresa al instante y sigue solo.
import json, os, traceback

F = project.folder
if os.path.exists(F + '/ES_BOILERPLATE'):
    raise SystemExit('[alto] esto es la plantilla: copia la carpeta y borra ES_BOILERPLATE')
cfg = json.load(open(F + '/proyecto.json', encoding='utf-8'))
R = op('/project2')
S = R.op('show')
E = R.op('base17/escena_modular')
LOG = F + '/control/armar_log.txt'
CUADROS = 15                  # entre paso y paso: TD respira, dibuja y suelta lo pendiente
PASOS = []                    # (nombre, ruta .py o funcion)


def _log(t):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(t + '\n')
        f.flush()
        os.fsync(f.fileno())


def paso(nombre, ruta):
    PASOS.append((nombre, ruta))


def _guardar(cuando):
    def g():
        project.save()
        _log('   guardado %s: %s' % (cuando, project.name))
    return g


def _correr(i):
    if i >= len(PASOS):
        print('==== listo. Fuera de TD: python control/gen_companion.py y python control/gen_companion_xl.py · importar en Companion ====')
        _log('==== listo (%s)' % project.name)
        return
    nombre, ruta = PASOS[i]
    _log('-> ' + (ruta if isinstance(ruta, str) else nombre))
    try:
        if isinstance(ruta, str):
            p = F + '/' + ruta
            exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p, __name__='__armar__'))
        else:
            ruta()
        print('  [ok]', nombre)
        _log('   ok')
    except BaseException:
        print('  [X]', nombre)
        traceback.print_exc()
        _log('   X ' + traceback.format_exc().strip().splitlines()[-1])
    run('args[0](args[1])', _correr, i + 1, delayFrames=CUADROS)


open(LOG, 'w', encoding='utf-8').close()
print('==== armar: %s ====' % (cfg.get('nombre') or project.name))
_log('==== armar: %s' % (cfg.get('nombre') or project.name))
S.par.W, S.par.H = cfg['resolucion']['w'], cfg['resolucion']['h']
if cfg.get('camaras', {}).get('en_multicam') and cfg.get('modulos', {}).get('escena_modular', True):
    E.par.Int = cfg['camaras']['en_multicam']
S.par.Master = 1
a = S.par.Audioarchivo          # audio por default: la rola de ejemplo de TD; si pones otra, se respeta
if a.mode == ParMode.CONSTANT and (not a.val or 'silencio' in a.val):
    a.expr = "app.samplesFolder + '/Audio/JeremyCaulfield_www.dumb-unit.com.mp3'"
    a.mode = ParMode.EXPRESSION
print('  [ok] resolucion', S.par.W.eval(), S.par.H.eval(), '· camaras', E.par.Int.eval())
mods = cfg.get('modulos', {})
if not mods.get('escena_modular', True):
    paso('solo visuales', 'builders/herramientas/solo_visuales.py')
paso('visuales del catalogo (proyecto.json -> visuales)', 'visuales/colocar.py')
paso('libreria de shaders ANTES de construir (los shaders con #include la necesitan para compilar)', 'builders/herramientas/setup_shader_lib.py')
paso('visuales, FX, escenas y UI', 'builders/build_all.py')
if mods.get('escena_modular', True):
    paso('menu de escenas', 'builders/herramientas/registrar_layouts.py')
    paso('entradas con la paleta', 'builders/herramientas/setup_entradas.py')
paso('paleta en show (Color A / B: tinta de los LED; en solo visuales tambien de los visuales)', 'builders/herramientas/paleta_show.py')
paso('reset MIDI (ch1n26 visual · ch1n27 color)', 'builders/herramientas/setup_midi_reset.py')
paso('botones del MIDI Mix (golpes de mano, FX globales, AL GOLPE)', 'builders/herramientas/setup_midimix_botones.py')
paso('ensayo (pestana REC)', 'builders/herramientas/setup_ensayo.py')
paso('monitor MIDI (pestana MIDI con panic)', 'builders/herramientas/setup_midi_monitor.py')
paso('MIDI por nombre (MIDI Mix / BeatStep siempre en su lugar)', 'builders/herramientas/setup_midi_devices.py')
paso('aprender MIDI (AJUSTES > CONTROLES > MIDI, ligado por show en proyecto.json)', 'builders/herramientas/setup_midi_aprender.py')
paso('test de pantallas (pestana Pantallas)', 'builders/herramientas/setup_test_pantallas.py')
paso('salida NDI / Spout (pestana Salida)', 'builders/herramientas/setup_salida.py')
if mods.get('escena_modular', True):
    paso('dispositivos de camara (pestana Dispositivos)', 'builders/herramientas/setup_devices_camaras.py')
    paso('camaras en multicam -> UI dinamica (Int cambia Hay{N} y rehace UI)', 'builders/herramientas/vincular_int_a_camaras.py')
    paso('video por default en camN_stock (camaras.stock_default)', 'builders/herramientas/aplicar_stock_default.py')
paso('MEZCLA visual + CCTV (blend + botones de modo + faders; de fabrica en todo show)', 'builders/herramientas/setup_blend_visesc.py')
paso('FX globales (+ audio, despues de la MEZCLA)', 'builders/herramientas/setup_fx_globales.py')
paso('audio global (Autonivel · Reaccion · Suavizado)', 'builders/herramientas/setup_audio_global.py')
paso('LA PISTA (transporte + marcas por cancion; solo con audio de archivo)', 'builders/herramientas/setup_audio_pista.py')
paso('tamano de logo estandar (show.Logotamano)', 'builders/herramientas/logo_tamano.py')
paso('MODO SHOW (candado)', 'builders/herramientas/setup_modo_show.py')
paso('sin luces del Beatstep (ya no van en los shows)', 'control/quitar_beatstep_luces.py')
paso('vigia de audio (despierta audioAnalysis)', 'builders/herramientas/setup_vigia_audio.py')
paso('guardar antes de los modulos', _guardar('antes de modulos'))
paso('modulos del proyecto (proyecto.json -> modulos)', 'modulos/instalar_proyecto.py')
paso('golpes de audio (snare por onset, umbrales en hub -> Audio)', 'builders/herramientas/setup_golpes_audio.py')
paso('valores al abrir (proyecto.json -> al_abrir: Reaccion 1, MASTER, sin FX al aire)', 'builders/herramientas/setup_al_abrir.py')
paso('libreria de shaders (#include </project2/shader_lib/ruido>)', 'builders/herramientas/setup_shader_lib.py')
if mods.get('led_salida') and cfg.get('led', {}).get('pantalla_w'):
    paso('una pantalla (proyecto.json -> led: pantalla, salida, X/Y, pixel map)', 'builders/herramientas/setup_pantalla_unica.py')
paso('UI', 'builders/herramientas/setup_ui.py')
paso('ventana de perform nativa (escala de Windows)', 'builders/herramientas/ajustar_ventana_perform.py')
paso('orden de pestanas del hub', 'builders/herramientas/setup_orden_pestanas.py')
paso('Stream Deck', 'control/actualizar_companion.py')
paso('Stream Deck XL (OSC callbacks + xl_feedback)', 'control/instalar_xl_osc.py')
if mods.get('escena_modular', True):
    paso('diagnostico', 'control/diag_todo.py')
paso('desencimar nodos de /project2 (regla de acomodo)', 'builders/herramientas/desencimar_project2.py')
paso('recuadros de titulo de /project2 (zona_*)', 'builders/herramientas/recuadros_project2.py')
paso('guardar al final', _guardar('al final'))
print('  %d pasos, uno por cuadro; avance en control/armar_log.txt' % len(PASOS))
run('args[0](args[1])', _correr, 0, delayFrames=CUADROS)
