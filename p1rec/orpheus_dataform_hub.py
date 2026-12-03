"""Owner 2026-12-01: Orpheus in data form everywhere in Dagsion, not only at his own Friday spot.
Why: his own hub row (オルフェウス_FW) is the only thing that gives him the flag SID_電子兵, but the game's random free-roam
placement can put him elsewhere (he has a roster number) and then skips his row (!キャラ配置済), so he showed normal colours.
Fix: the two colour rows from orpheus_dataform.py (copies of 1492 / 1493) get a second alternative
[AID_オルフェウス, 拠点, !デモ] (+ Spine): 拠点 is the game's own hub condition (vanilla: [AID_カイ, 拠点] = Cai's hub look),
!デモ is the game's own "not in a cutscene" condition (vanilla rows 55-57, 111-114), so his story cutscenes keep his colours.
Row 6181 ([SID_電子兵] only: Vision material, footsteps, keyword) gets the same alternative.
Battles and menus keep his normal colours. Idempotent. usage: orpheus_dataform_hub.py <AssetTable> ..."""
import sys
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
WANT = {('AID_オルフェウス', 'SID_電子兵'): [['AID_オルフェウス', 'SID_電子兵'], ['AID_オルフェウス', '拠点', '!デモ']],
        ('SID_電子兵',): [['SID_電子兵'], ['AID_オルフェウス', '拠点', '!デモ']],      # row 6181: Vision material / footsteps
        ('AID_オルフェウス', 'SID_電子兵', 'Spine'): [['AID_オルフェウス', 'SID_電子兵', 'Spine'], ['AID_オルフェウス', '拠点', '!デモ', 'Spine']]}
for P in sys.argv[1:]:
    A = SK(P); A.log = []; rs = A.t['rs']; b0 = A.i['rows']; n = A.i['count']
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    hit = {}
    for r in range(n):
        c = before[r][0]
        if c and tuple(c[0]) in WANT and (len(c) == 1 or c == WANT[tuple(c[0])]): hit[r] = WANT[tuple(c[0])]
    assert len(hit) == 3, hit
    for r, cond in hit.items():
        A.rows = {'x': b0 + rs * r}; A.nested('x', 0, cond)
    A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert len(after) == n
    for r in range(n):
        if r in hit: assert after[r][0] == hit[r] and after[r][1:] == before[r][1:], r
        else: assert after[r] == before[r], r
    print(P[-45:], {r: after[r][0] for r in hit})
