"""usage: skill_loop_check.py <romfs>   Stops on a loop in Skill.bin's own-side 必要スキル / 無効スキル (fields 30 / 31).
0x849E00 evaluates every listed skill the unit has with that skill's own lists (0x855580 -> 0x849E00), so a loop never ends and
the game crashes (stance crash, 2026-12-08). The base game has none. Read only."""
import sys
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
S = SK(sys.argv[1].rstrip('/') + '/GameData/Skill.bin')
G = {k: {y for f in (30, 31) for x in (S.get(k, f) or []) for y in x if y in S.rows} for k in S.rows if k}
assert sum(map(len, G.values())) > 1000, 'lists not read'
while True:   # drop skills that lead nowhere; what stays is a loop or leads into one
    end = [k for k, v in G.items() if not v]
    if not end: break
    for k in end: del G[k]
    for k in G: G[k] = {y for y in G[k] if y in G}
if G: sys.exit('skill condition loop: %s' % sorted(G))
print('skill condition loops: none')
