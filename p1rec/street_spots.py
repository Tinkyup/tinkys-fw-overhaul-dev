"""Ten more street spots for the random free-roam placement in Part 3 (owner 2026-12-28: "New street spots need to clear any objects on the map of
dagsion at any time"). usage: street_spots.py <Hub_000.bin> [--list]. Safe to run again.
The group ロケータ_A1_V自由行動_3部 has 81 spots for about 90 people. The new ones are places the base game itself uses for the same purpose in Part 1
(ロケータ_A1_V自由行動_1部), copied with their facing. In the tables each one is at least
- 6 from every placed object of Dagsion (オブジェクト_A1*, all parts, months and chapters),
- 4.5 from every person, spot, item, access point and event centre of Part 3 (rows for Part 3 and rows without a part), and 8 from each other.
The tables do not hold the scenery (stalls, crates, doors, walls, stairs, festival decoration): that needs the map models and collision, which are only
in the game dump. A spot that fails that check is replaced by one of SPARE."""
import sys, re, math, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P1, P3 = 'ロケータ_A1_V自由行動_1部', 'ロケータ_A1_V自由行動_3部'
SPOTS = [(86.55, 44.0, 11.259), (-36.705, 44.0, 51.5), (37.989, 40.0, 125.032), (-233.961, 11.0, 136.124), (74.11, 13.5, 159.44),
         (75.34, 11.03, 282.573), (-43.55, 7.0, 306.598), (-83.13, 54.0, -3.768), (-61.942, 54.0, -16.625), (-127.108, 59.0, -72.099)]
SPARE = [(-99.084, 56.0, -46.893), (-222.178, 14.0, 99.351), (18.547, 44.0, 26.378), (-130.02, 61.0, -58.903), (-198.86, 7.0, 171.55), (-178.016, 7.0, 170.276)]
OBJ, STAND, APART = 6, 4.5, 8
AT = {'キャラ': (280, 80), 'ロケータ': (176, 56), 'オブジェクト': (208, 56), 'イベント': (248, 52)}
def load(path):
    src = (ROOT / 'p1rec/build_hub2.py').read_text(encoding='utf-8').split('log=[]')[0]
    src, n = re.subn(r"(?m)^P='[^']*'", lambda m: 'P=%r' % str(path), src); assert n == 1
    ns = {}; exec(src, ns); return ns
def points(ns):
    F = ns['F']
    for _, g in list(F.labels):
        m = re.match(r'(キャラ|ロケータ|オブジェクト|イベント)[A-Z]*_A1(_.*)?$', g)
        if not m: continue
        rs, at = AT[m[1]]; _, c, b = ns['grp'](g)
        for k in range(c):
            p = struct.unpack_from('<4f', F.data, b + rs * k + at)
            if any(p[:3]): yield m[1], g, b + rs * k, p
near = lambda p, q, r=.05: math.dist(p[:3], q[:3]) < r
def everything(ns):
    """every row of every group: its plain bytes and what its pointers lead to, without the row number and id"""
    F = ns['F']; out = {}
    def slot(o):
        if o not in F.ptr: return bytes(F.data[o:o + 8])
        kind, v = F.ptr[o]
        if kind == 's': return v
        n, size = struct.unpack_from('<HH', F.data, o - 8); return tuple(slot(v + size * i) if size >= 8 else bytes(F.data[v + size * i:v + size * i + size]) for i in range(n))
    for _, g in list(F.labels):
        m = re.match(r'(キャラ|ロケータ|オブジェクト|イベント)', g)
        if not m or '_' not in g: continue
        rs = AT[m[1]][0]; _, c, b = ns['grp'](g)
        out[g] = [tuple(slot(b + rs * k + q) for q in range(24, rs, 8)) for k in range(c)]
    return out
def check(ns, spots):
    pts = [x for x in points(ns)]
    for s in spots:
        o = min(math.dist(s, p[:3]) for t, g, _, p in pts if t == 'オブジェクト')
        n = min(math.dist(s, p[:3]) for t, g, _, p in pts if ('部' not in g or '3部' in g) and not (g == P3 and near(p, s)))
        assert o >= OBJ and n >= STAND, (s, o, n)
    assert all(math.dist(a, b) >= APART for i, a in enumerate(spots) for b in spots[:i])
def main(path):
    path = Path(path); ns = load(path); F = ns['F']; rs = AT['ロケータ'][0]; before = everything(ns)
    check(ns, SPOTS)
    pts = list(points(ns)); source = [next(p for t, g, _, p in pts if g == P1 and near(p, s)) for s in SPOTS]
    todo = [p for p in source if not any(g == P3 and near(p, q) for _, g, _, q in pts)]
    if '--list' in sys.argv or not todo: print(len(todo), 'spots to add,', len(before[P3]), 'there'); return 0
    for p in todo:
        o = ns['append_row'](P3, rs, ns['grp'](P3)[2]); F = ns['F']; struct.pack_into('<4f', F.data, o + 56, *p)
        arr = F.append(bytes(8)); F.set_ptr(arr, ('s', 'キャラ')); struct.pack_into('<HH', F.data, o + 40, 1, 8); F.set_ptr(o + 48, ('d', arr))   # append_row keeps the old address of the tag list
    raw = F.encode(); path.write_bytes(raw); now = everything(load(path)); first = before[P3][0]
    assert {g: v[:len(before[g])] for g, v in now.items()} == before and all(len(v) == len(before[g]) + (len(todo) if g == P3 else 0) for g, v in now.items())
    fresh = now[P3][len(before[P3]):]; assert all(v[:4] == first[:4] and v[6:] == first[6:] for v in fresh)      # only the position differs from the game's rows
    print(len(todo), 'spots added,', len(now[P3]), 'in all'); return len(todo)
if __name__ == '__main__': main([a for a in sys.argv[1:] if a[0] != '-'][0])
