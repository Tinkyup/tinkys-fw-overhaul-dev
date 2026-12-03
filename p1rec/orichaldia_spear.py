"""Orichaldia with a lance: the game's rows 464 / 468 add a second lance (左手 W8_000) and the class's own animation set
AB_392?C, which carries that lance across the back - through any cape. In the default outfit (the outfits that have
capes; the class's own body has none) the unit now uses the shared rider set AB_998?C and no second lance.
Two rows appended (only 左手 and アニメ set; see orichaldia_spear_fix.py) with condition [JID_オリハルディア, sex, 槍, デフォルト衣装]. Same mechanism as the
game's own default-outfit animation rows (2580 / 2582).  usage: orichaldia_spear.py <AssetTable> ..."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from dump import cell
from transplant import Merger
for P in sys.argv[1:]:
    A = SK(P); af = [f[0].replace('\n', ' ') for f in A.F]; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; LH, AN = af.index('左手'), af.index('アニメ')
    rows = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    plan = []
    for r, sex, anim in ((464, '男', 'AB_998MC_W#'), (468, '女', 'AB_998FC_W#')):
        assert rows[r][0] == [['JID_オリハルディア', sex, '槍']] and rows[r][LH] == 'W8_000', rows[r][:3]
        cond = ['JID_オリハルディア', sex, '槍', 'デフォルト衣装']
        if not any(x[0] == [cond] for x in rows): plan.append((r, cond, anim))
    if not plan: print(P[-40:], 'already done'); continue
    K = A.K; Src = IsFile(open(P, 'rb').read())
    Merger(K, Src).insert_rows('アセットテーブル', None, [b0 + rs * r for r, _, _ in plan], rs)
    A2 = SK.__new__(SK); A2.K = K; A2.reload(); A2.log = []
    for j, (r, cond, anim) in enumerate(plan):
        o = A2.i['rows'] + rs * (n + j); A2.rows = {'x': o}; A2.nested('x', 0, [cond]); A2.sptr('x', LH, 'null'); A2.strs('x', AN, [anim])
    A2.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert after[:n] == rows
    for j in range(len(plan)): print(P[-40:], n + j, after[n + j][0], [(af[q], v) for q, v in enumerate(after[n + j]) if q and v not in (0, None, [], '', 0.0)][:4])
