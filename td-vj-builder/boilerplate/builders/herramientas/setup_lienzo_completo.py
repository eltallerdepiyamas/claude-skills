# setup_lienzo_completo.py — imagen de prueba que YA es la salida completa (p.ej. el pixel map del venue a 3840x2160,
# con la pantalla en su esquina y la leyenda): se manda TAL CUAL a la salida, sin encogerla a la pantalla ni volverla
# a colocar en X/Y. Aplica al TEST PATTERN en modo imagen (show.Imagenarchivo; ahi va el pixel map del venue).
# Si la imagen es del tamano de la pantalla (2184x1248) sigue el camino normal. Idempotente; setup_pantalla_unica.py la corre.
L = op('/project1/led')
S = op('/project2/show')
glsl, nul = L.op('lienzo_led_glsl'), L.op('lienzo_led')

img = L.op('lienzo_img') or L.create(moviefileinTOP, 'lienzo_img')
img.par.file.expr = "op('/project2/show').par.Imagenarchivo.eval()"
img.nodeX, img.nodeY = glsl.nodeX, glsl.nodeY - 150

fit = L.op('lienzo_img_fit') or L.create(fitTOP, 'lienzo_img_fit')
fit.inputConnectors[0].connect(img)
fit.par.outputresolution = 'custom'
fit.par.resolutionw.expr = 'parent().par.Lienzow'
fit.par.resolutionh.expr = 'parent().par.Lienzoh'
fit.par.fit = 'fitbest'
fit.nodeX, fit.nodeY = glsl.nodeX + 150, glsl.nodeY - 150

# glow del TEST PATTERN (show.Glowon / Glowforma / Glowvel) solo dentro de la pantalla
gl = L.op('lienzo_glow') or L.create(glslTOP, 'lienzo_glow')
gl.inputConnectors[0].connect(fit)
txt = L.op('lienzo_glow_frag') or L.create(textDAT, 'lienzo_glow_frag')
txt.text = open(project.folder + '/shaders/global/lienzo_glow.frag', encoding='utf-8').read()   # texto directo, sin syncfile
txt.nodeX, txt.nodeY = glsl.nodeX + 300, glsl.nodeY - 300
gl.par.pixeldat = txt
gl.par.outputresolution = 'useinput'
S_ = "op('/project2/show').par."
U = [('uLienzo', ['parent().par.Lienzow', 'parent().par.Lienzoh']),
     ('uRect', ['parent().par.Posx', 'parent().par.Posy', S_ + 'W', S_ + 'H']),
     ('uTime', ['absTime.seconds']),
     ('uGlowforma', ['int(%sGlowforma.menuIndex)' % S_]),
     ('uGlowvel', [S_ + 'Glowvel']),
     ('uGlowon', ['int(%sGlowon.eval())' % S_])]
for i, (nom, exprs) in enumerate(U):
    getattr(gl.par, 'vec%dname' % i).val = nom
    for c, e in zip('xyzw', exprs):
        getattr(gl.par, 'vec%dvalue%s' % (i, c)).expr = e
gl.nodeX, gl.nodeY = glsl.nodeX + 300, glsl.nodeY - 150

sw = L.op('lienzo_sw') or L.create(switchTOP, 'lienzo_sw')
sw.inputConnectors[0].connect(glsl)
sw.inputConnectors[1].connect(gl)
sw.par.index.expr = ("1 if op('/project2/show').par.Pantallas.eval() and op('/project2/show').par.Patron.eval() == 'imagen' "
                     "and op('lienzo_img').width == parent().par.Lienzow.eval() "
                     "and op('lienzo_img').height == parent().par.Lienzoh.eval() else 0")
sw.nodeX, sw.nodeY = glsl.nodeX + 150, glsl.nodeY
nul.inputConnectors[0].connect(sw)
sw.comment = 'Imagen de prueba del tamano de la salida (pixel map del venue) va directo, sin recolocar.'
print('[ok] lienzo completo: %s %dx%d | salida %dx%d' % (img.par.file.eval(), img.width, img.height,
                                                         L.par.Lienzow.eval(), L.par.Lienzoh.eval()))
