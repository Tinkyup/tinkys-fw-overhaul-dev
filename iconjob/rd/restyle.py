"""Owner 2026-12-09: "all icons you designed are a bit too cartoonish, can you redesign them to fit the existing icons' theme".
Restyle pass over every redesigned icon (rd/pilot.py, b1..b6.py, bonds.py, personals.py), using vstyle.py's look taken from the
vanilla icons, without touching the design files:
- every paint() call a design makes is recorded (monkey-patched in each design module) and replayed on the same background;
- the cream symbol parts are enlarged x1.1 about the centre (closer to the game's big, frame-cut figures), drawn with a light
  gradient from the top left, and each sizeable part gets its lower-right half in a second tone (cream mixed with the
  background colour), like the game's half-shaded shields, hands and beasts;
- a faded echo of the whole symbol (x1.35, 15 %) and a soft light bloom go behind it; non-cream parts (gems, tints) are replayed as
  drawn, scaled the same way.
Designs that vstyle.py redraws outright (REDRAW) use those instead. restyled(fn) -> 40x40x4 float.
Check: replaying the recorded calls without the style reproduces fn() exactly (else the icon is left as it was and reported)."""
import sys; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
import numpy as np, redesign as RR
CREAM = np.array(RR.CREAM, float); N = 40
yy, xx = np.mgrid[0:N, 0:N] + .5
def scale(c, f, cx=20, cy=20):   # bilinear resample of a 40x40 coverage map, enlarged by f about (cx, cy)
    sx = (xx - cx) / f + cx - .5; sy = (yy - cy) / f + cy - .5
    x0 = np.floor(sx).astype(int); y0 = np.floor(sy).astype(int); fx = sx - x0; fy = sy - y0
    def g(y, x): ok = (x >= 0) & (x < N) & (y >= 0) & (y < N); return np.where(ok, c[np.clip(y, 0, N - 1), np.clip(x, 0, N - 1)], 0)
    return g(y0, x0) * (1 - fx) * (1 - fy) + g(y0, x0 + 1) * fx * (1 - fy) + g(y0 + 1, x0) * (1 - fx) * fy + g(y0 + 1, x0 + 1) * fx * fy
def labels(m):   # 4-connected components of a boolean 40x40 map
    lab = np.zeros(m.shape, int); n = 0
    for y in range(N):
        for x in range(N):
            if m[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n
                while st:
                    a, b = st.pop()
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < N and 0 <= d < N and m[c, d] and not lab[c, d]: lab[c, d] = n; st.append((c, d))
    return lab, n
def is_cream(col, alpha): return alpha >= .9 and np.abs(np.array(col, float) - CREAM).max() < 3
def record(fn):
    calls = []; orig = RR.paint
    def rec(img, cov, col, alpha=1.0):
        calls.append((np.array(img, float).copy(), np.array(cov, float).copy(), tuple(col), alpha)); return orig(img, cov, col, alpha)
    mods = [m for m in list(sys.modules.values()) if getattr(m, 'paint', None) is orig]
    for m in mods: m.paint = rec
    try: out = np.asarray(fn(), float)
    finally:
        for m in mods: m.paint = orig
    return out, calls
def restyled(fn, f=1.0):
    out, calls = record(fn)
    if not calls: return out, 'no paint calls'
    im = calls[0][0].copy(); rep = im.copy()
    for _, cov, col, a in calls: rep = RR.paint(rep, cov, col, a)
    if np.abs(rep - out).max() > .5: return out, 'replay differs'
    base = im[..., :3][im[..., 3] > 200].mean(0); lit = CREAM * .9 + 25.5
    cream = np.clip(sum((scale(c, f) if f != 1 else c) for _, c, col, a in calls if is_cream(col, a)), 0, 1)
    if cream.max() == 0: return out, 'no cream'
    im = RR.paint(im, RR.glow(scale(cream, 1.35), .7), CREAM, .15)               # faded echo
    im = RR.paint(im, np.clip(RR.glow(cream, 2.2) * 1.2, 0, 1), lit, .14)                # bloom
    lab, n = labels(cream > .35); shade = np.zeros((N, N))
    for i in range(1, n + 1):
        p = lab == i
        if p.sum() < 25: continue
        cy, cx = yy[p].mean(), xx[p].mean(); s = np.clip(((xx - cx) + (yy - cy)) * 1.2, 0, 1)
        shade = np.maximum(shade, s * RR.glow(p.astype(float), .6))
    grad = np.clip(.97 - .05 * ((xx - 20) + (yy - 20)) / 28, .9, 1.02)
    tone = CREAM[None, None] * grad[..., None] + base[None, None] * (1 - grad[..., None])
    tone = tone * (1 - .2 * shade[..., None]) + base[None, None] * .2 * shade[..., None]
    for _, cov, col, a in calls:
        c = scale(cov, f) if f != 1 else cov
        if is_cream(col, a): k = np.clip(c, 0, 1)[..., None]; im[..., :3] = im[..., :3] * (1 - k) + tone * k
        else: im = RR.paint(im, c, col, a)
    return im, 'ok'
