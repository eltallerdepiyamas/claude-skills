# setup_golpes_audio.py — deteccion de golpes (KICK / SNARE) que se entiende y se ajusta desde la UI.
#   El snare de audioAnalysis era "todo lo agudo arriba de 3500 Hz": con hats y platillos se quedaba en 1 siempre.
#   Ahora cuenta como golpe solo cuando lo agudo SUBE sobre su promedio (onset): agudo - promedio lento.
#   Hub /project2/show -> Audio, seccion GOLPES: Umbral kick, Umbral snare (van a audioAnalysis). EN VIVO los muestra.
#   Idempotente.
AA = op('/project2/audio/audioAnalysis')
S = op('/project2/show')
PROM_S = 0.6           # segundos del promedio lento del agudo

m16, m9 = AA.op('math16'), AA.op('math9')
prom = AA.op('snare_prom') or AA.create(lagCHOP, 'snare_prom')
prom.par.lag1, prom.par.lag2 = PROM_S, PROM_S
prom.inputConnectors[0].connect(m16)
on = AA.op('snare_onset') or AA.create(mathCHOP, 'snare_onset')
on.par.chopop = 'sub'                  # Combine CHOPs: entrada 1 - entrada 2
on.inputConnectors[0].connect(m16)
on.inputConnectors[1].connect(prom)
m9.inputConnectors[0].connect(on)
# golpe limpio como el kick: un disparo de 0.1 s y no se vuelve a disparar en 0.2 s (los hats ya no lo tienen prendido)
lg, ns = AA.op('logic2'), AA.op('nullsnareSignal')
tr = AA.op('snare_trigger')
if tr is None:
    tr = AA.copy(AA.op('trigger1'), name='snare_trigger')
tr.par.retrigger = 0.2
tr.inputConnectors[0].connect(lg)
ns.inputConnectors[0].connect(tr)
tr.nodeX, tr.nodeY = lg.nodeX + 75, lg.nodeY - 80
prom.nodeX, prom.nodeY = m16.nodeX + 150, m16.nodeY - 120
on.nodeX, on.nodeY = m16.nodeX + 300, m16.nodeY - 60

# --- hub: seccion GOLPES en la pagina Audio
pg = [g for g in S.customPages if g.name == 'Audio'][0]
if not hasattr(S.par, 'Hgolpes'):
    pg.appendHeader('Hgolpes', label='GOLPES (KICK Y SNARE)')
S.par.Hgolpes.label = 'GOLPES (KICK Y SNARE)'          # titulos de seccion en MAYUSCULAS (regla de la UI)
for nom, lab, dflt, src in (('Kickumbral', 'Umbral kick', 0.2, 'Kickthresh'), ('Snareumbral', 'Umbral snare', 0.3, 'Snarethresh')):
    if not hasattr(S.par, nom):
        p = pg.appendFloat(nom, label=lab)[0]
        p.normMin, p.normMax, p.min, p.clampMin = 0, 1, 0, True
        p.default = dflt
        p.val = dflt
    # que diga que hace (2026-11-30): el umbral es que tan fuerte tiene que pegar para contar como golpe
    getattr(S.par, nom).label = lab + ' (mas alto = detecta menos)'
    getattr(AA.par, src).expr = "op('/project2/show').par.%s" % nom
print('[ok] snare por golpe (onset) + Umbral kick/snare en hub -> Audio ->', on.path)
