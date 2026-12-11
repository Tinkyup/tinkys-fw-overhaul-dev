"""Owner 2026-12-11: "There are things that need ironing out with guarding - Can only guard a unit that has already finished their
turn (like dancing requirement) And cannot guard someone that is guarding you".
Traced (main.mem, read only):
  - Dance's "target has acted" rule is code, not data: SID_踊る and SID_FW_盾の守り differ only in 効果 (12 vs 0) among the
    targeting fields. The target check 0x781B40(ctx, skill handle, unit) (callers 0x780F40, 0x781AB0, 0x783FE0, 0x7848F0,
    0x784E20) switches on the skill's 効果 (+0xFA, table 0x1B766A6) at 0x781D00; case 12 (0x781EA4) returns unit+0x1A0 bit 0
    (the acted flag). shield_target_code.py sends a skill with 配置確率 (+0x27A) 0xF6 to case 12.
  - Dance's other target rule is data: its second (target-side) 無効スキル is SID_踊る選択不可, which Job.bin gives to the
    dancer class, so a dancer can't be danced.
Change (Skill.bin, in place, idempotent), SID_FW_盾の守り only:
  - 配置確率 0 -> 0xF6 (unused value: 0 on every vanilla skill; the mod's markers use 0xEB..0xF4, 0xF8..0xFB).
  - second 無効スキル (field 34, the target-side list, like Dance's) = [[盾1]..[盾8]] (one OR list per marker): a unit that is
    currently guarding someone can't be picked. This is broader than "guarding you": it also blocks picking a unit that guards
    a third ally. The data can't pair the two markers.
Backup bak_shieldtarget/Skill.bin (first run). Run after shield_ally.py and cmd_mapmotion.py when they are rerun.
Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_shieldtarget/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
A = 'SID_FW_盾の守り'; PA = ['SID_[e]FW_盾の守り[盾%d]' % k for k in range(1, 9)]
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[34], S.F[34][3], S.F[34][1], sf[130], S.F[130][3], S.F[130][1]) == ('無効スキル', 200, 'data[,]', '配置確率', 0x27A, 'u8')
assert S.get('SID_踊る', 34) == [['SID_踊る選択不可']] and S.get('SID_踊る', 38) == 12
assert S.get(A, 130) in (0, 0xF6) and all(S.get(k, 130) != 0xF6 for k in S.rows if k != A)
assert all(k in S.rows for k in PA)
if S.get(A, 130) != 0xF6: S.num(A, 130, 0xF6)
if S.get(A, 34) != [[p] for p in PA]: S.nested(A, 34, [[p] for p in PA])
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin'); diff = []
for k in N.rows:
    for j in range(len(N.F)):
        a, b = N.get(k, j), (B.get(k, j) if k in B.rows else None)
        if a != b: diff.append((k, j, N.F[j][0], b, a))
assert len(N.rows) == len(B.rows)
for d in diff: print(d)
assert all(d[0] == A and d[1] in (34, 130) or d[0] == 'SID_FW_鬨の声' and d[1] in (140, 141, 150, 151)
           or d[0] == 'SID_FW_修理' and d[1] == 148 or d[0] == 'SID_[e]FW_鬨の声[効果]' for d in diff), diff   # cmd_mapmotion.py, repair_motion_test.py
print('shield target data: ok', len(diff), 'cells')
