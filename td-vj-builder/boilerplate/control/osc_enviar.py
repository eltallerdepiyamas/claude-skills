# osc_enviar.py — manda un mensaje OSC a TD como lo haria Companion (FUERA de TD, para probar el Stream Deck sin el).
#   python control/osc_enviar.py /td/xl/elegir "MEZCLAGOLPE|Golpecctv"
#   python control/osc_enviar.py /td/visual 2          (enteros si el argumento es numero)
# Puerto 7010 (el oscin1 de escena_modular). Sin dependencias.
import socket, struct, sys


def _pad(b):
    return b + b'\0' * (4 - len(b) % 4)


def mensaje(direccion, *args):
    tipos, datos = ',', b''
    for a in args:
        if isinstance(a, int):
            tipos += 'i'
            datos += struct.pack('>i', a)
        elif isinstance(a, float):
            tipos += 'f'
            datos += struct.pack('>f', a)
        else:
            tipos += 's'
            datos += _pad(str(a).encode('utf-8'))
    return _pad(direccion.encode()) + _pad(tipos.encode()) + datos


def _valor(t):
    try:
        return int(t)
    except ValueError:
        try:
            return float(t)
        except ValueError:
            return t


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__ if __doc__ else 'uso: osc_enviar.py /direccion [args]')
    m = mensaje(sys.argv[1], *[_valor(a) for a in sys.argv[2:]])
    socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(m, ('127.0.0.1', 7010))
    print('enviado', sys.argv[1:], '->', '127.0.0.1:7010')
