# thumbs_chicos.py (2026-11-20) — reduce los thumbs de la UI (assets/thumbs/v*.jpg) a 480x270 fuera de TD (Python normal).
# Antes eran 1920x1080 (~900 KB): cambiar de pestana leia ~10 MB de Google Drive. Originales: Backup/thumbs_full_1120/.
# Uso: python control/thumbs_chicos.py   (solo toca los que sigan grandes)
import glob, os
from PIL import Image
W, H = 480, 270
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'thumbs')
antes = despues = n = 0
for f in sorted(glob.glob(os.path.join(base, 'v*.jpg'))):
    im = Image.open(f)
    if im.size[0] <= W:
        continue
    antes += os.path.getsize(f)
    im.convert('RGB').resize((W, H), Image.LANCZOS).save(f, 'JPEG', quality=88, optimize=True)
    despues += os.path.getsize(f)
    n += 1
print('%d thumbs reducidos: %.1f MB -> %.1f MB' % (n, antes / 2 ** 20, despues / 2 ** 20))
