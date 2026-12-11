#!/usr/bin/env python3
"""preparar_ia.py — deja la IA de la plantilla LISTA EN ESTA COMPU, en disco local (no en Google Drive).

FUERA de TD, una vez por compu (y cuando cambie la lista de MODELOS):

    python control/preparar_ia.py                 # onnxruntime + modelos (~150 MB)  -> D:/td_ia (o C:/td_ia)
    python control/preparar_ia.py --revisar       # solo revisa que todo este completo (no baja nada)
    python control/preparar_ia.py --pesados       # + Demucs para stems (~800 MB, CPU)
    python control/preparar_ia.py --carpeta E:/td_ia

Por que local (2026-12-01): en Google Drive los .onnx y las DLL de _recursos_td quedaron CORTADOS (Drive reporta
el tamano completo pero entrega ~150 KB) y la IA dejo de arrancar. Aqui cada archivo se revisa con su huella sha256.
Los modulos (ia_recorte, ia_profundidad, ia_pintura) buscan primero en D:/td_ia y C:/td_ia, luego en _recursos_td.

Necesita Python 3.11 (el mismo que trae TouchDesigner 2023: el worker de la IA corre con el python.exe de TD y
carga onnxruntime de aqui). Solo Windows (DirectML). All-In-One (cues del setlist) no va aqui: pide compilar
NATTEN y madmom con Visual Studio (ver D:/td_ia/LEEME.txt de la compu donde se armo).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

# (archivo dentro de la carpeta, url, sha256, para que)
MODELOS = [
    ('modelos/rvm_mobilenetv3_fp32.onnx',
     'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx',
     '88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828', 'ia_recorte (GPL-3.0)'),
    ('modelos/depth_anything_v2_small_fp16.onnx',
     'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_fp16.onnx',
     '2df6223f206b5164e21f664ace61dabeb9bb6a49b8b5a3e00510b4807d0f5b04', 'ia_profundidad (Apache-2.0)'),
    # MediaPipe Hands, landmarks (21 puntos por mano, entrada 224x224); OpenCV Zoo, Apache-2.0
    ('modelos/manos/handpose_mediapipe_2023feb.onnx',
     'https://huggingface.co/opencv/handpose_estimation_mediapipe/resolve/main/handpose_estimation_mediapipe_2023feb.onnx',
     'db0898ae717b76b075d9bf563af315b29562e11f8df5027a1ef07b02bef6d81c', 'manos (Apache-2.0)'),
]
ESTILO_URL = ('https://media.githubusercontent.com/media/onnx/models/main/validated/vision/style_transfer/'
              'fast_neural_style/model/%s-9.onnx')
ESTILOS = {
    'mosaic': 'fa646dedade881243f8d5a2ceb7de2b93675b21fc24f7482894ac4851a9a0a47',
    'candy': '9d11a3529d1e547da6ae07201d93484dbab2ec0a3614535752c8f40f0fe2968a',
    'rain-princess': '4162912e6f75fedef6f810ae989b9e10d3d5d43308dab34b027c850cf255e152',
    'udnie': '8656b6ce7dec8f22ee13c2d557d6b67bd6f550dde88d0f2e7c9972aeb765cc0d',
    'pointilism': '5ee2b8d4d6bc60a777f54e0fe96a1b717360a004b79d56c67390d4a975b14d98',
}
# modelos que vienen dentro de un paquete (.tar.gz) de PINTO_model_zoo: (archivo, url, dentro del paquete, sha256, para que)
PAQUETES = [
    ('modelos/pose/movenet_lightning_v4.onnx',
     'https://s3.ap-northeast-2.wasabisys.com/pinto-model-zoo/115_MoveNet/lightning_v4/resources.tar.gz',
     'saved_model/model_float32.onnx',
     'cef71b1defc141f5314f0bc550ff4b2df637e572d77e0f598566fc62338d32b4', 'pose, Apache-2.0'),
    # MediaPipe Face Mesh V2 (478 puntos de la cara, entrada 256x256)
    ('modelos/cara/facemesh_v2_256.onnx',
     'https://s3.ap-northeast-2.wasabisys.com/pinto-model-zoo/410_FaceMeshV2/resources.tar.gz',
     'face_landmarks_detector_1x3x256x256.onnx',
     '70fe4e14169ca084b03b8103077a4051296e07939a19c1fdfd1f18b3792b4048', 'cara, Apache-2.0'),
]

ok_total = []


def msg(marca, txt):
    print('%s %s' % (marca, txt), flush=True)
    if marca == '[X]':
        ok_total.append(txt)


def sha(ruta):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def bajar(url, destino):
    """Baja a un archivo temporal en la misma carpeta y luego lo pone en su lugar (nunca deja uno a medias)."""
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + '.bajando'
    req = urllib.request.Request(url, headers={'User-Agent': 'preparar_ia'})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(tmp, destino)


def archivo(car, rel, url, huella, para, revisar):
    ruta = os.path.join(car, rel)
    if os.path.exists(ruta) and sha(ruta) == huella:
        msg('[ok]', '%s (%s)' % (rel, para))
        return True
    if revisar:
        msg('[X]', '%s %s (%s)' % (rel, 'cortado / distinto' if os.path.exists(ruta) else 'falta', para))
        return False
    print('     bajando %s ...' % rel, flush=True)
    bajar(url, ruta)
    if sha(ruta) != huella:
        msg('[X]', '%s bajo distinto (la huella no coincide): revisar la url' % rel)
        return False
    msg('[ok]', '%s bajado (%s)' % (rel, para))
    return True


def paquete(car, rel, url, dentro, huella, para, revisar):
    ruta = os.path.join(car, rel)
    if os.path.exists(ruta) and sha(ruta) == huella:
        msg('[ok]', '%s (%s)' % (rel, para))
        return
    if revisar:
        msg('[X]', '%s falta (%s)' % (rel, para))
        return
    print('     bajando %s (paquete completo, se queda solo el modelo) ...' % rel, flush=True)
    with tempfile.TemporaryDirectory(dir=car) as t:
        tgz = os.path.join(t, 'paquete.tar.gz')
        bajar(url, tgz)
        with tarfile.open(tgz) as z:
            z.extract(dentro, t)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        shutil.move(os.path.join(t, dentro), ruta)
    if sha(ruta) != huella:
        msg('[X]', '%s distinto (la huella no coincide)' % rel)
    else:
        msg('[ok]', '%s bajado (%s)' % (rel, para))


def python311():
    """El Python 3.11 de esta compu (py launcher o rutas comunes)."""
    try:
        r = subprocess.run(['py', '-3.11', '-c', 'import sys; print(sys.executable)'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except OSError:
        pass
    for c in (os.path.expandvars(r'%LOCALAPPDATA%\Programs\Python\Python311\python.exe'), r'C:\Python311\python.exe'):
        if os.path.exists(c):
            return c
    return None


def venv(car, nombre, paquetes, revisar, extra_index=None):
    py = os.path.join(car, nombre, 'Scripts', 'python.exe')
    if not os.path.exists(py):
        if revisar:
            msg('[X]', '%s no existe' % nombre)
            return None
        base = python311()
        if base is None:
            msg('[X]', 'no hay Python 3.11 (el de TD 2023): instalarlo de python.org y volver a correr esto')
            return None
        print('     creando %s con %s ...' % (nombre, base), flush=True)
        subprocess.run([base, '-m', 'venv', os.path.join(car, nombre)], check=True)
    if not revisar:
        cmd = [py, '-m', 'pip', 'install', '-q', '--disable-pip-version-check'] + paquetes
        if extra_index:
            cmd += ['--index-url', extra_index]
        env = dict(os.environ, PIP_CONFIG_FILE=os.devnull)          # sin indices raros del pip.ini de la compu
        subprocess.run(cmd, check=True, env=env)
    return py


def probar_onnx(py, car):
    """Carga cada modelo con onnxruntime + DirectML en el venv: si carga, sirve."""
    codigo = ("import onnxruntime as o, glob, sys\n"
              "o.set_default_logger_severity(3)\n"
              "for f in sorted(glob.glob(sys.argv[1] + '/modelos/**/*.onnx', recursive=True)):\n"
              "    if f.endswith('-9.onnx'): continue\n"
              "    try:\n"
              "        s = o.InferenceSession(f, providers=['DmlExecutionProvider', 'CPUExecutionProvider'])\n"
              "        print('[ok] carga', f.replace(chr(92), '/').split('/modelos/')[1], s.get_providers()[0])\n"
              "    except Exception as e:\n"
              "        print('[X] no carga', f, str(e)[:120])\n")
    r = subprocess.run([py, '-c', codigo, car], capture_output=True, text=True)
    for l in r.stdout.splitlines():
        msg(l[:4], l[5:])
    if r.returncode:
        msg('[X]', 'onnxruntime no arranca: ' + r.stderr.strip()[-200:])


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    a = argparse.ArgumentParser()
    a.add_argument('--carpeta', default=None)
    a.add_argument('--revisar', action='store_true')
    a.add_argument('--pesados', action='store_true')
    o = a.parse_args()
    if not sys.platform.startswith('win'):
        print('[X] por ahora solo Windows (DirectML)')
        return 1
    car = o.carpeta or ('D:/td_ia' if os.path.isdir('D:/') else 'C:/td_ia')
    if 'Mi unidad' in car or 'Google Drive' in car:
        print('[X] no en Google Drive: ahi se cortan los archivos grandes. Usa un disco local.')
        return 1
    os.makedirs(car, exist_ok=True)
    print('==== preparar_ia en %s%s' % (car, ' (solo revisar)' if o.revisar else ''), flush=True)

    py = venv(car, 'venv_onnx', ['onnxruntime-directml', 'numpy', 'onnx'], o.revisar)
    for rel, url, huella, para in MODELOS:
        archivo(car, rel, url, huella, para, o.revisar)
    sys.path.insert(0, os.path.join(RAIZ, 'modulos', 'ia_pintura'))
    for e, huella in ESTILOS.items():
        if archivo(car, 'modelos/estilo/%s-9.onnx' % e, ESTILO_URL % e, huella, 'ia_pintura', o.revisar):
            dyn = os.path.join(car, 'modelos', 'estilo', e + '-dyn.onnx')
            if not os.path.exists(dyn) and not o.revisar and py:
                # la copia con alto / ancho libres (preparar_modelos.dinamico) se hace con el onnx del venv
                subprocess.run([py, '-c', "import sys; sys.path.insert(0, sys.argv[1]); import preparar_modelos as p; "
                                "p.dinamico(sys.argv[2], sys.argv[3])",
                                os.path.join(RAIZ, 'modulos', 'ia_pintura'),
                                os.path.join(car, 'modelos', 'estilo', e + '-9.onnx'), dyn], check=True)
            if not os.path.exists(dyn):
                msg('[X]', 'modelos/estilo/%s-dyn.onnx falta (correr sin --revisar)' % e)
    for rel, url, dentro, huella, para in PAQUETES:
        paquete(car, rel, url, dentro, huella, para, o.revisar)
    if py:
        probar_onnx(py, car)
    if o.pesados:
        venv(car, 'venv_demucs', ['torch', 'torchaudio'], o.revisar, 'https://download.pytorch.org/whl/cpu')
        dm = venv(car, 'venv_demucs', ['demucs', 'soundfile'], o.revisar)
        if dm:
            msg('[ok]', 'Demucs listo: %s -m demucs -n htdemucs -o %s/stems "cancion.mp3"' % (dm, car))
    print('==== %s' % ('TODO LISTO' if not ok_total else 'FALTAN %d: %s' % (len(ok_total), '; '.join(ok_total))))
    return 0 if not ok_total else 1


if __name__ == '__main__':
    sys.exit(main())
