# prueba_audio_low.py — botones AUDIO / LOW de la vista EN VIVO (VISUAL): mueve AUDIO 1 al slot 3 y LOW al slot 2,
# los apaga con otro toque y deja todo como estaba.
U = op('/project2/ui_perform')
L = U.op('ui_lib').module
m = U.op('uimod_sliders').module
o = U.op('ui_lib').module.activo('VISUAL')
antes = (o.par.Audiotarget.eval(), o.par.Audioreact.eval(), o.par.Bajotarget.eval())
r = []
L.elegir('VISTAAUDIO', 'VISUAL:2'); r.append(('AUDIO en 3', o.par.Audiotarget.eval(), o.par.Audioreact.eval(), [m.es_audio('VISUAL', i) for i in range(5)]))
L.elegir('VISTAAUDIO', 'VISUAL:2'); r.append(('AUDIO otra vez = apagado', o.par.Audioreact.eval()))
L.elegir('VISTALOW', 'VISUAL:1'); r.append(('LOW en 2', o.par.Bajotarget.eval(), [m.es_low('VISUAL', i) for i in range(5)]))
L.elegir('VISTALOW', 'VISUAL:1'); r.append(('LOW otra vez = nada', o.par.Bajotarget.eval()))
o.par.Audiotarget, o.par.Audioreact, o.par.Bajotarget = antes
for x in r:
    print('[prueba_audio_low]', x)
print('[prueba_audio_low] regresado a', antes)
