"""Owner 2026-12-02 test: Dagsion rows whose item was replaced (Da Mina weapons, staves, Da Mina shield) never show and
keep the 'new items' notice on. Put the game's own chapter conditions of those rows back (from Item.before_shops.bin):
armory 36-40 Da Mina weapons ['1部','9章以降'], 47-48 staves ['1部','11章以降']; tool shop 14 Da Mina shield ['1部','10章以降'].
Items unchanged. Backup Item.before_shopgate.bin. Idempotent."""
import sys, struct, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
sys.path.insert(0, '/tmp')
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
if not os.path.exists('Item.before_shopgate.bin'): shutil.copy(G, 'Item.before_shopgate.bin')
def rows(K):
    sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '店'][0]; F = sc.types[inst['type']]['fields']
    out = {}
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r; n = struct.unpack_from('<H', K.data, a + 0x12)[0]
        if n: out[key(K, a)] = (K.target(a + 0x20)[1], n, F)
    return out
OLD = IsFile(open('Item.before_shops.bin', 'rb').read()); O = rows(OLD)
K = IsFile(open(G, 'rb').read()); R = rows(K)
SET = {'帝都ダグシオン_武器屋': {36: 'IID_ダ・ミナの剣', 37: 'IID_ダ・ミナの槍', 38: 'IID_ダ・ミナの斧', 39: 'IID_ダ・ミナの弓', 40: 'IID_ダ・ミナの籠手',
                         47: 'IID_魔導の杖', 48: 'IID_癒しの杖'},
       '帝都ダグシオン_道具屋': {14: 'IID_ダ・ミナの盾'}}
for shop, d in SET.items():
    tg, n, F = R[shop]; otg, on, _ = O[shop]
    for i, iid in d.items():
        b = tg + 112 * i; assert cell(K, b, F[1]) == iid, (shop, i)
        want = cell(OLD, otg + 112 * i, F[2]); assert want[0] == '1部' and want[1].endswith('章以降') and len(want) == 2, want
        a = b + F[2][3]; arr = K.append(bytes(8 * len(want)))
        for m, x in enumerate(want): K.set_ptr(arr + 8 * m, ('s', x))
        struct.pack_into('<HH', K.data, a, len(want), 8); K.set_ptr(a + 8, ('d', arr))
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); R = rows(K)
for shop, d in SET.items():
    tg, n, F = R[shop]
    for i in d: print(shop, i, [cell(K, tg + 112 * i, f) for f in F][1:3])
# everything else unchanged
B = IsFile(open('Item.before_shopgate.bin', 'rb').read()); RB = rows(B)
diff = [(s, i) for s in R for i in range(R[s][1]) if [cell(K, R[s][0] + 112 * i, f) for f in R[s][2]] != [cell(B, RB[s][0] + 112 * i, f) for f in RB[s][2]]]
print('changed rows', diff)
