"""Sheet of installed mod icon textures decoded from the mod's Icon_System.arc: python3 installed_sheet.py <out.png> <prefix regex>"""
import sys, re, numpy as np
sys.path[:0] = ['/home/claude', '/home/claude/iconjob']
from bntxmerge import unsarc, textures
import bc7view
d, o, s, e = unsarc('/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Textures/Icon_System.arc.zst')
T = [t for t in textures(bytes(d[o + s:o + e])) if re.match(sys.argv[2], t.name.decode())]
per = 12; rows = (len(T) + per - 1) // per; C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(44 * rows)]
for i, t in enumerate(T):
    im = np.array(bc7view.decode_any(t), float); r, c = divmod(i, per)
    for y in range(40):
        for x in range(40): al = im[y, x, 3] / 255; C[r * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
bc7view.png(sys.argv[1], C, 3); print(len(T))
