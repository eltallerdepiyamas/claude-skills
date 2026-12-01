# inspeccionar_vveb.py: carga VVeb.tox en /project2/_inspec_vveb, lista lo que trae y se borra.
# Uso: mcp correr_script control/inspeccionar_vveb.py
import json

TOX = project.folder + '/_referencia/LZX/VVeb.tox'
ROOT = op('/project2')
NOMBRE = '_inspec_vveb'

prev = ROOT.op(NOMBRE)
if prev is not None:
    prev.destroy()

try:
    comp = ROOT.loadTox(TOX)
    comp.name = NOMBRE
except Exception as e:
    print('[fallo loadTox]', e)
    raise

info = {
    'path': comp.path,
    'tipo': comp.OPType,
    'n_in': len(comp.inputConnectors),
    'n_out': len(comp.outputConnectors),
    'custom_pages': [p.name for p in comp.customPages],
    'custom_pars': [],
    'hijos_tipo': {},
}

for pg in comp.customPages:
    for p in pg.pars:
        info['custom_pars'].append({
            'pagina': pg.name,
            'nombre': p.name,
            'label': p.label,
            'tipo': p.style,
            'default': str(p.default) if hasattr(p, 'default') else None,
            'min': p.normMin if hasattr(p, 'normMin') else None,
            'max': p.normMax if hasattr(p, 'normMax') else None,
        })

for ch in comp.children:
    info['hijos_tipo'][ch.OPType] = info['hijos_tipo'].get(ch.OPType, 0) + 1

info['total_hijos'] = len(list(comp.children))

# salidas / outs del tox
outs = [o for o in comp.children if o.OPType.endswith('outTOP') or o.OPType.endswith('outCHOP')]
info['outs'] = [o.name for o in outs]

# entradas / ins
ins = [o for o in comp.children if o.OPType.endswith('inTOP') or o.OPType.endswith('inCHOP')]
info['ins'] = [o.name for o in ins]

print(json.dumps(info, indent=2, ensure_ascii=False))

comp.destroy()
print('[ok] inspeccion terminada; componente temporal destruido')
