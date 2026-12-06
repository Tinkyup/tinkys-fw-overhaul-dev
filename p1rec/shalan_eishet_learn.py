"""Owner 2026-12-06: "Sha lan should learn the two frozen spears. Eishet should also learn underworld viscera"; choices in
the session: Sha Lan "Replace ranks 3 and 5", Eishet "Lv 1, extra row". Approved learnset changes.
Growth.bin (always from the backup p1rec/bak_shaeish/Growth.bin):
- LID_サラン: (Lv 0, lance, rank 3, SID_旋風槍 Tempest Spear) -> SID_氷槍 Frozen Spear;
             (Lv 0, lance, rank 5, SID_護身槍 Protective Spear) -> SID_風切りの氷槍 Frozen-Spear Slice.
- LID_イシエト: new row = copy of LID_マーナ's (Lv 1, SID_冥府の臓物 Underworld Viscera) row, list pointer -> LID_イシエト,
  new global row id (max + 1), placed after her Lv 1 row (Devoted Tide); list renumbered, count + 1.
Eishet's class JID_ジ・エターナル has axe proficiency 5 / cap 11 (Job.bin), so she can use it.
Owner 2026-12-06 (same session): "Mahna should learn both hexblades / Long should learn magic combo and mystic blow";
choices "Add as extra rows" for both (ranks as vanilla lists use them: Hexblade 7 / Greater Hexblade 9, Mystic Blow 7 /
Magic Combo 9). Each new row = copy of the list's own row at that type / rank (pointers only +8 list, +40 skill; asserted),
skill -> the new art, new global row id, inserted right after it:
- LID_マーナ sword 7 (after Mist Reaper) SID_魔刃, sword 9 (after Dark Ray) SID_大魔刃;
- LID_ロン fist 7 (after Spirit Fist) SID_マジックブロー, fist 9 (after Assassin's Fist) SID_マジックコンボ.
Checks: every other list decodes equal to the backup; row indices 0..n, list names, row ids unique."""
import sys, os, struct, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'; BK = '/home/claude/p1rec/bak_shaeish/'
RS = 72
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Growth.bin'): shutil.copy(G, BK + 'Growth.bin')
K = IsFile(open(BK + 'Growth.bin', 'rb').read())
def labs(K): return {(K.pstr(n) if not isinstance(n, str) else n): lo for lo, n in K.labels}
def rows(K, nm):
    a = labs(K)[nm]; c = struct.unpack_from('<H', K.data, a + 0x12)[0]; b = K.target(a + 0x20)[1]; return a, c, b
def decode(K):
    out = {}
    for nm in labs(K):
        if not nm.startswith('LID_'): continue
        a, c, b = rows(K, nm)
        out[nm] = [(bytes(K.data[b + RS * i + 0x20:b + RS * i + 0x23]), K.target(b + RS * i + 40)[1], struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0]) for i in range(c)]
    return out
B = decode(K)
# Sha Lan
a, c, b = rows(K, 'LID_サラン'); SW = {(1, 3, 'SID_旋風槍'): 'SID_氷槍', (1, 5, 'SID_護身槍'): 'SID_風切りの氷槍'}; done = 0
for i in range(c):
    o = b + RS * i; key = (K.data[o + 0x21], K.data[o + 0x22], K.target(o + 40)[1])
    if key in SW and K.data[o + 0x20] == 0: K.set_ptr(o + 40, ('s', SW[key])); done += 1
