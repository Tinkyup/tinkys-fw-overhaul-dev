"""Yanjin in The Avatar uses the Diviner's animations. The Diviner (JID_呪い師) has no class set of its own: it plays the
shared set AB_998MA only. The Avatar's row 613 gives every male [AB_998MA, AB_428MA]. Animation lists only grow (a later
row cannot take a set away), so: row 613 keeps AB_998MA only, and one appended row gives AB_428MA back to every male
Avatar except Yanjin: [JID_ジ・アヴァタール, 男, !AID_ガンシン, !ダンジョン] (in dungeons the game's dungeon set must stay
last, so the class set is left out there).  usage: yanjin_diviner_anim.py <AssetTable> ..."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from dump import cell
from transplant import Merger
COND = ['JID_ジ・アヴァタール', '男', '!AID_ガンシン', '!ダンジョン']
for P in sys.argv[1:]:
    A = SK(P); af = [f[0].replace('\n', ' ') for f in A.F]; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; AN = af.index('アニメ')
    rows = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    assert rows[613][0] == [['JID_ジ・アヴァタール', '男']] and rows[613][AN] in (['AB_998MA_W#', 'AB_428MA_W#'], ['AB_998MA_W#']), rows[613][:2]
    A.rows = {'x': b0 + rs * 613}; A.strs('x', AN, ['AB_998MA_W#'])
    K = A.K
    if not any(x[0] == [COND] for x in rows):
        tmpl = next(r for r in range(2853) if rows[r][0] and rows[r][AN] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(rows[r]) if j not in (0, AN)))
        Merger(K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [b0 + rs * tmpl], rs)
        A2 = SK.__new__(SK); A2.K = K; A2.reload(); A2.log = []
        A2.rows = {'x': A2.i['rows'] + rs * n}; A2.nested('x', 0, [COND]); A2.strs('x', AN, ['AB_428MA_W#']); A2.save(P)
    else: A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    diff = [r for r in range(n) if after[r] != rows[r]]
    print(P[-36:], 'changed', [(r, after[r][0], after[r][AN]) for r in diff], '| new', [[v for v in x if v not in (0, None, [], '', 0.0)] for x in after[n:]])
