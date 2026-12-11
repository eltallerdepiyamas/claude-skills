# actualizar_boilerplate.py — pone al dia el .toe de la PLANTILLA con las piezas genericas de armar.py
# (bases y escenas, audio global, piloto, modo show, vigias, MIDI, pantallas, camaras, MEZCLA, FX globales,
# modulos y UI). armar.py no corre aqui por el candado ES_BOILERPLATE; esto si. No guarda: guardar es a mano.
# Idempotente. Uso: mcp correr_script builders/herramientas/actualizar_boilerplate.py (regresa al instante).
#
# UN PASO POR CUADRO (2026-12-01, como armar.py): todo en un cuadro tumbaba a TD. Avance en
# control/armar_log.txt (la ultima "-> " dice en que paso iba si algo truena). No tocar TD hasta "==== listo".
import os, traceback

F = project.folder
S = op('/project2/show')
LOG = F + '/control/armar_log.txt'

PASOS = [
    ('FX sin builder de fabrica: bases vacias (solo Trama de fabrica)', 'builders/herramientas/vaciar_fx_sin_builder.py'),
    ('libreria de shaders antes de las bases (sin ella un GLSL con #include no compila)', 'builders/herramientas/setup_shader_lib.py'),
    ('visuales, FX, escenas y UI (secciones, menus de paleta)', 'builders/build_all.py'),
    ('reset MIDI', 'builders/herramientas/setup_midi_reset.py'),
    ('ensayo (REC)', 'builders/herramientas/setup_ensayo.py'),
    ('monitor MIDI', 'builders/herramientas/setup_midi_monitor.py'),
    ('MIDI por nombre', 'builders/herramientas/setup_midi_devices.py'),
    ('test de pantallas', 'builders/herramientas/setup_test_pantallas.py'),
    ('salida NDI / Spout (nace apagada: proyecto.json salida_red)', 'builders/herramientas/setup_salida.py'),
    ('dispositivos de camara', 'builders/herramientas/setup_devices_camaras.py'),
    ('camaras en multicam -> UI', 'builders/herramientas/vincular_int_a_camaras.py'),
    ('video por default', 'builders/herramientas/aplicar_stock_default.py'),
    ('audio global (AUDIO EN VIVO)', 'builders/herramientas/setup_audio_global.py'),
    ('LA PISTA (transporte + marcas)', 'builders/herramientas/setup_audio_pista.py'),
    ('tamano de logo', 'builders/herramientas/logo_tamano.py'),
    ('MODO SHOW', 'builders/herramientas/setup_modo_show.py'),
    ('sin luces del Beatstep', 'control/quitar_beatstep_luces.py'),
    ('vigia de audio', 'builders/herramientas/setup_vigia_audio.py'),
    ('MEZCLA visual + CCTV (blend + mezcla + cantidad de FX)', 'builders/herramientas/setup_blend_visesc.py'),
    ('FX globales (+ audio, despues de la MEZCLA)', 'builders/herramientas/setup_fx_globales.py'),
    ('botones del MIDI Mix (golpes de mano antes de la MEZCLA)', 'builders/herramientas/setup_midimix_botones.py'),
    ('paleta en show (Color A / B: tinta de los LED)', 'builders/herramientas/paleta_show.py'),
    ('modulos de proyecto.json', 'modulos/instalar_proyecto.py'),
    ('golpes de audio (kick / snare)', 'builders/herramientas/setup_golpes_audio.py'),
    ('valores al abrir (proyecto.json -> al_abrir)', 'builders/herramientas/setup_al_abrir.py'),
    ('libreria de shaders (shader_lib)', 'builders/herramientas/setup_shader_lib.py'),
    ('UI', 'builders/herramientas/setup_ui.py'),
    ('Stream Deck XL = espejo de la UI (elegir + variables xl_*)', 'control/instalar_xl_osc.py'),
    ('ventana de perform', 'builders/herramientas/ajustar_ventana_perform.py'),
    ('orden de pestanas del hub', 'builders/herramientas/setup_orden_pestanas.py'),
    ('desencimar nodos de /project2', 'builders/herramientas/desencimar_project2.py'),
    ('recuadros de titulo de /project2', 'builders/herramientas/recuadros_project2.py'),
]
CUADROS = 15


def _log(t):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(t + '\n')
        f.flush()
        os.fsync(f.fileno())


def _correr(i):
    if i >= len(PASOS):
        mal = _correr.mal
        print('==== boilerplate al dia: %d ok · %d con error %s' % (len(PASOS) - len(mal), len(mal), mal or ''))
        print('     (guardar a mano: ctrl+s)')
        _log('==== listo · %d con error %s' % (len(mal), mal or ''))
        return
    nombre, rel = PASOS[i]
    _log('-> ' + rel)
    p = F + '/' + rel
    try:
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p, __name__='__armar__'))
        _log('   ok')
    except BaseException:
        _correr.mal.append(nombre)
        print('[X]', nombre)
        traceback.print_exc()
        _log('   X ' + traceback.format_exc().strip().splitlines()[-1])
    run('args[0](args[1])', _correr, i + 1, delayFrames=CUADROS)


_correr.mal = []
# audio por default = la rola de ejemplo de TD (igual que armar.py), para que AUDIO EN VIVO se mueva
a = S.par.Audioarchivo
if a.mode == ParMode.CONSTANT and (not a.val or 'silencio' in a.val):
    a.expr = "app.samplesFolder + '/Audio/JeremyCaulfield_www.dumb-unit.com.mp3'"
    a.mode = ParMode.EXPRESSION
open(LOG, 'w', encoding='utf-8').close()
_log('==== actualizar_boilerplate (%s)' % project.name)
print('==== actualizar_boilerplate: %d pasos, uno por cuadro; avance en control/armar_log.txt' % len(PASOS))
run('args[0](args[1])', _correr, 0, delayFrames=CUADROS)
