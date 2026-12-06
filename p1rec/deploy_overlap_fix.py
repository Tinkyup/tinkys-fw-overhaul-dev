"""Overlapping player deployment spots repaired (owner 2026-12-06: Part 2 Ch1 (SC30_00) Dante and Theodora shared a spot;
owner chose "Repair all").
A pair of player-side (軍 0) rows overlaps when their footprints (2x2 for サイズ 2) share a tile, they are not the same
character (alternates), and the same pair did not overlap in the base game (rows matched by group label + index; rows
the mod added have no vanilla twin). For each such pair the row that moves is an empty spot (個人 none); if both are
empty, the one the mod added or moved; named rows never move to a new tile, but a named row the mod moved or resized
goes back to its base-game tile and size when it overlaps another named row. Groups with the same name and different
lord suffixes (Player_Kai / Player_Orh) are route alternatives and never count as overlapping. It goes to the nearest tile (footprint) that is valid
ground (deploy/lib.py valid: plain / forest / desert / deep forest / shallows / rough, nothing on the upper layer), not
used by any row of the file (any army, 配置 and 出現, 2x2 counted as 4 tiles), and within 6 steps on foot of its group's
other rows (deploy/build.py lenient walk); size kept, else made a normal spot (noted). Repeats until no pair is left.
The *_Display twin gets the same move on the same group / index when that row is an empty spot at the same old tile.
Backups p1rec/bak_deployovl/<file>.bin (first run); always rebuilds from them."""
import sys, os, shutil, struct, json
sys.path.insert(0, '/home/claude/deploy')
from lib import *
from build import parse, fp, lenient
D = M + 'Dispos/'; VD = V + 'Dispos/'
BK = '/home/claude/p1rec/bak_deployovl/'; os.makedirs(BK, exist_ok=True)
def load(f):
    if not os.path.exists(BK + f): shutil.copy(D + f, BK + f)
    return IsFile(open(BK + f, 'rb').read())
def rows(K):
    t, rs, F, gr = parse(K); out = []
    for nm, lo, rr in gr:
        if nm == '配置': continue
        for k, o in enumerate(rr):
            G = lambda n: cell(K, o, F[n])
            out.append(dict(g=nm, k=k, o=o, p=G('個人'), a=G('軍'), n=G('ノーマル'), x=G('配置X'), z=G('配置Z'), s=G('サイズ'),
                            ax=G('出現X'), az=G('出現Z')))
    return out, F
def foot(r):
    if r['a'] != 0 or not r['n'] or (r['x'], r['z']) == (0, 0) or r['x'] is None: return set()
    return set(fp(r['x'], r['z'], r['s']))
LORDS = {'Kai', 'Dit', 'Orh', 'Seo', 'Anh', 'Tal', 'Led', 'Bel', 'Ism'}
def alternatives(g1, g2):   # Player_Kai / Player_Orh, PlGestSeo_Anh / PlGestSeo_Bel: one group per route
    a, b = g1.rsplit('_', 1), g2.rsplit('_', 1)
    return len(a) == 2 and len(b) == 2 and a[0] == b[0] and a[1] in LORDS and b[1] in LORDS and a[1] != b[1]
def pairs(rr):
    out = set(); T = [(r, foot(r)) for r in rr]
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            a, ta = T[i]; b, tb = T[j]
            if ta & tb and (a['p'] != b['p'] or a['p'] is None) and not alternatives(a['g'], b['g']):
                out.add(((a['g'], a['k']), (b['g'], b['k'])))
    return out
