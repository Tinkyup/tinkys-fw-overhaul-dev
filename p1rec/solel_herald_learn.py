"""Owner 2026-12-03: Solel's Herald of the Games becomes a learned, EQUIPPABLE ability instead of a personal (forced) skill;
learn level Lv 1 (owner's choice). Same pattern as lechner_blink.py (Lechner's Blink of an Eye, 2026-12-02).
- Skill.bin: SID_FW_Solel_herald = clone of SID_[e]FW_Solel_herald (the always-on hidden row, itself a clone of the game's
  Additional Intel SID_補足説明 without its trigger) with 種類 1 (ability, as SID_補足説明), 習得優先 0 (no tier family) and
  icon IconSkill_SID_助太刀 (the icon its display row used). Same name / help labels (MSID_FW_SolHerald /
  MSID_H_FW_SolHerald) and the same 付与効果スキル SID_[e]FW_Solel_herald[効果] (Hit+10 / Avo+10 for allies within 2 spaces).
  The old rows SID_[e]FW_Solel_herald and SID_[e]FW_disp_Solel stay in the table, unused.
- Person.bin PID_ソレル 強制スキル: SID_[e]FW_Solel_herald and the display row SID_[e]FW_disp_Solel removed (no other Person has
  either; the copy PID_SCXX_08_ソレル never had them). hidden_display_data.py no longer lists Solel, so a re-run of
  hidden_display.py does not add the display row back.
- Growth.bin LID_ソレル: new first row, Lv 1, SID_FW_Solel_herald (bytes of his Lv 20 Augury row, level 1, new row id =
  highest id in the file + 1; rows renumbered, count + 1).
Backups p1rec/bak_soherald/ (first run). Always rebuilds Skill / Person / Growth from the backups. Run skill_tiers_fix.py
afterwards (done by the caller), then format_check.py / check_class_abilities.py."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_soherald/'; os.makedirs(BK, exist_ok=True)
FILES = ('Skill.bin', 'Person.bin', 'Growth.bin')
for f in FILES:
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
OLD, DISP, NEW, EFF = 'SID_[e]FW_Solel_herald', 'SID_[e]FW_disp_Solel', 'SID_FW_Solel_herald', 'SID_[e]FW_Solel_herald[効果]'
PID, LID = 'PID_ソレル', 'LID_ソレル'
# ---- Skill
S = SK(BK + 'Skill.bin')
fi = lambda T, n: [i for i, f in enumerate(T.F) if f[0] == n][0]
assert S.F[8][0] == '種類' and S.F[12][0] == '習得優先' and S.F[154][0] == '表示アイコン' and S.F[120][0] == '付与効果スキル'
assert NEW not in S.rows and S.get(OLD, 8) == 0 and S.get(OLD, 120) == [EFF]
S.clone(OLD, NEW); S.num(NEW, 8, 1); S.num(NEW, 12, 0); S.sptr(NEW, 154, S.get(DISP, 154))
assert S.get(NEW, 0) == 'MSID_FW_SolHerald' and S.get(NEW, 2) == 'MSID_H_FW_SolHerald' and S.get(NEW, 154) == 'IconSkill_SID_助太刀'
S.save(G + 'Skill.bin')
# ---- Person
P = SK(BK + 'Person.bin')
f0 = P.get(PID, 13); assert OLD in f0 and DISP in f0
users = [p for p in P.rows if p and (OLD in (P.get(p, 13) or []) or DISP in (P.get(p, 13) or []))]; assert users == [PID], users
P.strs(PID, 13, [s for s in f0 if s not in (OLD, DISP)])
P.save(G + 'Person.bin')
# ---- Growth
K = IsFile(open(BK + 'Growth.bin', 'rb').read()); RS = 72
def name(n): return K.pstr(n) if not isinstance(n, str) else n
def hdr(nm): return next(lo for lo, n in K.labels if name(n) == nm)
def rows(nm):
    a = hdr(nm); return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 0x20)[1]
def sid(o): return K.target(o + 40)[1]
ids = []
for lo, n in K.labels:
    if name(n).startswith('LID_'):
        a, c, b = rows(name(n)); ids.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
        ids += [struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0] for i in range(c)]
a, c, b = rows(LID)
assert NEW not in [sid(b + RS * i) for i in range(c)]
au = [i for i in range(c) if sid(b + RS * i) == 'SID_FW_預兆']; assert len(au) == 1
src = b + RS * au[0]; ROW = bytearray(K.data[src:src + RS]); slots = {t - src: K.target(t) for t in K.ptr if src <= t < src + RS}
assert ROW[0x20] == 20 and set(slots) == {8, 40}, (ROW[0x20], slots)
ROW[0x20] = 1; struct.pack_into('<H', ROW, 0x16, max(ids) + 1)
# the gap opens after row 0 (an insert at the list start would move the header's pointer to it); row 0 moves down into it
assert not [t for t, (k, v) in K.ptr.items() if k == 'd' and b < v < b + RS * c], 'pointer into the row list'
R0 = bytes(K.data[b:b + RS]); s0 = {t - b: K.target(t) for t in K.ptr if b <= t < b + RS}
K.insert(b + RS, RS); K.data[b + RS:b + 2 * RS] = R0
for off, tg in s0.items(): K.set_ptr(b + RS + off, tg)
K.data[b:b + RS] = ROW
K.set_ptr(b + 8, ('s', LID)); K.set_ptr(b + 40, ('s', NEW))
a, c2, b = rows(LID); struct.pack_into('<H', K.data, a + 0x12, c + 1)
for i in range(c + 1): struct.pack_into('<H', K.data, b + RS * i + 0x10, i)
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---- checks against the backups
K2 = IsFile(open(G + 'Growth.bin', 'rb').read()); K = K2
a, c3, b = rows(LID); assert c3 == c + 1 and sid(b) == NEW and K.data[b + 0x20] == 1
ids2 = []
for lo, n in K.labels:
    if name(n).startswith('LID_'):
        a, cc, bb = rows(name(n)); ids2.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
        ids2 += [struct.unpack_from('<H', K.data, bb + RS * i + 0x16)[0] for i in range(cc)]
        assert all(struct.unpack_from('<H', K.data, bb + RS * i + 0x10)[0] == i for i in range(cc)), name(n)
assert len(ids2) == len(set(ids2)) == len(ids) + 1
B = IsFile(open(BK + 'Growth.bin', 'rb').read())
def dumpall(K):
    out = {}
    for lo, n in K.labels:
        nm = name(n)
        if nm.startswith('LID_'):
            a = next(l for l, m in K.labels if name(m) == nm); cc = struct.unpack_from('<H', K.data, a + 0x12)[0]; bb = K.target(a + 0x20)[1]
            out[nm] = [(bytes(K.data[bb + RS * i + 0x18:bb + RS * i + 40]) + bytes(K.data[bb + RS * i + 48:bb + RS * i + RS]),
                        K.target(bb + RS * i + 40)) for i in range(cc)]   # pointer slot bytes left out
    return out
d0, d1 = dumpall(B), dumpall(K)
assert set(d0) == set(d1) and all(d0[k] == d1[k] for k in d0 if k != LID) and d1[LID][1:] == d0[LID], 'unexpected Growth change'
for f, T in (('Skill.bin', 'S'), ('Person.bin', 'P')):
    o, n = SK(BK + f), SK(G + f)
    diff = [k for k in n.rows if k not in o.rows or any(o.get(k, j) != n.get(k, j) for j in range(len(n.F)))]
    print(f, 'rows changed/added', diff)
print('LID_ソレル rows', c, '->', c3, 'first', sid(b), 'Lv', K.data[b + 0x20], 'id', struct.unpack_from('<H', K.data, b + 0x16)[0])
