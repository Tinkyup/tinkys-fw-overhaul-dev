"""Orchel's exchange (Part 3): list FW_Orchel, opened with the 'Firm' exchange menu, trades the rarest forging metals
for Magic Echo Shards (1 shard per 1000 G of the metal's price): Orichalcum 30, Adamantine 30, Agarthium 10, Umbral
Steel 10, Blue Snoll 3, Spellshard 3, Nemearite 1. Unlimited stock. One seller row at a free spot in the same area
as the other sellers; the weekday split is done by seller_alternate.py."""
import sys, struct, math
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; PI = G + 'GameData/Item.bin'
METALS = ['IID_オリハルコン', 'IID_アダマント', 'IID_アガルチウム', 'IID_ダークメタル', 'IID_ブルースノール', 'IID_マジックアレイ', 'IID_ネメアード']
I = SK(PI); N = [f[0] for f in I.F]
COST = {k: I.get(k, N.index('値段')) // 1000 for k in METALS}
assert list(COST.values()) == [30, 30, 10, 10, 3, 3, 1], COST
for k in METALS: assert I.get(k, 4) == 14 and I.get(k, 5) == 13
K = IsFile(open(PI, 'rb').read()); RS = 112
def state():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 40)[1]
def gmax():
    a, cnt, first = state(); m = 0
    for r in range(cnt):
        h = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if (h + 0x20) in K.ptr:
            b = K.target(h + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0])
    return m
lab = {n: l for l, n in K.labels}
if 'FW_Orchel' not in lab:
    mk = lab['帝都ダグシオン_市場']; tb0 = K.target(mk + 0x20)[1]
    TB = bytes(K.data[tb0:tb0 + RS]); TP = {t - tb0: K.ptr[t] for t in K.ptr if tb0 <= t < tb0 + RS}
    HB = bytes(K.data[mk:mk + 48]); HP = {t - mk: K.ptr[t] for t in K.ptr if mk <= t < mk + 48}
    gid = gmax(); name = 'FW_Orchel'
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state()
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, len(METALS)); struct.pack_into('<H', K.data, at + 0x16, gid)
    blob = K.append(bytes(RS * len(METALS)))
    a, cnt, first = state(); at = first + 48 * cnt
    K.set_ptr(at + 0x20, ('d', blob))
    for j, it in enumerate(METALS):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', it))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = 0; K.data[o + 108] = 0
    for j, it in enumerate(METALS):
        arr = K.append(bytes(16)); K.set_ptr(arr, ('s', 'IID_魔響石')); cn = K.append(bytes([COST[it]]) + bytes(8))
        o = K.target(state()[2] + 48 * state()[1] + 0x20)[1] + RS * j
        struct.pack_into('<HH', K.data, o + 72, 1, 16); K.set_ptr(o + 80, ('d', arr)); struct.pack_into('<HH', K.data, o + 88, 1, 1); K.set_ptr(o + 96, ('d', cn))
    a, cnt, first = state(); at = first + 48 * cnt
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1)
    open(PI, 'wb').write(K.encode()); print('list FW_Orchel', len(METALS))
# --- hub row
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def pos(o): return tuple(struct.unpack_from('<f', F.data, o + OFF[k])[0] for k in ('配置座標', 'y', 'z', '角度'))
def has_pos(o): return (o + OFF['配置座標']) not in F.ptr and any(F.data[o + OFF['配置座標']:o + OFF['配置座標'] + 4])
G3 = 'キャラ_A30_3部'
if not any((s(o + OFF['識別ラベル']) or '').startswith('オルヘル_FW店') for o in rows_of(G3)):
    anna = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]; ap = pos(anna)
    taken = [pos(o) for o in rows_of(G3) if has_pos(o)]
    cand = []
    for lo_, n in F.labels:
        if n.startswith('キャラ') and 'A30' in n and '1部' in n:
            for o in rows_of(n):
                if has_pos(o):
                    p = pos(o)
                    if abs(p[1] - ap[1]) < 6.0 and 6 < math.dist(p[:3], ap[:3]) < 140: cand.append(p)
    cand.sort(key=lambda p: math.dist(p[:3], ap[:3]))
    spot = next(p for p in cand if all(math.dist(p[:3], q[:3]) >= 5.5 for q in taken))
    a = [o for o in rows_of(G3) if (s(o + OFF['識別ラベル']) or '').startswith('ティアラ_FW店_')][0]
    o = append_row(G3, rs, a)
    F.set_ptr(o + OFF['個人'], ('s', 'PID_オルヘル')); F.set_ptr(o + OFF['識別ラベル'], ('s', 'オルヘル_FW店_月'))
    for k, v in zip(('配置座標', 'y', 'z', '角度'), spot): struct.pack_into('<f', F.data, o + OFF[k], v)
    set_scripts(o, sl, [('曜日指定', ['月']), ('加入中', ['オルヘル']), ('施設アクセス可拡張', ['Firm', 'FW_Orchel']), ('施設開始拡張', ['月会話', 'Firm', 'FW_Orchel'])])
    open(P, 'wb').write(F.encode()); print('hub row at', [round(x, 1) for x in spot], 'nearest other', round(min(math.dist(spot[:3], q[:3]) for q in taken), 1))
