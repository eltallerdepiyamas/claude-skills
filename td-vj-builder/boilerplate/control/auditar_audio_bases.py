# auditar_audio_bases.py — que mueve el audio en cada base construida (visuales 1-16, escena 17, FX 18-32, escenas de
# escena_modular) y con que fuerza. Escribe control/auditoria_audio.txt. No cambia nada.
#   slots = los 5 principales · target = el slider que mueve Energy · mult = Audiomult · bandas = Low/Mid/High prendidas
#   uniforms = u_low / u_mid / u_high / u_kick que el shader usa por su cuenta (movimiento extra, fuera del target)
#   warp = slots o extras con 'warp' / 'distor' / 'displace' en el nombre
import re
P2 = op('/project2')
out = []


def glsl_de(c):
    return [g for g in c.findChildren(type=glslTOP, maxDepth=3)]


def uniforms_audio(c):
    us = set()
    for g in glsl_de(c):
        for i in range(0, 40):
            n = getattr(g.par, 'vec%dname' % i, None)
            if n is None:
                break
            v = str(n.eval())
            if v in ('u_low', 'u_mid', 'u_high', 'u_kick', 'uLow', 'uMid', 'uHigh', 'uKick'):
                us.add(v)
    return sorted(us)


def revisar(c, tipo):
    h = getattr(c.par, 'Hprincipales', None)
    if h is None:
        return
    slots = [p for p in h.page.pars if p.style in ('Float', 'Int')][:5]
    nombres = [p.name for p in slots]
    tg = c.par.Audiotarget.eval() if hasattr(c.par, 'Audiotarget') else '-'
    bandas = '+'.join(b for b in ('Low', 'Mid', 'High') if getattr(c.par, b, None) is not None and getattr(c.par, b).eval())
    mult = round(c.par.Audiomult.eval(), 2) if hasattr(c.par, 'Audiomult') else '-'
    react = bool(c.par.Audioreact.eval()) if hasattr(c.par, 'Audioreact') else '-'
    warp = [p.name for p in c.customPars if re.search('warp|distor|displa|wobble|bend', p.name, re.I) and p.style in ('Float', 'Int')]
    nombre = c.fetch('nombre', c.name, search=False)
    out.append('%-6s %-9s %-22s slots=%s | target=%s mult=%s react=%s bandas=%s | uniforms=%s | warp=%s' % (
        tipo, c.name, str(nombre)[:22], nombres, tg, mult, react, bandas or '-', uniforms_audio(c) or '-', warp or '-'))


for n in range(1, 33):
    b = P2.op('base%d' % n)
    if b is None or not b.allowCooking:
        continue
    revisar(b, 'VIS' if n <= 16 else ('ESC' if n == 17 else 'FX'))
em = P2.op('base17/escena_modular')
if em is not None:
    for c in em.children:
        if c.isCOMP and hasattr(c.par, 'Hprincipales'):
            revisar(c, 'LAYOUT')
txt = '\n'.join(out)
open(project.folder + '/control/auditoria_audio.txt', 'w', encoding='utf-8').write(txt + '\n')
print('[auditoria] %d bases con contrato -> control/auditoria_audio.txt' % len(out))
