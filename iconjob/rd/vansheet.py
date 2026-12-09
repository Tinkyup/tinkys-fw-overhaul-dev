"""Vanilla skill icons sheet for style reference: python3 vansheet.py <out.png> [start] [count]"""
import sys, numpy as np
sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
import redesign as R, bc7view
names = sorted(n for n in R.SK if n.startswith('IconSkill_SID_'))
st = int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 96
sel = names[st:st + n]; per = 12; rows = (len(sel) + per - 1) // per
canvas = [[(40, 40, 48, 255)] * (per * 44) for _ in range(rows * 44)]
for i, nm in enumerate(sel):
    im = R.src(nm); r, c = divmod(i, per)
    for y in range(40):
        for x in range(40):
            p = im[y, x]; al = p[3] / 255; canvas[r * 44 + y][c * 44 + x] = tuple(int(p[j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
bc7view.png(sys.argv[1], canvas, 3); print(len(names))
