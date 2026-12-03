"""Castor: (1) own learnset - Centurio's weapon / rank rows with Castor's own sword and lance arts, appended to his
LID_カストール (which held only Windstorm+ / ++); (2) riding fix - the game's row that gives him his on-foot lance
animation set AB_110MA_W2 applies whenever he wears his default outfit with a lance, also on a horse; SID_歩兵 added to
that condition the way the game's rows for Cai and Theodora have it."""
import sys, struct, pickle
sys.path.insert(0, '/tmp')
from lidlib import *
OWN = {(0, 0, 3): 'SID_両断', (0, 0, 5): 'SID_秘剣', (0, 0, 7): 'SID_疾風の一撃', (0, 0, 9): 'SID_風薙ぎ',
       (0, 1, 3): 'SID_流風槍', (0, 1, 5): 'SID_早突き', (0, 1, 7): 'SID_大一番槍', (0, 1, 9): 'SID_テンペスト'}
for v in OWN.values(): assert v in S.rows and S.get(v, 8) == 2, v
tup = pickle.load(open('/tmp/tup.pkl', 'rb'))
for ty in (0, 1):
    mine = tuple(OWN[(0, ty, rk)] for rk in (3, 5, 7, 9))
    same = [L for L, t_ in tup[ty].items() if tuple(x for x in t_ if x in set(OWN.values()) or True)[:4] == mine]
    assert not same, same
LID = 'LID_カストール'
have = dump(LID); assert [(r[0], r[3]) for r in have] == [(35, 'SID_暴風＋＋'), (20, 'SID_暴風＋')], have
rows = [(r[0], r[1], r[2], OWN.get((r[0], r[1], r[2]), r[3])) for r in dump('LID_セントリオン') if r[0] == 0]
a = lab[LID]; c, b = grp(LID)
inst = [x for x in sc.inst if x['name'] == '技能習得'][0]; ids = []
for r in range(inst['count']):
    x = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, x + 0x16)[0]); cc = struct.unpack_from('<H', K.data, x + 0x12)[0]
    if cc:
        tg = K.target(x + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, tg + 72 * i + 0x16)[0] for i in range(cc)]
nid = max(ids) + 1
old = [(bytes(K.data[b + 72 * i:b + 72 * (i + 1)]), {r: K.ptr[b + 72 * i + r] for r in range(0, 72, 8) if (b + 72 * i + r) in K.ptr}) for i in range(c)]
blk = K.append(bytes(72 * (c + len(rows))))
for i, (raw, ptrs) in enumerate(old):
    o = blk + 72 * i; K.data[o:o + 72] = raw
    for r, v in ptrs.items(): K.ptr[o + r] = v
for n, (lv, ty, rk, sk) in enumerate(rows):
    o = blk + 72 * (c + n); K.data[o:o + 72] = old[0][0]
    K.set_ptr(o + 8, ('s', LID)); struct.pack_into('<HHHH', K.data, o + 0x10, c + n, 1, 1, nid); nid += 1
    struct.pack_into('<BBB', K.data, o + 32, lv, ty, rk); K.set_ptr(o + 40, ('s', sk)); struct.pack_into('<HH', K.data, o + 56, 0, 8); K.ptr.pop(o + 64, None)
a = lab[LID]; struct.pack_into('<H', K.data, a + 0x12, c + len(rows)); K.set_ptr(a + 0x20, ('d', blk))
open(G + 'Growth.bin', 'wb').write(K.encode())
print('rows now', c + len(rows))
