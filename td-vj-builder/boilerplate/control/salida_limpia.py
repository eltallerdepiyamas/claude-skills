# salida limpia: apaga los FX globales (Feedback, Circuit B., VVeb) y la MEZCLA visual + escena.
P1 = op('/project1')
S = op('/project2/show')
P1.op('feedback_HSV1').par.On = False
P1.op('curcuitBending1').par.On = False
if hasattr(S.par, 'Vvebon'):
    S.par.Vvebon = False
bl = P1.op('blend_vis_esc')
if bl is not None and hasattr(bl.par, 'On'):
    bl.par.On = False
print('[ok] FX globales y mezcla apagados · Circuit Power =', P1.op('curcuitBending1').par.Power.eval(),
      '· mezcla On =', bl.par.On.eval() if bl is not None else None)
