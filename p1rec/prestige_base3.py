"""Owner 2026-12-04 ("i want to pursue them"): data outside the prestige rows for Sarang's and Fianna's prestiges
(design/prestige_abilities.md rows 36 / 28). Run after prestige_base2.py, before prestige_skills.py.
Traced (main 0x749320, called after an action): the action's skill = action record +0x38 & 0xFFF. If that skill's
継続行動条件 (field 55, string +0x138, resolved pointer +0x140) names a skill the acting unit has (0x8534f0 on unit +0x6D0),
the bits of 攻撃 (field 56, +0x148) keep commands open (Draw Back: 32 = assist magic, Cooler Heads; songs: 3 = attack);
otherwise the action ends (+0x3180 |= 0x40000). 0x748560 allows this only for action types 3,5,6,8,9,16,18,27 (mask
0x8050368); which type a magic heal is was not traced.
- Sarang: Draw Back's 継続行動条件 named SID_引き留め役 itself, so a prestige that replaces it (tier group) would lose the
  assist-magic follow-up. New hidden marker SID_[e]FW_引き留め役[可] (copy of the empty SID_[e]FW_Maxim_encore);
  Draw Back's 継続行動条件 = the marker; SID_引き留め役 co-learns it (同時習得 119). Only Sarang has Cooler Heads (checked
  Skill / Person / Job / Growth), so nobody else changes. The prestige row co-learns the marker too (prestige_data.py).
- Fianna: the 18 assist spells (Item 種類 6 = white magic, 用途 != 1 = not attack; skill 効果 20 = cast the forced item):
  継続行動条件 = new marker SID_[e]FW_淑光[再] (copy of the game's act-again status SID_再行動単発: 周期 08 寿命 1, its
  同時習得 SID_再行動効果 cleared), 攻撃 = 32 (assist magic, as Draw Back). Only a unit holding the marker gets the
  follow-up; her prestige grants it at a Lck roll when healing (prestige_data.py). Field 55 / 56 were empty on all 18.
2026-12-07 (owner: "still cannot use white magic again even though it gets triggered"): a cast from the magic list is action
  type 4 with action skill 0 (0x7930C0), so the spells' fields were never read. They are empty again; the marker itself has
  攻撃 = 32 and 配置確率 = 0xEC for fianna_react_code.py.
Backups p1rec/bak_prestige_base3/ (first run). Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
BK = '/home/claude/p1rec/bak_prestige_base3/'; os.makedirs(BK, exist_ok=True)
b = BK + 'GameData_Skill.bin'
if not os.path.exists(b): shutil.copy(G + 'Skill.bin', b)
S = SK(G + 'Skill.bin'); I = SK(G + 'Item.bin')
assert S.F[55][0] == '継続行動条件' and S.F[55][3] == 0x138 and S.F[56][0] == '攻撃' and S.F[56][3] == 0x148
assert S.F[124][0] == '強制装備' and I.F[4][0] == '種類' and I.F[5][0] == '用途'
def setl(k, j, v):
    if (S.get(k, j) or []) != v: S.strs(k, j, v)
# ---- Sarang
MK = 'SID_[e]FW_引き留め役[可]'
if MK not in S.rows: S.clone('SID_[e]FW_Maxim_encore', MK)
if S.get('SID_引き寄せ', 55) != MK: S.sptr('SID_引き寄せ', 55, MK)
setl('SID_引き留め役', 119, [MK])
# ---- Fianna
AG = 'SID_[e]FW_淑光[再]'
if AG not in S.rows: S.clone('SID_再行動単発', AG)
setl(AG, 119, [])
SP = [k for k in S.rows if k and S.get(k, 8) == 0 and S.get(k, 38) == 20 and S.get(k, 124) in I.rows
      and I.get(S.get(k, 124), 4) == 6 and I.get(S.get(k, 124), 5) != 1]
assert len(SP) == 18, SP
for k in SP:   # 2026-12-07: not read for spells (a cast has action skill 0), back to the base game's empty fields
    assert S.get(k, 55) in (None, '', AG) and S.get(k, 56) in (0, 32), (k, S.get(k, 55), S.get(k, 56))
    if S.get(k, 55): S.K.ptr.pop(S.o(k) + S.F[55][3], None)
    S.num(k, 56, 0)
PJ = next(j for j, f in enumerate(S.F) if f[3] == 0x27a); assert S.F[PJ][0] == '配置確率', S.F[PJ]
assert not [k for k in S.rows if k and k != AG and S.get(k, PJ) == 0xEC]
S.num(AG, 56, 32); S.num(AG, PJ, 0xEC)   # fianna_react_code.py finds the marker by +0x27A and makes it the action's skill
S.save(G + 'Skill.bin')
S2 = SK(G + 'Skill.bin')
print('Draw Back 55:', S2.get('SID_引き留め役', 119), S2.get('SID_引き寄せ', 55), S2.get('SID_引き寄せ', 56))
print('assist spells:', len(SP), sorted(set((S2.get(k, 55), S2.get(k, 56)) for k in SP)), [k[4:] for k in SP])
