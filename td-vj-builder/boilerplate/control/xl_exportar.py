# xl_exportar.py — (en TD) escribe control/xl_datos.json con lo que ensena la UI de perform, para que
# control/gen_companion_xl.py arme el Stream Deck + XL como ESPEJO de la UI (2026-12-01).
#   visuales / escenas / fx : cada thumb con su dato (lo que manda ui_lib.elegir), nombre y pad ("10-1")
#   mezcla                  : los modos de MEZCLA (clave, etiqueta)
#   fxg                     : que FX globales hay (fb · cb · vveb)
#   tempo                   : si hay TAP / BPM (modulo audio_tempo)
import json
U = op('/project2/ui_perform')


def thumbs(pref):
    out = []
    for c in sorted([c for c in U.children if c.name.startswith(pref) and c.isPanel and c.name[len(pref):].isdigit()],
                    key=lambda c: int(c.name[len(pref):])):
        lab = U.op(c.name.replace('th_', 'lab_'))
        txt = lab.par.text.eval() if lab is not None else c.name
        nombre, _, pad = txt.partition('   ')
        out.append({'dato': str(c.fetch('dato', '', search=False)), 'nombre': nombre.strip(), 'pad': pad.strip()})
    return out


d = {'visuales': thumbs('th_visual_'), 'escenas': thumbs('th_escena_'), 'fx': thumbs('th_fx_')}
ml = op('/project1/blend_vis_esc/mezcla_lib')
d['mezcla'] = [{'clave': k, 'etiqueta': l} for k, l in ml.module.MODOS] if ml is not None else []
d['fxg'] = [k for k, p in (('fb', '/project1/feedback_HSV1'), ('cb', '/project1/curcuitBending1'), ('vveb', '/project1/lzx_vveb'))
            if op(p) is not None]
d['tempo'] = hasattr(op('/project2/show').par, 'Tempobpm')
d['golpe'] = hasattr(op('/project1/blend_vis_esc').par, 'Golpecctv') if op('/project1/blend_vis_esc') else False
d['proyecto'] = project.name
ruta = project.folder + '/control/xl_datos.json'
with open(ruta, 'w', encoding='utf-8') as f:
    json.dump(d, f, indent=1, ensure_ascii=False)
print('[ok] xl_datos.json: %d visuales · %d escenas · %d fx · %d modos de mezcla · fxg %s · tempo %s' % (
    len(d['visuales']), len(d['escenas']), len(d['fx']), len(d['mezcla']), d['fxg'], d['tempo']))
