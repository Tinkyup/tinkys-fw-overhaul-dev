"""Ludia and Creek on the Orichaldia with a lance: the class's lance set AB_392?C holds the lance reversed, butt up behind
the back - through the cape. For these two only, the class lance row no longer applies (rows 464 / 468 get '!AID_x') and
a new row gives them Bardinger's set instead, so their list is Bardinger's [AB_998?C, AB_354?C].
(The earlier attempt - re-adding AB_998 after AB_392 for every default outfit - had no effect in game and is removed.)
usage: orichaldia_idle.py <AssetTable> ..."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from dump import cell
from transplant import Merger
WHO = ((464, '男', 'AID_キリーク', 'AB_354MC_W#'), (468, '女', 'AID_ルルディヤー', 'AB_354FC_W#'))
for P in sys.argv[1:]:
    A = SK(P); af = [f[0].replace('\n', ' ') for f in A.F]; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; AN = af.index('アニメ')
    rows = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    for r, sex, aid, anim in WHO:
        assert rows[r][0] in ([['JID_オリハルディア', sex, '槍']], [['JID_オリハルディア', sex, '槍', '!' + aid]]), rows[r][0]
        A.rows = {'x': b0 + rs * r}; A.nested('x', 0, [['JID_オリハルディア', sex, '槍', '!' + aid]])
    todo = [(r, sex, aid, anim) for r, sex, aid, anim in WHO if not any(x[0] == [['JID_オリハルディア', sex, '槍', aid]] for x in rows)]
    K = A.K
    if todo:
        tmpl = next(r for r in range(2853) if rows[r][0] and rows[r][AN] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(rows[r]) if j not in (0, AN)))
        Merger(K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [b0 + rs * tmpl] * len(todo), rs)
        A2 = SK.__new__(SK); A2.K = K; A2.reload(); A2.log = []
        for j, (r, sex, aid, anim) in enumerate(todo):
            o = A2.i['rows'] + rs * (n + j); A2.rows = {'x': o}; A2.nested('x', 0, [['JID_オリハルディア', sex, '槍', aid]]); A2.strs('x', AN, [anim])
        A2.save(P)
    else: A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    diff = [r for r in range(n) if after[r] != rows[r]]
    print(P[-36:], 'changed rows', diff, [after[r][0] for r in diff], '| new', [[v for v in x if v not in (0, None, [], '', 0.0)] for x in after[n:]])
