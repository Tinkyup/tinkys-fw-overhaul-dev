"""TEMPORARY diagnostic (owner 2026-12-10: Repair "just plays a regular banner animation", Orhel, "even with axe equipped its the
same issue", and the forge hammer did not show). Question: does the map gesture route ask for Repair's BMAPモーション at all?
Change (Skill.bin, in place): SID_FW_修理 BMAPモーション 'Dance' -> 'Thanks' (a vanilla gesture every unit has: 34 vanilla skills use it).
  - Orhel bows / thanks: the route works, so the custom forge clip (AnimSet Dance -> AB_342FA_W3_Dance) is what fails to play.
  - Still the banner: the gesture comes from somewhere else, and BMAPモーション is not used for Repair.
Revert: python3 repair_motion_test.py --revert (back to 'Dance'). Backup bak_repairmotiontest/Skill.bin. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_repairmotiontest/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
S = SK(G + 'Skill.bin'); assert S.F[148][0] == 'BMAPモーション'
want = 'Dance' if '--revert' in sys.argv else 'Thanks'
assert S.get('SID_FW_修理', 148) in ('Dance', 'Thanks')
if S.get('SID_FW_修理', 148) != want: S.sptr('SID_FW_修理', 148, want)
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin')
diff = [(k, j) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
assert all(k == 'SID_FW_修理' and j == 148 or k == 'SID_FW_鬨の声' and j in (141, 150, 151) or k == 'SID_[e]FW_鬨の声[効果]' for k, j in diff), diff   # War Cry: cmd_mapmotion.py, warcry_ailment.py
print('repair motion test:', N.get('SID_FW_修理', 148), len(diff), 'cells')
