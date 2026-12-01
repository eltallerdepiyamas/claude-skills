# ctl_gostream/desinstalar.py — quita el autocorte del GoStream (COMP y pagina Switcher). No toca Companion.
S = op('/project2/show')
c = S.op('gostream')
if c is not None:
    c.destroy()
for g in [g for g in S.customPages if g.name == 'Switcher']:
    g.destroy()
print('[ok] ctl_gostream desinstalado')
