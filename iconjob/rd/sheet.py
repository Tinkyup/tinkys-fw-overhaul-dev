"""Preview sheet for a design batch: python3 sheet.py <batch.py> <out.png> [scale]. For each design: current icon (top) and
new icon (bottom), 8 per row. Also checks every design returns 40x40x4 and keeps the source's alpha (frame) where the
source is a framed icon (Icon_Skill / Icon_System skill icons)."""
import sys, json, importlib.util, numpy as np
sys.path[:0] = ['/home/claude/iconjob']
import redesign as R, bc7view
INV = {f['key']: f for f in json.load(open('/home/claude/iconjob/rd/inventory.json'))}
def load(path):
    spec = importlib.util.spec_from_file_location('batch', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def render(path):
    m = load(path); out = []
    for key, fn in m.DESIGNS:
        f = INV[key]; a = R.src(f['src']); img = np.asarray(fn(), float)
        assert img.shape == (40, 40, 4), (key, img.shape)
        if not f['src'].startswith('OnMap_'): assert np.abs(img[..., 3] - a[..., 3]).max() < 1, (key, 'alpha / frame changed')
        out.append((key, f['name'], a, np.clip(np.round(img), 0, 255)))
    return out
def sheet(items, path, scale=4, per=8):
    rows = (len(items) + per - 1) // per; H = rows * 88; W = per * 44
    canvas = [[(40, 40, 48, 255)] * W for _ in range(H)]
    for i, (_, _, a, b) in enumerate(items):
        r, c = divmod(i, per)
        for k, im in enumerate((a, b)):
            for y in range(40):
                for x in range(40):
                    p = im[y, x]; al = p[3] / 255; canvas[r * 88 + k * 44 + y][c * 44 + x] = tuple(int(p[j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
    bc7view.png(path, canvas, scale)
if __name__ == '__main__':
    items = render(sys.argv[1]); sheet(items, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    for i, (k, n, _, _) in enumerate(items): print(i, k, n)
