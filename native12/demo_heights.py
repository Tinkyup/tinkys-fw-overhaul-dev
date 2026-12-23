"""Title demo: the height the demo stands its two units at, against the battle ground, for every map group.

Game code (1.2): the demo places the player at (5x, 5z) and the training enemy at (5x+5, 5z+5) for the
row's 中心X/中心Z = (x, z) (0xa2579c / 0xa25c14), with the height from the terrain singleton's corner
grid at +0xa008 (pointer at +0xf018, set at 0x726c80): cell (x,z) record of 5 floats, +0 = corner (0,0)
for the player, +8 = corner (5,5) for the enemy (corner order from the sampler 0x7c93d0). That grid is
filled by 0x7c88b0, one raycast straight down from y=200 at each corner, collision mask 0xb0000
(0x671460); no hit stores -100. In the map collision (Map/<kind>/<model>/<model>.mf0) the material
groups carry masks: Bmap_Height 0x10000, Bmap_Over 0x20000, Combat_Height 0x1, Combat_SkyHeight 0x100,
RenderView_Occluder 0x1000000. So the demo height is the top of Bmap_Height/Bmap_Over (and any 0x80000
group), not Combat_Height, the ground battle scenes use.

This prints, per group and corner: the grid height (what the demo uses) and the Combat_Height top at the
same point, and their difference (positive: the unit stands above the combat ground, negative: sunk).
argv: JobIntro.bin (default: the latest stage's). Writes demo_heights.json beside this script."""
from common import *
import json, zstandard
import numpy as np
from isfile import IsFile
import jobintro_table as T
from tables12 import sheet, values

MAPROOT = Path('/mnt/user-data/uploads/131072/romfs/Map')

def mf0(path):
    d = zstandard.ZstdDecompressor().decompress(path.read_bytes(), max_output_size=1 << 29)
    ver, _, nv, nn, nt, _ = struct.unpack_from('<6I', d, 0)
    o = 0x30
    V = np.frombuffer(d, '<f4', nv * 3, o).reshape(-1, 3).astype(float); o += nv * 12 + nn * 12
    if ver >= 2: o += (-o) % 8  # v2: triangle records 8-byte aligned (Btl_000: 4 bytes of padding); v1 files are packed
    F = np.frombuffer(d, '<u4', nt * 6, o).reshape(-1, 6); o += nt * 24  # v0 v1 v2 normal material attr
    tail = d[o:]; mats = []
    for k in range(len(tail) // 48):
        e = tail[k * 48:(k + 1) * 48]
        nm = e[0:32].split(b'\0')[0].decode(); a, b, par = struct.unpack_from('<3i', e, 32)
        mats.append((nm, a | b, par))
    mask = np.array([m[1] for m in mats])
    if nt == 0: return V, np.zeros((0, 3), int), np.zeros(0, int), [m[0] for m in mats], np.zeros(0, int)
    assert F[:, :3].max() < nv and F[:, 4].max() < len(mats), path
    return V, F[:, :3].astype(int), mask[F[:, 4]], [m[0] for m in mats], F[:, 4]

def tops(V, I, msk, want, pts):
    """Highest surface with (mask & want) under each point (x, z); nan where none."""
    sel = (msk & want) != 0
    if not sel.any(): return [float("nan")] * len(pts)
    A, B, C = V[I[sel, 0]], V[I[sel, 1]], V[I[sel, 2]]
    out = []
    for x, z in pts:
        d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2])
        ok = np.abs(d) > 1e-12
        l1 = np.where(ok, ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / np.where(ok, d, 1), -1)
        l2 = np.where(ok, ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / np.where(ok, d, 1), -1)
        l3 = 1 - l1 - l2; e = -1e-6
        inside = ok & (l1 >= e) & (l2 >= e) & (l3 >= e)
        y = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]
        y = y[inside & (y <= 200)]
        out.append(float(y.max()) if len(y) else float('nan'))
    return out

def modeldir(model):
    # フィールド名 is a romfs path such as Map/Btl/Btl_004/Btl_004
    q = MAPROOT.parent / model
    return q.parent if q.parent.is_dir() else None

def main():
    stage = work / (work / 'latest.txt').read_text().strip()
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else stage / 'Mods/romfs/GameData/JobIntro.bin'
    gd = stage / 'Mods/romfs/GameData'
    bfp = gd / 'BattleField.bin'
    if not bfp.is_file(): bfp = Path('/home/claude/gd/x/GameData/BattleField.bin')
    a = IsFile(bfp.read_bytes()); _, t = sheet(a, 0); N = [q[0] for q in t['fields']]
    BF = {r[N.index('配置名')]: r for _, r in values(a, 0)}
    _, gs = T.groups(IsFile(src.read_bytes()))
    res = []; cache = {}
    for n, (h, rows) in enumerate(gs):
        p = rows[0][1][8]; r = BF.get(p)
        model = r[N.index('フィールド名')] if r else None
        der = r[N.index('派生フィールド')] if r else None
        dd = modeldir(model) if model else None
        files = sorted(dd.glob('*.mf0.zst')) if dd else []
        base = model.split('/')[-1] if model else ''
        use = [f for f in files if f.name in (f'{base}.mf0.zst', f'{base}__{der}.mf0.zst', f'{base}__{p}.mf0.zst')]
        if model not in cache:
            cache[model] = [mf0(f) for f in use]
        cells = sorted({(int(rr[1][9]), int(rr[1][10])) for rr in rows[1:]})
        for c in cells:
            pts = [(5 * c[0], 5 * c[1]), (5 * c[0] + 5, 5 * c[1] + 5)]
            g = np.full(2, np.nan); cb = np.full(2, np.nan)
            for V, I, msk, _, _ in cache[model]:
                g = np.fmax(g, tops(V, I, msk, 0xb0000, pts)); cb = np.fmax(cb, tops(V, I, msk, 0x1, pts))
            res.append(dict(group=n, map=p, model=model, derived=der, mf0=[f.name for f in use], cell=c,
                            grid=[float(x) for x in g], combat=[float(x) for x in cb], diff=[float(x) for x in g - cb]))
            print('%2d %-12s %-10s cell %-8s grid %s combat %s diff %s' % (n, p, model, c, np.round(g, 3), np.round(cb, 3), np.round(g - cb, 3)), flush=True)
    (Path(__file__).parent / 'demo_heights.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == '__main__': main()
