"""TEMPORARY diagnostic 2 (owner 2026-12-10, main PC build 80e9979: Repair "is STILL the same" raised hand, after 'Thanks', 'Dance'
and two code routes). Question: is Repair's BMAPモーション read at all on the map?
Change (Skill.bin, in place): SID_FW_修理 BMAPモーション 'Dance' -> 'WinPStart' (the battle win pose; every class set has it).
  - Orhel does a victory pose: BMAPモーション is read; the forge clip name is what does not resolve.
  - Still the raised hand: the gesture is chosen elsewhere and BMAPモーション is not used for Repair.
Revert: python3 repair_motion_test2.py --revert (back to 'Dance'). Backup bak_repairmotiontest2/Skill.bin. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_repairmotiontest2/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
S = SK(G + 'Skill.bin'); assert S.F[148][0] == 'BMAPモーション'
want = 'Dance' if '--revert' in sys.argv else 'WinPStart'
assert S.get('SID_FW_修理', 148) in ('Dance', 'WinPStart')
if S.get('SID_FW_修理', 148) != want: S.sptr('SID_FW_修理', 148, want)
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin')
diff = [(k, j) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
assert all(k == 'SID_FW_修理' and j == 148 for k, j in diff), diff
print('repair motion test 2:', N.get('SID_FW_修理', 148), len(diff), 'cells')
