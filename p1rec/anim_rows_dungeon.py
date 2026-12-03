"""Character animation rows appended by the mod sit after the game's dungeon rows (2803-2845), whose sets must stay last
while exploring a dungeon. The game's own per-character sets (e.g. Orchel, rows 1745-1747) sit before that block. So the
appended rows get '!ダンジョン': Creek / Ludia on the Orichaldia."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
for P in sys.argv[1:]:
    A = SK(P); n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']
    for r in range(2853, n):
        c = cell(A.K, b0 + rs * r, A.F[0])
        if c and len(c) == 1 and 'JID_オリハルディア' in c[0] and '槍' in c[0] and any(x.startswith('AID_') for x in c[0]) and '!ダンジョン' not in c[0]:
            A.rows = {'x': b0 + rs * r}; A.nested('x', 0, [c[0] + ['!ダンジョン']]); print(P[-30:], r, cell(A.K, b0 + rs * r, A.F[0]))
    A.save(P)
