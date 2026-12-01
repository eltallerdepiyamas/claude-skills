# watchdog.py — VIGILANTE fuera de TouchDesigner (modulo vig_watchdog). Corre con Python normal, NO dentro de TD.
#   Windows: doble clic en control/watchdog.bat (o el boton "Abrir el vigilante" de la pagina Watchdog del show).
#   Mac:     python3 control/watchdog.py
#
# Que hace: TD (con el modulo vig_watchdog ARMADO) escribe un latido cada segundo en la carpeta temporal.
#   - Si TD se cierra sin avisar (truena) -> lo vuelve a abrir con el .toe numerado mas alto del show.
#   - Si TD se congela (sin latido 30 s)  -> lo cierra a la fuerza y lo vuelve a abrir.
#   - Al abrir, TD regresa solo al visual / escena / FX que estaban al aire (latido 'aire', lo aplica el modulo).
#   - Si lo cierras tu (Archivo > Salir) o desarmas el modulo, no hace nada.
#   - Maximo 3 reinicios en 15 min: despues se rinde y lo dice (algo esta mal en el show, no en TD).
# Todo queda en control/watchdog_log.txt. Ctrl+C para cerrar el vigilante.
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

TMP = tempfile.gettempdir()
LATIDO = os.path.join(TMP, 'td_latido.json')        # lo escribe TD (vig_watchdog/latido)
VIVO = os.path.join(TMP, 'td_vigilante.json')       # lo escribe este script (TD lo lee: "vigilante corriendo")
CONGELADO = 30          # segundos sin latido con TD abierto = congelado
GRACIA = 120            # segundos despues de abrir TD antes de vigilar (cargar un .toe pesado tarda)
MAX_REINICIOS, VENTANA = 3, 15 * 60
CADA = 2.0
WIN = sys.platform.startswith('win')
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'watchdog_log.txt')


def log(msg):
    linea = time.strftime('%Y-%m-%d %H:%M:%S') + '  ' + msg
    print(linea, flush=True)
    try:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(linea + '\n')
    except OSError:
        pass


TEMA = {'ntfy': ''}      # tema de ntfy del show (ctl_celular, pagina Avisos); llega en el latido si Avisos esta prendido


def avisar(msg, prioridad=4):
    """Aviso importante: al log y, si el show tiene avisos ntfy prendidos (ctl_celular), al celular.
    Cuando TD truena ya no puede avisar solo: por eso lo manda el vigilante."""
    log('AVISO  ' + msg)
    if not TEMA['ntfy']:
        return
    try:
        import urllib.request
        cuerpo = {'topic': TEMA['ntfy'], 'title': 'VIGILANTE', 'message': msg, 'priority': prioridad, 'tags': ['rotating_light']}
        req = urllib.request.Request('https://ntfy.sh/', data=json.dumps(cuerpo).encode('utf-8'),
                                     headers={'Content-Type': 'application/json'}, method='POST')
        urllib.request.urlopen(req, timeout=8).read()
    except Exception as e:
        log('ntfy no salio: ' + str(e)[:120])