bf = bfmap(); report = {}; unresolved = []
for f in sorted(os.listdir(D)):
    if 'Display' in f or not f.endswith('.bin'): continue
    d = f[:-4]
    cur, _ = rows(IsFile(open((BK + f) if os.path.exists(BK + f) else (D + f), 'rb').read()))
    van, _ = rows(IsFile(open(VD + f, 'rb').read())) if os.path.exists(VD + f) else ([], None)
    vp = pairs(van)
    if not (pairs(cur) - vp): continue
    K = load(f); rr, F = rows(K); idx = {(r['g'], r['k']): r for r in rr}
    vidx = {(r['g'], r['k']): r for r in van}
    tn, sub = bf[d]; g, _, _, _ = grid(tn, sub)
    def moved(r):
        v = vidx.get((r['g'], r['k']))
        return v is None or (v['x'], v['z'], v['s']) != (r['x'], r['z'], r['s'])
    moves = []
    for _ in range(200):
        new = sorted(pairs(rr) - vp)
        cand = []
        for a, b in new:
            A, B = idx[a], idx[b]
            ma, mb = A['p'] is None, B['p'] is None
            if ma and mb: cand.append(B if (moved(B) or not moved(A)) else A)
            elif ma: cand.append(A)
            elif mb: cand.append(B)
            else:   # two named rows: the one the mod moved / resized goes back to its base-game tile and size
                w = A if moved(A) and (a in vidx) else B if moved(B) and (b in vidx) else None
                if w is None: unresolved.append((d, a, b))
                else: cand.append(('revert', w))
        if not cand: break
        r = cand[0]
        if isinstance(r, tuple):
            r = r[1]; v = vidx[(r['g'], r['k'])]; best = (v['x'], v['z'], v['s'])
            moves.append(((r['g'], r['k']), (r['x'], r['z'], r['s']), best)); r['x'], r['z'], r['s'] = best
            continue
        occ = set()
        for q in rr:
            if q is r: continue
            if (q['x'], q['z']) != (0, 0) and q['x'] is not None: occ |= set(fp(q['x'], q['z'], q['s']))
            if (q['ax'], q['az']) != (0, 0) and q['ax'] is not None: occ.add((q['ax'], q['az']))
        seeds = [c for q in rr if q['g'] == r['g'] and q is not r for c in foot(q) if lenient(g, c)] or \
                [c for c in foot(r) if lenient(g, c)]
        dist = {c: 0 for c in seeds}; qq = list(seeds)
        while qq:
            c = qq.pop(0)
            if dist[c] >= 6: continue
            for dd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n2 = (c[0] + dd[0], c[1] + dd[1])
                if n2 not in dist and lenient(g, n2): dist[n2] = dist[c] + 1; qq.append(n2)
        best = None
        for sz in ([r['s'], 0] if r['s'] == 2 else [r['s']]):
            cs = []
            for (cx, cz) in dist:
                f4 = fp(cx, cz, sz)
                if all(valid(g, c) and c not in occ for c in f4):
                    cs.append((max(dist.get(c, 9) for c in f4), abs(cx - r['x']) + abs(cz - r['z']), cx, cz))
            if cs: _, _, cx, cz = min(cs); best = (cx, cz, sz); break
        if best is None: unresolved.append((d, (r['g'], r['k']), 'no free tile')); break
        moves.append(((r['g'], r['k']), (r['x'], r['z'], r['s']), best))
        r['x'], r['z'], r['s'] = best
    for key, old, (x, z, sz) in moves:
        o = idx[key]['o']; struct.pack_into('<bb', K.data, o + F['配置X'][3], x, z); K.data[o + F['サイズ'][3]] = sz
    open(D + f, 'wb').write(K.encode())
    tw = d + '_Display.bin'; twn = 0
    if moves and os.path.exists(D + tw):
        T = load(tw); tr, TF = rows(T); tidx = {(r['g'], r['k']): r for r in tr}
        first = {}
        for key, old, new in moves: first.setdefault(key, old)
        for key, old, (x, z, sz) in moves:
            q = tidx.get(key)
            if q and q['p'] is None and (q['x'], q['z'], q['s']) == first[key]:
                struct.pack_into('<bb', T.data, q['o'] + TF['配置X'][3], x, z); T.data[q['o'] + TF['サイズ'][3]] = sz; twn += 1
        open(D + tw, 'wb').write(T.encode())
    report[d] = [('%s#%d' % k, o, n) for k, o, n in moves]
    print(d, len(moves), 'moves', '(display twin %d)' % twn if os.path.exists(D + tw) else '')
    for k, o, n in moves: print('   %s#%d %s -> %s' % (k[0], k[1], o, n))
json.dump(report, open(BK + 'report.json', 'w'), ensure_ascii=False, indent=1)
print('unresolved', sorted(set(unresolved)))
