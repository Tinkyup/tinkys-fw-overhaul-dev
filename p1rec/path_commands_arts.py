"""Owner 2026-12-10: "none of them are showing up in map?" (screenshot: no path command in the unit menu).
Cause (main.mem, read only): the unit's command list +0x5B0 (the one MapUnitCommandMenu::CreateBind 0x1A2D520 turns into
DirectSkillMenuItems for 種類 2 skills, labelled with コマンド名 = Skill +0x50, 0x1A33660) is filled by 0x856AA0 from the
learned list +0x450 (kind-filtered), the person's list [[unit+0x188]+0x18]+0x260, the class set [job+0x18]+0x1E0 (vector
+0x200), unit +0x4B0 and +0x570. The Job row builder 0x677F8C fills that class set +0x1E0 from row +0xE0 = Job.bin field 19
戦技スキル (schema offset 224; 所持スキル is row +0x90 = offset 144 and feeds set +0x0, the passive set). So a command in
所持スキル never reaches the menu; the base game puts Dance (SID_踊る, 種類 2) in 戦技スキル.
Change: Job.bin 戦技スキル of every class that has a path command in 所持スキル gets that command too (所持スキル kept, so the
class ability list and the scripts that put it there are unchanged). Commands: SID_踊る, SID_FW_リポストの構え, SID_FW_鬨の声,
SID_FW_修理, SID_FW_決闘, SID_FW_盾の守り. dance_command.py no longer strips SID_踊る from 戦技スキル.
Backup bak_cmdarts/ (first run). In place, idempotent. ORDER: run after riposte_stance.py, dance_command.py, war_cry.py,
repair.py, duel.py, shield_ally.py and after any script that rebuilds Job.bin from an older backup. Not tested in game:
whether the menu then shows them at the top level (コマンド名 set) or also in the Combat Arts menu."""
import sys, os, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_cmdarts/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Job.bin'): shutil.copy(G + 'Job.bin', BK + 'GameData_Job.bin')
CMDS = ['SID_踊る', 'SID_FW_リポストの構え', 'SID_FW_鬨の声', 'SID_FW_修理', 'SID_FW_決闘', 'SID_FW_盾の守り']
J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0], J.F[19][3]) == ('所持スキル', '戦技スキル', 224)
n = 0
for j in J.rows:
    own, arts = list(J.get(j, 14) or []), list(J.get(j, 19) or [])
    add = [c for c in CMDS if c in own and c not in arts]
    if add: J.strs(j, 19, arts + add); n += 1; print(j, arts + add)
J.save(G + 'Job.bin')
B = SK(BK + 'GameData_Job.bin'); J = SK(G + 'Job.bin')
diff = [(j, i) for j in J.rows for i in range(len(J.F)) if J.get(j, i) != B.get(j, i)]
assert all(i == 19 for _, i in diff), diff[:5]
print('rows changed now', n, '; 戦技スキル cells differing from backup', len(diff))
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', R], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-200:])
