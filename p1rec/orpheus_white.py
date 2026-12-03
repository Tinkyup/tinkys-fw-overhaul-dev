"""Orpheus learns all white magic (owner's request): every white spell the game teaches through a white-magic rank row,
added to LID_オルフェウス at the rank the game most often teaches it. (Several spells on one rank is what the game's own
lists do, e.g. Olympia.) Not added: Starlight (Aurora's own hidden spell) and Qi Circulation (another added unit's own)."""
import sys, struct
sys.path.insert(0, '/tmp')
from lidlib import *
I = SK(G + 'Item.bin'); LID = 'LID_オルフェウス'
white = [k for k in S.rows if k and isinstance(S.get(k, 124), str) and S.get(k, 124) in I.rows and I.get(S.get(k, 124), 4) == 6 and '[' not in k]
rank = collections.defaultdict(collections.Counter)
for L_ in units:
    if L_ == LID: continue
    for r in dump(L_):
        if r[3] in white and r[0] == 0 and r[1] == 6 and r[2]: rank[r[3]][r[2]] += 1
have = {r[3] for r in dump(LID)}
SKIP = {'SID_スターライト', 'SID_FW_内息'}
new = sorted(((rank[k].most_common(1)[0][0], k) for k in white if k not in have and k not in SKIP and rank[k]), key=lambda x: (x[0], white.index(x[1])))
left = [k for k in white if k not in have and k not in SKIP and not rank[k]]
a = lab[LID]; c, b = grp(LID)
inst = [x for x in sc.inst if x['name'] == '技能習得'][0]; ids = []
for r in range(inst['count']):
    x = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, x + 0x16)[0]); cc = struct.unpack_from('<H', K.data, x + 0x12)[0]
    if cc:
        tg = K.target(x + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, tg + 72 * i + 0x16)[0] for i in range(cc)]
nid = max(ids) + 1
tmpl = next(q for q in range(c) if cell(K, b + rs * q, F[0]) == 0 and cell(K, b + rs * q, F[1]) == 6)
old = [(bytes(K.data[b + 72 * i:b + 72 * (i + 1)]), {r: K.ptr[b + 72 * i + r] for r in range(0, 72, 8) if (b + 72 * i + r) in K.ptr}) for i in range(c)]
blk = K.append(bytes(72 * (c + len(new))))
for i, (raw, ptrs) in enumerate(old):
    o = blk + 72 * i; K.data[o:o + 72] = raw
    for r, v in ptrs.items(): K.ptr[o + r] = v
for n, (rk, sk) in enumerate(new):
    o = blk + 72 * (c + n); K.data[o:o + 72] = old[tmpl][0]
    for r, v in old[tmpl][1].items(): K.ptr[o + r] = v
    struct.pack_into('<HHHH', K.data, o + 0x10, c + n, 1, 1, nid); nid += 1
    struct.pack_into('<BBB', K.data, o + 32, 0, 6, rk); K.set_ptr(o + 40, ('s', sk))
struct.pack_into('<H', K.data, a + 0x12, c + len(new)); K.set_ptr(a + 0x20, ('d', blk))
open(G + 'Growth.bin', 'wb').write(K.encode())
print('added', [(rk, nm(sk) if not nm(sk).startswith('MSID') else sk, sk) for rk, sk in new]); print('not taught by rank anywhere, left out', left)
