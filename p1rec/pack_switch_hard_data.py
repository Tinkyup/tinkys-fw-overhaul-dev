"""One pack, step 3 data (owner 2026-12-03; design 2.3): the Hard buff skill and the enemy class skills under the Original
Difficulty switch.
- Skill.bin: new row SID_FW_難易度_強化 = clone of the mod's SID_難易度_強化 (HP x1.5, Str / Mag / Def / Res x1.25,
  Dex / Spd x1.2, no learn-with skill); SID_難易度_強化 itself back to the base game's values (multipliers 1.0, 同時習得
  SID_内部命中＋３０; checked equal to the no-difficulty pack's row). Only those cells differ from the base row.
- Job.bin 敵軍スキル: every SID_難易度_強化 entry -> SID_FW_難易度_強化 (the other entries unchanged).
Code (pack_switch_hard_code.py): the Hard grant gives SID_FW_難易度_強化 unless Original Difficulty is on; enemies use the
class set without 敵軍スキル while it is on. Backups p1rec/bak_pswhard/ (first run). Idempotent (rebuilds from the backups).
Then runs skill_tiers_fix.py (pad row last) and check_class_abilities.py."""
import sys, os, shutil, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'
BK = '/home/claude/p1rec/bak_pswhard/'; os.makedirs(BK, exist_ok=True)
for f in ('Skill.bin', 'Job.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
OLD, NEW = 'SID_難易度_強化', 'SID_FW_難易度_強化'
S = SK(BK + 'Skill.bin'); VS = SK(V + 'Skill.bin')
assert NEW not in S.rows and [f[0] for f in S.F] == [f[0] for f in VS.F]
mod_cells = {j: S.get(OLD, j) for j in range(len(S.F))}
diff = [j for j in range(len(S.F)) if S.get(OLD, j) != VS.get(OLD, j)]
assert [S.F[j][0] for j in diff] == ['HP', '力', '魔力', '技', '速さ', '守備', '魔防', '同時習得スキル'], [S.F[j][0] for j in diff]
S.clone(OLD, NEW)
for j in diff:
    v = VS.get(OLD, j)
    if S.F[j][1] == 'data[]': S.strs(OLD, j, v)
    elif S.F[j][1] == 'float': struct.pack_into('<I', S.K.data, S.o(OLD) + S.F[j][-1], v)   # cell() gives the raw bits
    else: S.num(OLD, j, v)
S.save(G + 'Skill.bin')
S2 = SK(G + 'Skill.bin')
assert all(S2.get(OLD, j) == VS.get(OLD, j) for j in range(len(S.F))), 'base row'
assert [S2.F[j][0] for j in range(len(S.F)) if S2.get(NEW, j) != mod_cells[j]] in ([], ['識別子'], ['ID']), \
    [S2.F[j][0] for j in range(len(S.F)) if S2.get(NEW, j) != mod_cells[j]]
J = SK(BK + 'Job.bin'); k = [i for i, f in enumerate(J.F) if f[0] == '敵軍スキル'][0]
n = 0
for r in [r for r in J.rows if r]:
    l = J.get(r, k) or []
    if OLD in l: J.strs(r, k, [NEW if x == OLD else x for x in l]); n += 1
J.save(G + 'Job.bin')
J2 = SK(G + 'Job.bin'); J0 = SK(BK + 'Job.bin')
for r in [r for r in J0.rows if r]:
    for i in range(len(J0.F)):
        a, b = J0.get(r, i), J2.get(r, i)
        assert a == b or (i == k and [NEW if x == OLD else x for x in a] == b), (r, J0.F[i][0])
print('Skill rows', len(S2.rows), 'new', NEW, 'base cells restored', [S.F[j][0] for j in diff], '| Job 敵軍スキル rows renamed', n)
# the pad row SID_[e]FW_zz_exclpad must stay last with the highest skill number (check_class_abilities.py): the game's tier
# order fix moves it back behind the new row (only the pad's number and the new row's change)
import subprocess
r = subprocess.run(['python3', '/home/claude/p1rec/skill_tiers_fix.py'], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]
r = subprocess.run(['python3', '/home/claude/p1rec/check_class_abilities.py'], capture_output=True, text=True)
assert r.returncode == 0 and 'problems []' in r.stdout, (r.stdout[-300:], r.stderr[-300:]); print(r.stdout.strip().split('\n')[-1])
