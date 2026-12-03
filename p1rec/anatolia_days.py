"""Anatolia's exchange, reworked: priced in ingredients, by weekday - plants on Mon / Thu / Sun, fish on Tue / Fri,
meat on Wed / Sat. Limited stock, restocked each chapter: 1 for the rarer lines, 2-3 for the more common ones. The two
forged guns (Salamander +5, Zerberus +3) are no longer sold. Each line costs two ingredients of the day's kind:
stock 1 -> 5 top-grade + 10 mid-grade; stock 2 -> 3 top-grade + 8 mid-grade; stock 3 -> 5 mid-grade + 10 common.
Seven lists FW_Anatolia_<weekday>; the days of the same kind share one set of rows (three sets in all)."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'
I = SK(P); N = [f[0] for f in I.F]; GR = N.index('グレード')
def cat(cs): return [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 20 and I.get(k, 72) in cs and '_SC' not in k and not k.startswith('IID_試供')]
KIND = {'P': cat(range(33, 40)), 'F': cat(range(24, 33)), 'M': cat(range(20, 24))}
TIER = {k: {g: [x for x in v if I.get(x, GR) == g] for g in (1, 2, 3)} for k, v in KIND.items()}
for k in TIER: assert all(TIER[k][g] for g in (1, 2, 3)), k
PROD = [('IID_サラマンダー', 1), ('IID_ツェルベロス', 1),
        ('IID_FW_Kunlun_00', 3), ('IID_FW_Kunlun_01', 2), ('IID_FW_Kunlun_02', 2), ('IID_FW_Kunlun_04', 1), ('IID_FW_Kunlun_03', 1), ('IID_FW_Kunlun_05', 1),
        ('IID_FW_Qi_04', 3), ('IID_FW_Qi_03', 2), ('IID_FW_Qi_05', 2), ('IID_FW_Qi_06', 1)]
for it, st in PROD: assert it in I.rows, it
RULE = {1: ((3, 5), (2, 10)), 2: ((3, 3), (2, 8)), 3: ((2, 5), (1, 10))}
def cost(kind, n, st):
    (g1, c1), (g2, c2) = RULE[st]; a = TIER[kind][g1]; b = TIER[kind][g2]
    return [(a[n % len(a)], c1), (b[(n * 3 + 1) % len(b)], c2)]
DAYK = {'月': 'P', '火': 'F', '水': 'M', '木': 'P', '金': 'F', '土': 'M', '日': 'P'}
K = IsFile(open(P, 'rb').read()); RS = 112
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
if 'FW_Anatolia_月' in lab: print('already built'); sys.exit()
mk = lab['帝都ダグシオン_市場']; tb0 = K.target(mk + 0x20)[1]
TB = bytes(K.data[tb0:tb0 + RS]); TP = {t - tb0: K.ptr[t] for t in K.ptr if tb0 <= t < tb0 + RS}
HB = bytes(K.data[mk:mk + 48]); HP = {t - mk: K.ptr[t] for t in K.ptr if mk <= t < mk + 48}
gid = gmax(); BLOB = {}
# 1) the seven list headers first (inserting a header moves everything behind it, so the row sets come after)
for d, kind in DAYK.items():
    name = 'FW_Anatolia_' + d
    a, cnt, first = state(); at = first + 48 * cnt
    K.insert(at, 48); a, cnt, first = state()
    K.data[at:at + 48] = HB
    for rel, v in HP.items(): K.ptr[at + rel] = v
    K.set_ptr(at + 8, ('s', name)); gid += 1
    struct.pack_into('<H', K.data, at + 0x10, cnt); struct.pack_into('<H', K.data, at + 0x12, len(PROD)); struct.pack_into('<H', K.data, at + 0x16, gid)
    K.labels.append([at, name]); K.labels.sort(key=lambda l: l[0]); struct.pack_into('<H', K.data, a + 0x12, cnt + 1)
# 2) the three row sets, appended at the end (nothing moves any more)
for kind in 'PFM':
    blob = K.append(bytes(RS * len(PROD))); BLOB[kind] = blob
    for j, (it, st) in enumerate(PROD):
        o = blob + RS * j; K.data[o:o + RS] = TB
        for rel, v in TP.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, j); struct.pack_into('<H', K.data, o + 0x16, gid)
        if j: K.ptr.pop(o + 32, None); struct.pack_into('<Q', K.data, o + 32, 0)
        K.set_ptr(o + 40, ('s', it))
        K.ptr.pop(o + 64, None); struct.pack_into('<Q', K.data, o + 64, 0); struct.pack_into('<HH', K.data, o + 56, 0, 8)
        struct.pack_into('<H', K.data, o + 104, 0); K.data[o + 106] = 0; K.data[o + 107] = st; K.data[o + 108] = st
    for j, (it, st) in enumerate(PROD):
        ex = cost(kind, j, st); arr = K.append(bytes(16 * len(ex)))
        for q, (m, c) in enumerate(ex): K.set_ptr(arr + 16 * q, ('s', m))
        cn = K.append(bytes([c for m, c in ex]) + bytes(8)); o = BLOB[kind] + RS * j
        struct.pack_into('<HH', K.data, o + 72, len(ex), 16); K.set_ptr(o + 80, ('d', arr)); struct.pack_into('<HH', K.data, o + 88, len(ex), 1); K.set_ptr(o + 96, ('d', cn))
# 3) point the headers at the sets
lab = {n: l for l, n in K.labels}
for d, kind in DAYK.items(): K.set_ptr(lab['FW_Anatolia_' + d] + 0x20, ('d', BLOB[kind]))
h = lab['FW_Anatolia']
struct.pack_into('<H', K.data, h + 0x12, len(PROD)); K.set_ptr(h + 0x20, ('d', BLOB['P']))
open(P, 'wb').write(K.encode()); print('lists 7, rows per list', len(PROD))
# hub rows
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
lo, c, b = grp('キャラ_A30_3部'); n = 0
for k in range(c):
    o = b + rs * k; l = s(o + OFF['識別ラベル']) or ''
    if l.startswith('アナトリア_FW店_'):
        d = l[-1]; sc = get_scripts(o, sl); assert sc[0] == ('曜日指定', [d]) and len(sc) == 4, sc
        set_scripts(o, sl, [sc[0], sc[1], ('施設アクセス可拡張', ['Firm', 'FW_Anatolia_' + d]), ('施設開始拡張', ['月会話', 'Firm', 'FW_Anatolia_' + d])]); n += 1
open(P, 'wb').write(F.encode()); print('hub rows', n)
