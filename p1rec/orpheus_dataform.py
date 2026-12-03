"""Orpheus in data form in Dagsion. His hub row carries アセットフラグ ['SID_電子兵'], but the rows that paint a body white
for SID_電子兵 (AssetTable 1492, 1493) also require AID_モブ, so on Orpheus (AID_オルフェウス, row 2327) only row 6181 matched
(footsteps, material, keyword) and he kept his normal colours. This adds copies of rows 1492 and 1493 with the condition
[AID_オルフェウス, SID_電子兵] (and the Spine variant): same colour values as the generic data soldiers.
Idempotent. usage: orpheus_dataform.py <AssetTable> ..."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from dump import cell
from transplant import Merger
SRC = {1492: ['SID_電子兵', 'AID_モブ'], 1493: ['SID_電子兵', 'AID_モブ', 'Spine']}
NEW = {1492: [['AID_オルフェウス', 'SID_電子兵']], 1493: [['AID_オルフェウス', 'SID_電子兵', 'Spine']]}
for P in sys.argv[1:]:
    A = SK(P); n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']
    rows = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    for r, c in SRC.items(): assert c in rows[r][0], (r, rows[r][0])
    todo = [r for r in SRC if not any(x[0] == NEW[r] for x in rows)]
    if not todo: print(P[-40:], 'already'); continue
    K = A.K
    Merger(K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [b0 + rs * r for r in todo], rs)
    A2 = SK.__new__(SK); A2.K = K; A2.reload(); A2.log = []
    for j, r in enumerate(todo):
        A2.rows = {'x': A2.i['rows'] + rs * (n + j)}; A2.nested('x', 0, NEW[r])
    A2.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert after[:n] == rows, 'existing rows changed'
    for j, r in enumerate(todo):
        assert after[n + j][0] == NEW[r] and after[n + j][1:] == rows[r][1:], (r, after[n + j])
    print(P[-40:], 'added rows', list(range(n, n + len(todo))), [after[x][0] for x in range(n, B.i['count'])])
