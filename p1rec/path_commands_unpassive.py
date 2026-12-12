"""Owner 2026-12-11: "sword class is always in riposte even in a next turn he does't choose to riposte", "The next turn when enemies
attacks", "It shows riposte stance in combat preview"; approved on the card "Approve taking the six path commands out of the classes'
passive skill lists?" (2026-12-11).
Reproduced in Eden 2026-12-12 (IPS c3daadc2, Skill.bin 23e378ec): Riposte used on turn 1; at the start of turn 2 both statuses are gone
(details panel: 回避 96 -> 86, 必殺 101 -> 91, the two status icons gone); in the enemy phase of turn 2, without using the command,
反击架势 pops up as a triggered skill on Mazu's side in his fights, and the attack forecast on turn 3 lists its icon among his skills.
Cause: the command rows (種類 2, タイミング 17, 付与効果スキル = their statuses) are in Job.bin 所持スキル, which is the class's PASSIVE
set (Job row +0x90 -> set +0x0, path_commands_arts.py), so the unit owns the command as a passive and it triggers in every fight.
The menu takes its commands from 戦技スキル (row +0xE0 -> set +0x1E0); the base game has SID_踊る only there.
Change: Job.bin 所持スキル loses each path command that the same class has in 戦技スキル. 戦技スキル unchanged.
Backup bak_cmdunpassive/ (first run). In place, idempotent. ORDER: LAST of the command scripts: after riposte_stance.py,
dance_command.py, war_cry.py, repair.py, duel.py, shield_ally.py (they put the command in 所持スキル) and path_commands_arts.py."""
import sys, os, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_cmdunpassive/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Job.bin'): shutil.copy(G + 'Job.bin', BK + 'GameData_Job.bin')
CMDS = ['SID_踊る', 'SID_FW_リポストの構え', 'SID_FW_鬨の声', 'SID_FW_修理', 'SID_FW_決闘', 'SID_FW_盾の守り']
J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0]) == ('所持スキル', '戦技スキル')
n = 0
for j in J.rows:
    own, arts = list(J.get(j, 14) or []), list(J.get(j, 19) or [])
    assert not [c for c in CMDS if c in own and c not in arts], (j, own, arts)   # never drop a command the menu would lose
    new = [s for s in own if not (s in CMDS and s in arts)]
    if new != own: J.strs(j, 14, new); n += 1; print(j, [s for s in own if s not in new])
J.save(G + 'Job.bin')
B = SK(BK + 'GameData_Job.bin'); J = SK(G + 'Job.bin')
diff = [(j, i) for j in J.rows for i in range(len(J.F)) if J.get(j, i) != B.get(j, i)]
assert all(i == 14 for _, i in diff), diff[:5]
for j, _ in diff:
    assert [s for s in B.get(j, 14) if s not in CMDS] == list(J.get(j, 14) or []), j
print('rows changed now', n, '; 所持スキル cells differing from backup', len(diff))
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', R], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-200:])
