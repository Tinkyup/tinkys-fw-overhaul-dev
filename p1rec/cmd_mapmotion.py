"""Owner 2026-12-10 test after the target-menu route: "Repair - Animation is STILL not the forge animation with hammer?",
"War Cry - not taking effect, enemies are also not taunted".
Traced (main.mem, read only): the map gesture of a skill action (BMAPモーション, 0x7BAE60) is played by 0x7B7B00 (and the
matching step 0x7B7090) only when the skill's 表示 (Skill +0x2F2, file offset 754) has bit 9 (0x200) or the battle runs in map
mode ([seq+0x59F8], set at 0x7B260C from 0x825CD0). Every vanilla skill with a map-only gesture has bit 9: all 種類 3 Specials
(0x207), the 種類 2 songs (0x207, e.g. SID_熱狂の歌_３部, and the mod's own SID_FW_熱狂の歌（マーナ）, which already runs through
the same Combat Arts flow) and the tribal songs (0x201, BMAP 補助). The five path commands have 表示 3, so with combat
animations on their gesture is skipped. Not traced: whether bit 9 also changes how the debuff of War Cry is granted.
Change (Skill.bin, in place, idempotent): 表示 |= 0x200 on SID_FW_リポストの構え, SID_FW_鬨の声, SID_FW_修理, SID_FW_決闘,
SID_FW_盾の守り. Nothing else. SID_踊る (vanilla Dance, 表示 7, own combat Dance motion) is left as it is.
Backup bak_cmdmapmotion/Skill.bin (first run). Run after war_cry.py, repair.py, duel.py, shield_ally.py and the Riposte
script when they are rerun. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_cmdmapmotion/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
ROWS = ['SID_FW_リポストの構え', 'SID_FW_鬨の声', 'SID_FW_修理', 'SID_FW_決闘', 'SID_FW_盾の守り']
S = SK(G + 'Skill.bin'); J = [f[0] for f in S.F].index('表示'); assert S.F[J][1] == 'b16' and S.F[J][3] == 754
for k in ROWS:
    v = S.get(k, J); assert v & ~0x200 == 3, (k, v)
    if v != v | 0x200: S.num(k, J, v | 0x200)
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin'); diff = []
for k in N.rows:
    for j in range(len(N.F)):
        a, b = N.get(k, j), (B.get(k, j) if k in B.rows else None)
        if a != b: diff.append((k, N.F[j][0], b, a))
assert len(N.rows) == len(B.rows)
for d in diff: print(d)
assert all(d[0] in ROWS and d[1] == '表示' for d in diff), diff
print('cmd map motion: ok', len(diff), 'cells')