def leer_latido():
    try:
        with open(LATIDO, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def vivo(pid):
    if not pid:
        return False
    if WIN:
        r = subprocess.run(['tasklist', '/FI', 'PID eq %d' % pid, '/FO', 'CSV', '/NH'], capture_output=True, text=True)
        return '"%d"' % pid in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def matar(pid):
    if WIN:
        subprocess.run(['taskkill', '/PID', str(pid), '/F', '/T'], capture_output=True)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def mejor_toe(lat):
    """El .toe numerado mas alto del show (X.23.toe), si esta completo; si no, el que estaba abierto."""
    carpeta, abierto = lat['carpeta'], lat['toe']
    base = re.sub(r'(\.\d+)?\.toe$', '', abierto, flags=re.I)
    cands = []
    for p in glob.glob(os.path.join(carpeta, glob.escape(base) + '.*.toe')):
        m = re.search(r'\.(\d+)\.toe$', p, flags=re.I)
        if m and os.path.getsize(p) > 20000:
            cands.append((int(m.group(1)), p))
    if cands:
        return max(cands)[1]
    p = os.path.join(carpeta, abierto)
    return p if os.path.exists(p) and os.path.getsize(p) > 20000 else None


def abrir(lat):
    toe = mejor_toe(lat)
    if toe is None:
        avisar('no encontre un .toe completo en %s: no puedo reabrir' % lat.get('carpeta'))
        return False
    try:
        with open(os.path.join(TMP, 'td_retomar.json'), 'w', encoding='utf-8') as f:
            json.dump({'t': time.time(), 'aire': lat.get('aire', {}), 'toe': os.path.basename(toe)}, f)
    except OSError:
        pass
    if WIN:
        exe = os.path.join(lat.get('bin', ''), 'TouchDesigner.exe')
        if not os.path.exists(exe):
            avisar('no encuentro TouchDesigner.exe en %s' % lat.get('bin'))
            return False
        subprocess.Popen([exe, toe], cwd=lat['carpeta'], creationflags=0x00000008)   # DETACHED_PROCESS
    else:
        subprocess.Popen(['open', toe])
    log('ABRI   %s' % toe)
    return True


def vigilar():
    log('vigilante corriendo (latido: %s). Ctrl+C para salir.' % LATIDO)
    reinicios = []
    abierto_en = 0.0
    ultimo_estado = None
    while True:
        try:
            with open(VIVO, 'w', encoding='utf-8') as f:
                json.dump({'t': time.time(), 'pid': os.getpid(), 'reinicios': len(reinicios)}, f)
        except OSError:
            pass
        lat = leer_latido()
        ahora = time.time()
        if lat is not None:
            TEMA['ntfy'] = lat.get('ntfy', '') or ''
        if lat is None:
            estado = 'esperando a TD (abre el show con el modulo vig_watchdog armado)'
        elif lat.get('salida') == 'normal':
            estado = 'TD se cerro normal: no hago nada'
        elif not lat.get('armado'):
            estado = 'vig_watchdog desarmado en TD: no hago nada'
        elif ahora - abierto_en < GRACIA:
            estado = 'TD abriendo (%d s de gracia)' % (GRACIA - (ahora - abierto_en))
        else:
            edad = ahora - lat.get('t', 0)
            corre = vivo(lat.get('pid'))
            problema = None
            if not corre:
                problema = 'TD se cerro sin avisar (truena)'
            elif edad > CONGELADO:
                problema = 'TD congelado (%d s sin latido)' % edad
            if problema is None:
                estado = 'vigilando %s' % lat.get('toe')
            else:
                reinicios = [t for t in reinicios if ahora - t < VENTANA]
                if len(reinicios) >= MAX_REINICIOS:
                    avisar('%s, pero ya van %d reinicios en %d min: me rindo. Revisa el show.' % (problema, len(reinicios), VENTANA // 60))
                    lat['armado'] = False
                    try:
                        with open(LATIDO, 'w', encoding='utf-8') as f:
                            json.dump(lat, f)
                    except OSError:
                        pass
                    time.sleep(CADA)
                    continue
                avisar(problema + ': reabriendo')
                if corre:
                    matar(lat['pid'])
                    time.sleep(3)
                if abrir(lat):
                    reinicios.append(ahora)
                    abierto_en = time.time()
                estado = 'reabriendo'
        if estado != ultimo_estado and not estado.startswith('TD abriendo'):
            log(estado)
            ultimo_estado = estado
        time.sleep(CADA)


if __name__ == '__main__':
    try:
        vigilar()
    except KeyboardInterrupt:
        log('vigilante cerrado (Ctrl+C)')
        try:
            os.remove(VIVO)
        except OSError:
            pass
