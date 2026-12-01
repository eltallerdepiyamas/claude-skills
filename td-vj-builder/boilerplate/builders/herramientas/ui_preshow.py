# ui_preshow.py — boton CHECK en la barra de la UI de perform (PRE-SHOW CHECK, 2026-12-01). Idempotente.
# setup_ui.py lo corre antes de ui_barra.py (la barra lo pone con las acciones, a la izquierda de GUARDAR).
#   Toque = corre control/preshow_check.py (solo lee, ~0.2 s) y abre la hoja con el resultado.
#   Toque en la hoja = la cierra. La pastilla se queda con el ultimo resultado:
#   gris "CHECK PRE-SHOW" (no se ha corrido o tiene mas de una hora) · verde LISTO · ambar N AVISOS · rojo N POR ARREGLAR.
U = op('/project2/ui_perform')
VERDE = (0.20, 0.85, 0.45)

MOD = r'''# uimod_preshow — boton CHECK y su hoja (lo escribe builders/herramientas/ui_preshow.py; no editar aqui)
import time
VIGENTE = 3600          # segundos que el resultado sigue "fresco" en la pastilla
MARCA = {'mal': 'X', 'ojo': '!', 'ok': '✓'}


def datos():
    return op('/project2').fetch('preshow_check', None, search=False)


def estado():
    """0 = sin correr o viejo · 1 = listo · 2 = avisos · 3 = algo en rojo."""
    d = datos()
    if not d or time.time() - parent().fetch('preshow_t', 0, search=False) > VIGENTE:
        return 0
    return {'ok': 1, 'ojo': 2, 'mal': 3}[d['nivel']]


def texto():
    e = estado()
    if e == 0:
        return 'CHECK PRE-SHOW'
    n = {k: sum(1 for i in datos()['items'] if i[0] == k) for k in ('mal', 'ojo')}
    return {1: '●  LISTO', 2: '●  %d AVISOS' % n['ojo'], 3: '●  %d POR ARREGLAR' % n['mal']}[e]


def ver():
    """Abierta solo si se abrio en ESTA sesion de TD (el storage se guarda con el .toe: al reabrir salia abierta)."""
    import os
    return parent().fetch('preshow_ver', 0, search=False) == os.getpid()


def hoja():
    d = datos()
    if not d:
        return 'Revisando...'
    L = ['%s  ·  %s' % (d['resumen'], d['cuando']), '']
    grupo = None
    for nivel, titulo, detalle in d['items']:
        if nivel != grupo:
            grupo = nivel
            L.append({'mal': 'ARREGLAR ANTES DE ABRIR PUERTAS', 'ojo': 'REVISAR', 'ok': 'BIEN'}[nivel])
        det = detalle if len(detalle) <= 150 else detalle[:147] + '...'
        L.append('  %s   %s  —  %s' % (MARCA[nivel], titulo, det))
    L += ['', 'Toca la hoja para cerrar · CHECK otra vez para volver a revisar · control/preshow_reporte.txt']
    return chr(10).join(L)


def correr():
    p = project.folder + '/control/preshow_check.py'
    try:
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals()))
    except Exception as e:
        op('/project2').store('preshow_check', {'cuando': time.strftime('%H:%M'), 'resumen': 'EL CHECK FALLO',
                                                 'nivel': 'mal', 'items': [('mal', 'PRE-SHOW CHECK', repr(e)[:200])]})
    parent().store('preshow_t', time.time())


def elegir(tipo, dato):
    if tipo != 'PRESHOW':
        return False
    if dato == 'cerrar':
        parent().store('preshow_ver', 0)
    else:
        import os
        parent().store('preshow_ver', os.getpid())      # el pid de ESTE TD: al reabrir ya no coincide
        op('/project2').unstore('preshow_check')
        pf = op('perf_carga')          # el rendimiento se toma AL TOCAR (el cuadro del check pesa mas que uno normal)
        if pf is not None and pf['fps'] is not None and pf['msec'] is not None:
            op('/project2').store('preshow_perf', (time.time(), float(pf['fps']), float(pf['msec'])))
        run("op(%r).module.correr()" % me.path, delayFrames=2)      # que se vea la hoja ("Revisando...") antes
    return True
'''

if U is None:
    raise SystemExit('[alto] falta /project2/ui_perform (correr setup_ui.py)')
m = U.op('uimod_preshow') or U.create(textDAT, 'uimod_preshow')
m.text = MOD
m.nodeX, m.nodeY = -600, -750
L = "op('uimod_preshow').module"

b = texto(U, 'btn_preshow', 0, U.height - 48, 130, 40, L + '.texto()', CTRL, 13, expr=True, negrita=True)
for i, ch in enumerate('rgb'):
    getattr(b.par, 'fontcolor' + ch).expr = '[%g, %g, %g, %g][%s.estado()]' % (TXT[i], VERDE[i], AMBAR[i], ROJO[i], L)
b.store('tipo', 'PRESHOW')
b.store('dato', 'correr')

# la hoja: encima de todo, centrada; el toque la cierra (btn_* = la escucha th_click)
W, H = U.width, U.height
hw, hh = min(1200, W - 80), H - 140
h = texto(U, 'btn_preshow_hoja', (W - hw) // 2, 50, hw, hh, L + '.hoja()', SUP, 15, expr=True)
setp(h, ['alignx'], 'left')
setp(h, ['aligny'], 'top')
for n, v in (('textpaddingl', 36), ('textpaddingr', 36), ('textpaddingt', 30), ('textpaddingb', 30)):
    setp(h, [n], v)
for n in ('fontsizex', 'fontsize'):          # la hoja parte renglones; no hace falta encoger por el mas largo
    q = getattr(h.par, n, None)
    if q is not None:
        q.mode = ParMode.CONSTANT
        q.val = 15
        break
for k, ch in enumerate('rgb'):
    setp(h, ['bordera' + ch], TXT2[k])
for n in ('leftborder', 'rightborder', 'topborder', 'bottomborder'):
    setp(h, [n], 'bordera')
setp(h, ['layer'], 50)
h.par.display.expr = L + '.ver()'
h.store('tipo', 'PRESHOW')
h.store('dato', 'cerrar')
print('[ok] CHECK PRE-SHOW en la barra')
