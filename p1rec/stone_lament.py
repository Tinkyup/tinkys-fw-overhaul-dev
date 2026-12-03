"""(Stone of Lament variant of the script below; MagicConron_StoneCannon, sure hit, might 8, weight 6, range 1-3, 5 uses, 14th line)
Shattering Fist (破砕の巨拳): a Kunlun spell the game ships only half of - name/help text (MIID_GriefGravel),
an asset row (AssetTable 条件 AID_嘆きの飛礫 -> 魔法 MagicConron_SandArm, defined in Combat/CombatMagic.bprop), the
unlock variable and an EX spot entry, but no item or skill row. Built here from Earth's Jaws:
 - Item IID_破砕の巨拳 (clone of IID_大地の顎): own name/help/asset flag; numbers are ours (no original exists):
   might 15, weight 15, range 1-2, hit 85, 3 uses.
 - Skill SID_FW_破砕の巨拳 (clone of SID_FW_大地の顎, no story flag): 強制装備 IID_破砕の巨拳.
 - Tome IID_FW_Kunlun_06 (clone of IID_FW_Kunlun_02) teaches it; added as a 13th line (stock 1) to Anatolia's three
   row sets, priced by the same rule as her other stock-1 lines."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; P = G + 'GameData/Item.bin'; PS = G + 'GameData/Skill.bin'
SPELL, SKILL, TOME = 'IID_嘆きの飛礫', 'SID_FW_嘆きの飛礫', 'IID_FW_Kunlun_07'
S = SK(PS); SN = [f[0] for f in S.F]
if SKILL not in S.rows: S.clone('SID_FW_大地の顎', SKILL)
S.sptr(SKILL, SN.index('強制装備'), SPELL); S.save(PS)
I = SK(P); N = [f[0] for f in I.F]
if SPELL not in I.rows: I.clone('IID_大地の顎', SPELL)
I.sptr(SPELL, 0, 'MIID_GriefGravel'); I.sptr(SPELL, 2, 'MIID_H_GriefGravel'); I.sptr(SPELL, N.index('アセットフラグ'), 'AID_嘆きの飛礫')
for n, v in (('耐久', 5), ('威力', 8), ('重さ', 6), ('内射程', 1), ('外射程', 3), ('命中', 100)): I.num(SPELL, N.index(n), v)
I.strs(SPELL, N.index('装備スキル'), ['SID_物理防御効果', 'SID_崑崙魔法', 'SID_必中攻撃'])
if TOME not in I.rows: I.clone('IID_FW_Kunlun_02', TOME)
I.sptr(TOME, 0, 'MIID_FW_Kunlun_07'); I.strs(TOME, N.index('付与スキル'), [SKILL])
I.save(P); I = SK(P)
for k in (SPELL,): print(k, [(N[j], I.get(k, j)) for j in range(len(N)) if I.get(k, j) not in (0, None, [], '', 0.0)])
print(TOME, I.get(TOME, 0), I.get(TOME, N.index('付与スキル')))
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    fn = G + f'Msg/{lang}/Item.msbt.zst'; M, _ = msbtx.load(fn)
    t = M.texts[M.labels['MIID_GriefGravel']].split(b'\x00')[0].decode(); assert t and len(t) <= (23 if lang == 'USen' else 9)
    b = (t + '\x00').encode()
    if 'MIID_FW_Kunlun_07' in M.labels: M.texts[M.labels['MIID_FW_Kunlun_07']] = b
    else: M.add('MIID_FW_Kunlun_07', b, 'MIID_FW_Kunlun_02')
    open(fn, 'wb').write(C.compress(M.encode())); print(lang, t)
# Anatolia's row sets
GR = N.index('グレード')
def cat(cs): return [k for k in I.rows if I.get(k, 4) == 14 and I.get(k, 5) == 20 and I.get(k, 72) in cs and '_SC' not in k and not k.startswith('IID_試供')]
KIND = {'P': cat(range(33, 40)), 'F': cat(range(24, 33)), 'M': cat(range(20, 24))}
TIER = {k: {g: [x for x in v if I.get(x, GR) == g] for g in (1, 2, 3)} for k, v in KIND.items()}
def cost(kind, n):
    a = TIER[kind][3]; b = TIER[kind][2]; return [(a[n % len(a)], 5), (b[(n * 3 + 1) % len(b)], 10)]
DAYK = {'月': 'P', '火': 'F', '水': 'M', '木': 'P', '金': 'F', '土': 'M', '日': 'P'}
K = IsFile(open(P, 'rb').read()); RS = 112
lab = {n: l for l, n in K.labels}
def gmax():
    a = [t - 8 for t, (k, v) in K.ptr.items() if k == 's' and K.pstr(v) == '店' and K.ptr.get(t + 24, ('x',))[0] == 'd' and K.ptr.get(t + 32, ('x',))[0] == 'd'][0]
    cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]; first = K.target(a + 40)[1]; m = 0
    for r in range(cnt):
        h = first + 48 * r; m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if (h + 0x20) in K.ptr:
            b = K.target(h + 0x20)[1]
            for j in range(c): m = max(m, struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0])
    return m
gid = gmax(); NEW = {}
for kind in 'PFM':
    d0 = [d for d, k in DAYK.items() if k == kind][0]; h = lab['FW_Anatolia_' + d0]
    c0 = struct.unpack_from('<H', K.data, h + 0x12)[0]; b0 = K.target(h + 0x20)[1]
    if c0 != 13: print('already', kind, c0); continue
    old = [(bytes(K.data[b0 + RS * j:b0 + RS * (j + 1)]), {t - (b0 + RS * j): K.ptr[t] for t in K.ptr if b0 + RS * j <= t < b0 + RS * (j + 1)}) for j in range(c0)]
    blob = K.append(bytes(RS * (c0 + 1)))
    for j, (raw, ptrs) in enumerate(old + [old[-1]]):
        o = blob + RS * j; K.data[o:o + RS] = raw
        for rel, v in ptrs.items(): K.ptr[o + rel] = v
    o = blob + RS * c0; gid += 1
    struct.pack_into('<H', K.data, o + 0x10, c0); struct.pack_into('<H', K.data, o + 0x16, gid)
    K.set_ptr(o + 40, ('s', TOME)); K.data[o + 107] = 1; K.data[o + 108] = 1
    ex = cost(kind, c0); arr = K.append(bytes(16 * len(ex)))
    for q, (m, c) in enumerate(ex): K.set_ptr(arr + 16 * q, ('s', m))
    cn = K.append(bytes([c for m, c in ex]) + bytes(8))
    struct.pack_into('<HH', K.data, o + 72, len(ex), 16); K.set_ptr(o + 80, ('d', arr)); struct.pack_into('<HH', K.data, o + 88, len(ex), 1); K.set_ptr(o + 96, ('d', cn))
    NEW[kind] = blob; print(kind, ex)
for d, kind in DAYK.items():
    if kind in NEW:
        h = lab['FW_Anatolia_' + d]; struct.pack_into('<H', K.data, h + 0x12, 14); K.set_ptr(h + 0x20, ('d', NEW[kind]))
if 'P' in NEW: h = lab['FW_Anatolia']; struct.pack_into('<H', K.data, h + 0x12, 14); K.set_ptr(h + 0x20, ('d', NEW['P']))
open(P, 'wb').write(K.encode())
# verify
K = IsFile(open(P, 'rb').read()); lab = {n: l for l, n in K.labels}
for d in DAYK:
    h = lab['FW_Anatolia_' + d]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]; o = b + RS * (c - 1)
    arr = K.target(o + 80)[1]; cn = K.target(o + 96)[1]
    print(d, c, K.target(o + 40)[1], [(K.target(arr + 16 * q)[1], K.data[cn + q]) for q in range(2)], 'stock', K.data[o + 107], 'ids', [struct.unpack_from('<H', K.data, b + RS * j + 0x16)[0] for j in (0, c - 2, c - 1)])
