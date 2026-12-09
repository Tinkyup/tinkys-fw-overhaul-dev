"""Preview of the restyle pass: python3 restyle_sheet.py <out.png> <module> [start] [count]  (rows of 8: current over restyled)"""
import sys, importlib, numpy as np
sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
import restyle, bc7view
m = importlib.import_module(sys.argv[2]); D = m.DESIGNS
st = int(sys.argv[3]) if len(sys.argv) > 3 else 0; n = int(sys.argv[4]) if len(sys.argv) > 4 else len(D); D = D[st:st + n]
per = 8; rows = (len(D) + per - 1) // per; C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(88 * rows)]
for i, (k, fn) in enumerate(D):
    new, st_ = restyle.restyled(fn); old = np.asarray(fn(), float)
    if st_ != 'ok': print(i, k, st_)
    r, c = divmod(i, per)
    for t, im in enumerate((old, new)):
        im = np.clip(np.round(im), 0, 255)
        for y in range(40):
            for x in range(40): al = im[y, x, 3] / 255; C[r * 88 + t * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
bc7view.png(sys.argv[1], C, 3)
