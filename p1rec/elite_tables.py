"""NG+ elite enemies: tables (owner approved 2026-12-01: thresholds Lv 20 / 35 / 45 -> rank 2 / 3 / 4, paths from the
game's own generic level lists, weapon ladder bronze 5 / iron 15 / Da Mina 30 / silver 40 / +1 50 / +2 55 / +3 60).
Builds:
- PATH: (class, weapon type) -> next class, from every generic GLID list (Growth.bin 成長リスト, not the named ones):
  class order in category 0, weapon type from the list's category-4 weapons. Ties: Job.bin 上級職 wins.
- LADDER: weapon -> (level, upgraded weapon) steps, from the generic lists' category 4 plus forged 錬成先 chains.
Exclusions: rank 0 (monsters), rank 5 targets, mount-type changes (Job 移動タイプ change between mounted types).
usage: python3 elite_tables.py [report]"""
import sys, struct, collections, json
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
J = SK(G + 'Job.bin'); I = SK(G + 'Item.bin')
JOB = {}
for r in range(J.i['count']):
    o = J.i['rows'] + J.t['rs'] * r; JOB[key(J.K, o)] = dict({J.F[i][0]: cell(J.K, o, J.F[i]) for i in (2, 3, 7, 8)}, use={J.F[i][0]: cell(J.K, o, J.F[i]) for i in range(78, 86)})
WT = ['剣', '槍', '斧', '弓', '格闘', '黒魔', '白魔', '特殊']
ITEM = {}
for r in range(I.i['count']):
    o = I.i['rows'] + I.t['rs'] * r; k = key(I.K, o)
    d = {f[0]: cell(I.K, o, f) for f in I.F if f[0] in WT + ['用途', '錬成先', '種類']}
    ITEM[k] = d
def wtype(iid):
    d = ITEM.get(iid)
    if not d or d.get('用途') not in (1,): return None
    t = [w for w in WT if d.get(w)]
    return t[0] if t else None
K = IsFile(open(G + 'Growth.bin', 'rb').read()); S = Schema(K)
x = [x for x in S.inst if x['name'] == '成長リスト'][0]; t = S.types[x['type']]; F = t['fields']; rs = t['rs']
NAMED = set()
for r in range(J.i['count']): pass
GL = {}
for lo, nm in K.labels:
    nm = nm if isinstance(nm, str) else K.pstr(nm)
    if not str(nm).startswith('GLID_'): continue
    c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; sl = K.target(lo + 0x20)
    if not sl or sl[0] != 'd': continue
    cats = {}
    for k in range(c):
        o = sl[1] + rs * k; row = [cell(K, o, f) for f in F]
        cats[row[0]] = [(lv, s) for lv, s in enumerate(row[1:], 1) if s]
    GL[nm] = cats
# generic = lists whose first class is not 無職 (named characters start as 無職) and not mounts
GEN = {n: c for n, c in GL.items() if c.get(0) and c[0][0][1] != '無職' and '乗り物種類' not in n}
PATH = {}; conflicts = collections.defaultdict(set)
for n, c in GEN.items():
    cls = ['JID_' + s for _, s in c[0]]
    ws = {wtype('IID_' + s) for _, s in c.get(4, []) if wtype('IID_' + s)}
    for a, b in zip(cls, cls[1:]):
        for w in ws: conflicts[(a, w)].add(b)
for (a, w), bs in conflicts.items():
    up = JOB.get(a, {}).get('上級職')
    PATH[(a, w)] = up if up in bs else sorted(bs)[0]
MOUNT_FREE = {1, 2, 3, 4}            # Job 移動タイプ without a mount (foot, light, armour, mage)
def ok_step(a, b, w):
    A, B = JOB.get(a, {}), JOB.get(b, {})
    ra, rb = A.get('ランク'), B.get('ランク')
    if not ra or rb is None or rb >= 5 or rb <= ra: return False
    ma, mb = A.get('移動タイプ'), B.get('移動タイプ')
    if ma != mb and not (ma in MOUNT_FREE and mb in MOUNT_FREE): return False      # no mount change
    if (B.get('use') or {}).get(w, -1) < 0: return False                            # weapon usable (s8 >= 0)
    return True
PATH = {k: v for k, v in PATH.items() if ok_step(k[0], v, k[1])}
FALLBACK = {}
for a, d in JOB.items():
    up = d.get('上級職')
    if not up: continue
    for w in WT:
        if (a, w) not in PATH and (d.get('use') or {}).get(w, -1) >= 0 and ok_step(a, up, w): FALLBACK[(a, w)] = up
PATH.update(FALLBACK)
def target_rank(lv): return 4 if lv >= 45 else 3 if lv >= 35 else 2 if lv >= 20 else 0
def promote(job, w, lv):
    tr = target_rank(lv); seen = 0
    while JOB.get(job, {}).get('ランク', 0) < tr and (job, w) in PATH and seen < 5: job = PATH[(job, w)]; seen += 1
    return job
# weapon ladder: steps from generic lists' category 4 by weapon line, then forged chain
LINES = {}
for n, c in GEN.items():
    seq = ['IID_' + s for _, s in c.get(4, []) if ('IID_' + s) in ITEM and wtype('IID_' + s)]
    lvs = [lv for lv, s in c.get(4, []) if ('IID_' + s) in ITEM and wtype('IID_' + s)]
    if len(seq) >= 2 and not n.endswith('_弱'): LINES[tuple(seq)] = lvs
NEXT = {}   # weapon -> (level, next)
for seq, lvs in LINES.items():
    for (a, b, lb) in zip(seq, seq[1:], lvs[1:]):
        if a in NEXT and NEXT[a] != (lb, b): NEXT.setdefault('_conf', []).append((a, NEXT[a], (lb, b)))
        else: NEXT[a] = (lb, b)
conf = NEXT.pop('_conf', [])
FORGE_LV = [50, 55, 60]
TOPS = set(seq[-1] for seq in LINES)
for top in TOPS:
    a = top
    for lv in FORGE_LV:
        f = ITEM.get(a, {}).get('錬成先')
        if not f or f not in ITEM: break
        NEXT[a] = (lv, f); a = f
def upgrade(iid, lv):
    n = 0
    while iid in NEXT and NEXT[iid][0] <= lv and n < 10: iid = NEXT[iid][1]; n += 1
    return iid
if __name__ == '__main__':
    json.dump({'path': {'%s|%s' % k: v for k, v in PATH.items()}, 'next': NEXT}, open('/home/claude/p1rec/elite_tables.json', 'w'), ensure_ascii=False, indent=0)
    print('paths', len(PATH), 'of which Job fallback', len(FALLBACK)); print(sorted(FALLBACK.items()))
    print('weapon steps', len(NEXT)); print('conflicts', conf)
