"""Path commands: 戦闘モーション, the motion the acting unit plays when the command runs.
Found 2026-12-11. Repair showed the staff's raised hand whatever BMAPモーション said. Read in main.mem: the battle-side motion code
(0x10AF7E0 at 0x10AFB60, 0x11095C0 at 0x110A1E4, 0x10F7600) reads the action skill's runtime row +0x330 = 戦闘モーション (a row of the
モーション sheet, like BMAPモーション at +0x340, which only 0x7BAE60 reads). Tested on the owner's PC (ObeliskChamber, slot 007, Orchel
-> Mazu, 辅助/跳舞演出 ON and 简易演出): with 戦闘モーション empty the command takes about 1 s and shows the raised hand; with 'Dance'
(as the game's SID_踊る: 戦闘 and BMAP both 'Dance') Orchel plays her Dance clip = the forge hammering for about 4 s (seen from her
shadow and pose; she swings the weapon in her hand, the forge hammer model is not shown on this route).
This script: 戦闘モーション = the command's BMAPモーション key on the five path commands that had none:
  SID_FW_修理 Dance (seen in game), SID_FW_鬨の声 / SID_FW_決闘 / SID_FW_盾の守り 計略 (Command), SID_FW_リポストの構え 守備 (GuardStart).
War Cry and Riposte were run once in game with these values: no hang, effects as before; their gesture could not be made out at
map zoom. Duel and Shield Ally not run.
Backup bak_cmdcombatmotion/Skill.bin (first run). In place, idempotent. Run after bmap_motion_keys.py."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from dump import key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_cmdcombatmotion/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
NEW = {'SID_FW_修理': 'Dance', 'SID_FW_鬨の声': '計略', 'SID_FW_決闘': '計略'}
# Owner 2026-12-12: "all 3 commands also stalls a bit when used (sword class riposte at first was smooth transition to guarding pose but
# now enters guarding immediately while stalling, and mounted armor unit clips into the horse when using guard ally command)".
# Riposte and Shield Ally go back to no 戦闘モーション (as before 2026-12-11): the command scene then plays no clip for them.
# That this removes the stall and the horse clipping is expected from the change that introduced them, NOT verified in game.
OFF = ['SID_FW_盾の守り', 'SID_FW_リポストの構え']
S = SK(G + 'Skill.bin'); assert S.F[148][0] == 'BMAPモーション' and S.F[147][0] == '戦闘モーション' and S.F[147][1] == S.F[148][1] == 'data'
i = S.S.inst[3]; t = S.S.types[i['type']]; assert i['name'] == 'モーション'
KEYS = {key(S.K, i['rows'] + t['rs'] * r) for r in range(i['count'])}
for k, v in NEW.items():
    assert v in KEYS and S.get(k, 148) == v and S.get(k, 147) in (None, v), (k, S.get(k, 147), S.get(k, 148))
    if S.get(k, 147) != v: S.sptr(k, 147, v)
for k in OFF:
    if S.get(k, 147) is not None: S.K.set_ptr(S.o(k) + S.F[147][3], None)
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin')
diff = [(k, N.F[j][0], B.get(k, j), N.get(k, j)) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
for d in diff: print(d)
assert all(d[0] in NEW and d[1] == '戦闘モーション' for d in diff) and set(N.rows) == set(B.rows), diff
print('path command combat motion: ok', len(diff), 'cells')
