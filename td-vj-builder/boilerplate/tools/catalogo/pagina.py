# pagina.py — arma la pagina del CATALOGO DE VISUALES desde catalogo.json (fuera de TD).
#   python tools/catalogo/pagina.py   -> tools/catalogo/web/index.html + web/datos.json (thumbs embebidos)
# La pagina se publica como Artifact (index.html con datos.json al lado). Se rehace despues de indexar.py.
import base64, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, 'web')


def main():
    cat = json.load(open(os.path.join(AQUI, 'catalogo.json'), encoding='utf-8'))
    items = []
    for i in cat['items']:
        th = None
        if i.get('thumb') and os.path.isfile(os.path.join(AQUI, i['thumb'])):
            th = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(AQUI, i['thumb']), 'rb').read()).decode()
        vs = []
        for v in i['versiones']:
            vs.append(dict(
                importable=v['importable'], formato=v['formato'], fecha=v['fecha'], shaders=v['shaders'],
                assets=v.get('assets', []), sliders=v['sliders'], extras=v['extras'],
                colores=[c['par'] for c in v['colores']], feedback=v.get('feedback'),
                fuente=v['fuente'] if isinstance(v['fuente'], (str, list)) else None,
                lineas=v.get('lineas_shader', 0), descripcion=v['descripcion'],
                apariciones=[dict(show=a['show'], builder=a['builder'], carpeta=a['carpeta'], fecha=a['fecha'])
                             for a in v['apariciones']]))
        items.append(dict(id=i['id'], nombre=i['nombre'], tipo=i['tipo'], shows=i['shows'],
                          plantilla=i['en_plantilla'], etiquetas=i['etiquetas'],
                          familia=i.get('familia'), ia=i.get('ia', False), fecha=i['fecha'],
                          descripcion=i['descripcion'], thumb=th, versiones=vs))
    os.makedirs(WEB, exist_ok=True)
    with open(os.path.join(WEB, 'datos.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(generado=cat['generado'], items=items), f, ensure_ascii=False, separators=(',', ':'))
    print('datos.json: %d entradas, %.1f MB' % (len(items), os.path.getsize(os.path.join(WEB, 'datos.json')) / 1e6))


if __name__ == '__main__':
    main()
