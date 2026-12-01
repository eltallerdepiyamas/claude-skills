# aplicar_stock_default.py: pone el video de proyecto.json (camaras.stock_default) en cada
# camN_stock de /project2/base17/escena_modular, PERO solo si todavia apunta al sample Banana
# de TD (asi no pisa stocks que ya se cambiaron a mano por show). Idempotente.
# Lo corre armar.py; en el boilerplate se puede correr directo para probar.
import json
import os

F = project.folder
E = op('/project2/base17/escena_modular')
cfg_path = F + '/proyecto.json'

if E is None:
    raise SystemExit('[alto] no existe /project2/base17/escena_modular')
if not os.path.exists(cfg_path):
    raise SystemExit('[alto] falta proyecto.json')

cfg = json.load(open(cfg_path, encoding='utf-8'))
rel = (cfg.get('camaras') or {}).get('stock_default') or ''
if not rel:
    print('[--] camaras.stock_default vacio: nada que aplicar')
else:
    absp = F + '/' + rel if not os.path.isabs(rel) else rel
    if not os.path.exists(absp):
        print('[aviso] el archivo no existe: %s' % absp)
    cambios = []
    for i in range(1, 7):
        o = E.op('cam%d_stock' % i)
        if o is None:
            continue
        p = o.par.file
        # solo lo tocamos si sigue apuntando al sample Banana (lo que deja entradas.py de fabrica)
        if 'samplesFolder' in (p.expr or '') or 'Banana' in (p.expr or '') or p.eval() == '':
            if p.mode.name == 'EXPRESSION':
                p.expr = ''
            p.mode = ParMode.CONSTANT
            p.val = rel
            cambios.append(o.name)
    print('[ok] stock por default aplicado a %d camaras · %s' % (len(cambios), ', '.join(cambios) or '(ninguna; ya tenian otro)'))
