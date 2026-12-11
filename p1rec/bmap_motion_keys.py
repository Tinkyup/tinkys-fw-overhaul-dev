"""Path commands: BMAPモーション must name a row of Skill.bin's モーション sheet, not a motion.
Found 2026-12-11 (main.mem + data, read only): 0x7BAE60(seq, unit, &skill) reads the skill's runtime row +0x340 = the row of the
モーション sheet (Skill.bin sheet 3; 41 rows, field モーション群 string[] at +0x20) that BMAPモーション (a 'data' reference) names, and
plays the first string of its モーション群 (hash h*31+c -> 0x76F150). No such row -> the default string [0x1B7ECA8] (0 in main.mem)
-> no gesture. Every vanilla BMAPモーション value is a sheet key (補助 -> Rod, 計略 -> Command, 守備 -> GuardStart, Dance, Thanks, ...).
The mod wrote motion names: 'Command' (War Cry, Duel, Shield Ally) and 'GuardStart' (Riposte) are not keys, so those four commands
played no gesture. This script writes the keys: 計略 (Command) and 守備 (GuardStart). The source scripts (war_cry.py, duel.py,
shield_ally.py, riposte_stance.py) now write the keys too.
Backup bak_bmapkeys/Skill.bin (first run). In place, idempotent. Run after the path-command data scripts. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from dump import key, cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_bmapkeys/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
NEW = {'SID_FW_鬨の声': '計略', 'SID_FW_決闘': '計略', 'SID_FW_盾の守り': '計略', 'SID_FW_リポストの構え': '守備'}
OLD = {'計略': 'Command', '守備': 'GuardStart'}
def sheet(S):
    i = S.S.inst[3]; t = S.S.types[i['type']]; assert i['name'] == 'モーション' and t['fields'][0][:2] == ('モーション群', 'string[]'), i
    return {key(S.K, i['rows'] + t['rs'] * r): cell(S.K, i['rows'] + t['rs'] * r, t['fields'][0]) for r in range(i['count'])}
S = SK(G + 'Skill.bin'); assert S.F[148][0] == 'BMAPモーション' and S.F[147][0] == '戦闘モーション'
M = sheet(S)
for k, v in NEW.items():
    assert M[v] == [OLD[v]], (v, M[v]); assert S.get(k, 148) in (v, OLD[v]), (k, S.get(k, 148))
    if S.get(k, 148) != v: S.sptr(k, 148, v)
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin'); M = sheet(N)
bad = [(k, N.F[j][0], N.get(k, j)) for k in N.rows for j in (147, 148) if N.get(k, j) and N.get(k, j) not in M]
assert not bad, bad
diff = [(k, N.F[j][0], B.get(k, j), N.get(k, j)) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
for d in diff: print(d)
assert all(d[0] in NEW and d[1] == 'BMAPモーション' for d in diff) and set(N.rows) == set(B.rows), diff
print('bmap motion keys: ok', len(diff), 'cells; every 戦闘モーション / BMAPモーション value is a モーション sheet key')
