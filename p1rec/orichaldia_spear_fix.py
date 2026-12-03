"""The two appended Orichaldia rows were copies of the game's class rows 464 / 468 and so also carried the class masks and
容姿 (appearance) 'オリハルディア男/女'. Being the last rows of the table they overrode every character's own 容姿, so the
unit showed the generic class portrait. The rows now set only 左手 and アニメ."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
for P in sys.argv[1:]:
    A = SK(P); af = [f[0].replace('\n', ' ') for f in A.F]; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; keep = {af.index('条件'), af.index('左手'), af.index('アニメ')}
    for r in range(n):
        o = b0 + rs * r; row = [cell(A.K, o, f) for f in A.F]
        if row[0] and len(row[0]) == 1 and row[0][0][:1] == ['JID_オリハルディア'] and 'デフォルト衣装' in row[0][0] and '槍' in row[0][0]:
            for j, f in enumerate(A.F):
                if j in keep or row[j] in (0, None, [], '', 0.0): continue
                off, size = f[3], f[2]
                for q in range(0, size, 8): A.K.ptr.pop(o + off + q, None)
                A.K.data[o + off:o + off + size] = bytes(size)
            print(P[-40:], r, [(af[j], v) for j, v in enumerate([cell(A.K, o, f) for f in A.F]) if v not in (0, None, [], '', 0.0)])
    A.save(P)
