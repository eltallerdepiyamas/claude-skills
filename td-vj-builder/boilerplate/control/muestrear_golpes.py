# muestrear_golpes.py — cuenta golpes de KICK y SNARE (master_audio) y el maximo de las senales crudas.
#   1a vez instala un contador temporal; 2a vez (unos segundos despues) imprime golpes/segundo y lo quita.
A = op('/project2/audio')
AA = A.op('audioAnalysis')
x = A.op('_cuenta_golpes')
if x is not None and x.fetch('t0', None, search=False) is None:
    x.destroy()
    x = None
if x is None:
    x = A.create(chopexecuteDAT, '_cuenta_golpes')
    x.par.chop = A.op('master_audio')
    x.par.channel = 'kick snare'
    x.par.offtoon = True
    x.par.valuechange = False
    x.text = '\n'.join([
        'def onOffToOn(channel, sampleIndex, val, prev):',
        "    d = dict(me.fetch('n', {}, search=False)); d[channel.name] = d.get(channel.name, 0) + 1; me.store('n', d)",
        '    return', ''])
    x.store('t0', absTime.seconds)
    print('contando... correr otra vez en unos segundos')
else:
    dt = absTime.seconds - x.fetch('t0')
    n = x.fetch('n', {}, search=False)
    m = x.fetch('m', {}, search=False)
    print('%.1f s' % dt, 'golpes', dict(n), {k: round(v, 3) for k, v in m.items() if not k.endswith(('_n', '_s'))},
          'prom', {k: round(m[k + '_s'] / max(1, m[k + '_n']), 3) for k in ('kick_crudo', 'snare_onset') if k + '_n' in m})
    print('umbral kick', AA.par.Kickthresh.eval(), 'snare', AA.par.Snarethresh.eval(), 'tiempo', op('/project2/show').par.Audiotiempo.eval())
    x.destroy()