assert done == 2
# Eishet
a, c, b = rows(K, 'LID_マーナ'); src = [b + RS * i for i in range(c) if K.target(b + RS * i + 40)[1] == 'SID_冥府の臓物']; assert len(src) == 1
ROW = bytes(K.data[src[0]:src[0] + RS]); slots = {t - src[0]: K.target(t) for t in K.ptr if src[0] <= t < src[0] + RS}
assert ROW[0x20:0x23] == bytes([1, 0, 0]) and set(slots) == {8, 40}
newid = max(r[2] for l in B.values() for r in l) + 1
a, c, b = rows(K, 'LID_イシエト'); assert 'SID_冥府の臓物' not in [K.target(b + RS * i + 40)[1] for i in range(c)]
lv1 = [i for i in range(c) if K.data[b + RS * i + 0x20] == 1 and K.data[b + RS * i + 0x21] == 0]; assert lv1
at = b + RS * (lv1[-1] + 1); K.insert(at, RS); K.data[at:at + RS] = ROW
K.set_ptr(at + 8, ('s', 'LID_イシエト')); K.set_ptr(at + 40, ('s', 'SID_冥府の臓物'))
struct.pack_into('<H', K.data, at + 0x16, newid)
a, c, b = rows(K, 'LID_イシエト'); struct.pack_into('<H', K.data, a + 0x12, c + 1)
a, c, b = rows(K, 'LID_イシエト')
for i in range(c): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
ADD = [('LID_マーナ', 0, 7, 'SID_ミストリーパー', 'SID_魔刃'), ('LID_マーナ', 0, 9, 'SID_ダークレイズ', 'SID_大魔刃'),
       ('LID_ロン', 4, 7, 'SID_精霊拳', 'SID_マジックブロー'), ('LID_ロン', 4, 9, 'SID_暗殺拳', 'SID_マジックコンボ')]
for k, (nm, ty, rk, anc, new) in enumerate(ADD):
    a, c, b = rows(K, nm); sk = [K.target(b + RS * i + 40)[1] for i in range(c)]; assert new not in sk
    hit = [i for i in range(c) if sk[i] == anc and tuple(K.data[b + RS * i + 0x20:b + RS * i + 0x23]) == (0, ty, rk)]; assert len(hit) == 1
    o = b + RS * hit[0]; assert {t - o for t in K.ptr if o <= t < o + RS} == {8, 40}
    row = bytes(K.data[o:o + RS]); at = o + RS; K.insert(at, RS); K.data[at:at + RS] = row
    K.set_ptr(at + 8, ('s', nm)); K.set_ptr(at + 40, ('s', new)); struct.pack_into('<H', K.data, at + 0x16, newid + 1 + k)
    a, c, b = rows(K, nm); struct.pack_into('<H', K.data, a + 0x12, c + 1); a, c, b = rows(K, nm)
    for i in range(c): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
open(G, 'wb').write(K.encode())
# checks
N = decode(IsFile(open(G, 'rb').read())); assert N.keys() == B.keys()
for nm in B:
    if nm == 'LID_サラン':
        assert [(x, SW.get((x[1], x[2], s), s) if x[0] == 0 else s, r) for x, s, r in B[nm]] == N[nm]
    elif nm == 'LID_イシエト':
        exp = list(B[nm]); exp.insert(lv1[-1] + 1, (bytes([1, 0, 0]), 'SID_冥府の臓物', newid)); assert exp == N[nm]
    elif nm in ('LID_マーナ', 'LID_ロン'):
        exp = list(B[nm])
        for k, (n2, ty, rk, anc, new) in enumerate(ADD):
            if n2 != nm: continue
            j = [i for i, (x, s_, r) in enumerate(exp) if s_ == anc and x == bytes([0, ty, rk])][0]
            exp.insert(j + 1, (bytes([0, ty, rk]), new, newid + 1 + k))
        assert exp == N[nm], nm
    else: assert B[nm] == N[nm], nm
K2 = IsFile(open(G, 'rb').read()); ids = []
for nm in labs(K2):
    if not nm.startswith('LID_'): continue
    a, c, b = rows(K2, nm); ids += [struct.unpack_from('<H', K2.data, b + RS * i + 0x16)[0] for i in range(c)]
    assert all(struct.unpack_from('<H', K2.data, b + RS * i + 0x10)[0] == i for i in range(c)), nm
    assert all(K2.target(b + RS * i + 8)[1] == nm for i in range(c)), nm
assert len(ids) == len(set(ids))
for nm, ty in (('LID_サラン', 1), ('LID_イシエト', 2), ('LID_マーナ', 0), ('LID_ロン', 4)):
    print(nm, [(x[0], x[1], x[2], s) for x, s, r in N[nm] if x[1] == ty or x[0] == 1])
