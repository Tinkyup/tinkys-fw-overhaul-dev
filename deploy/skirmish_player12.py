"""Skirmishes: the encounter maps' player slot groups Player1 / Player2 6 -> 8 slots (owner: 2 extra; 12 was too many). Earlier: 12, so a 12-unit squad could field
everyone (owner: "in a normal skirmish i can still only select up to 6"). Same placement rules as skirmish12.py used for
the enemy side: valid free tiles inside the field, reachable from the group's own slots (<= 7 steps), never closer to an
enemy slot than the group already is.
usage: skirmish_player12.py <in dir> <out dir>   (every Tr*E_*.bin of <in dir>; the pack's run uses the pack files,
make_nodiff.py uses the base game's files so the enemy side stays the game's)"""
import sys
sys.path.insert(0, '/home/claude/deploy')
from lib import *
from build import parse, fp, lenient, apply
import lib, glob
N = 8   # owner: 6 + 2 extra (12 was too many)
def extend(src, dst, bm):
    d = os.path.basename(src)[:-4]
    if d not in bm: return (d, 'not in BattleField')
    tn, sub = bm[d]; g, (sx, sz_), (ox, oz), has = grid(tn, sub)
    inner = lambda c: min(c[0] - ox, c[1] - oz, ox + sx - 1 - c[0], oz + sz_ - 1 - c[1]) >= 1
    K = IsFile(open(src, 'rb').read()); t, rs, F, gr = parse(K); G = lambda o, n: cell(K, o, F[n])
    pos = {nm: [(G(o, '配置X'), G(o, '配置Z')) for o in rows] for nm, lo, rows in gr if nm != '配置'}
    taken = {c for v in pos.values() for c in v}
    enemies = [c for nm, v in pos.items() if nm.startswith('Enemy') for c in v]
    pl = []; res = {}
    for nm in ('Player1', 'Player2'):
        if nm not in pos: continue
        cur = pos[nm]; need = N - len(cur)
        if need <= 0: res[nm] = len(cur); continue
        ed = lambda c: min(max(abs(c[0] - p[0]), abs(c[1] - p[1])) for p in enemies) if enemies else 99
        base = min(ed(c) for c in cur)
        seeds = [c for c in cur if lenient(g, c)]; dist = {c: 0 for c in seeds}; q = list(seeds)
        while q:
            c = q.pop(0)
            for dd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n2 = (c[0] + dd[0], c[1] + dd[1])
                if n2 not in dist and n2 in g and inner(n2) and lenient(g, n2) and dist[c] < 7: dist[n2] = dist[c] + 1; q.append(n2)
        cx = sum(c[0] for c in cur) / len(cur); cz = sum(c[1] for c in cur) / len(cur)
        cands = sorted((dd, abs(c[0] - cx) + abs(c[1] - cz), c) for c, dd in dist.items() if dd > 0 and valid(g, c) and c not in taken and ed(c) >= base)
        adds = []
        for dd, _, c in cands:
            if len(adds) == need: break
            adds.append(c); taken.add(c)
        res[nm] = len(cur) + len(adds); pl.append((nm, {}, adds, 0, []))
    apply(K, pl); open(dst, 'wb').write(K.encode())
    return (d, res)
if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); bm = bfmap(); rep = []
    for f in sorted(glob.glob(src + '/Tr*E_*.bin')):
        rep.append(extend(f, out + '/' + os.path.basename(f), bm))
    short = [r for r in rep if not isinstance(r[1], dict) or any(v < N for v in r[1].values())]
    print('maps', len(rep), '| at N:', sum(1 for r in rep if isinstance(r[1], dict) and all(v == N for v in r[1].values())), '| short:', short)
