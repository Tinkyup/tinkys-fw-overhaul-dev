"""Owner 2026-12-01: data form for Orpheus through his hub row's asset flag SID_電子兵 (orpheus_hubrow.py +
orpheus_roam_code.py). The join version (orpheus_dataform_join.py) had dropped the SID_電子兵 alternatives; restored:
  6191 / 6192: [AID_オルフェウス, SID_電子兵] (+ Spine) as the first alternative, the hub alternative kept;
  6181: [SID_電子兵] (the game's data soldiers and Orpheus with the flag), the hub alternative kept.
The flag only comes from his own hub row, which only places him before he joins; battles never pass it.
Both AssetTable files; backups bak_orpheusflag/. Every other row checked unchanged. Idempotent."""
import sys, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'
PATHS = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
J = ['AID_オルフェウス', '拠点', '!加入_オルフェウス']
OLD = {6181: [['SID_電子兵', '!AID_オルフェウス'], J], 6191: [J], 6192: [J + ['Spine']]}
NEW = {6181: [['SID_電子兵'], J], 6191: [['AID_オルフェウス', 'SID_電子兵'], J], 6192: [['AID_オルフェウス', 'SID_電子兵', 'Spine'], J + ['Spine']]}
BK = '/home/claude/p1rec/bak_orpheusflag/'; os.makedirs(BK, exist_ok=True)
for i, P in enumerate(PATHS):
    if not os.path.exists(BK + '%d.bin' % i): shutil.copy(P, BK + '%d.bin' % i)
    A = SK(P); A.log = []; rs = A.t['rs']; b0 = A.i['rows']; n = A.i['count']
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    for r in NEW: assert before[r][0] in (OLD[r], NEW[r]), (P, r, before[r][0])
    for r, cond in NEW.items():
        A.rows = {'x': b0 + rs * r}; A.nested('x', 0, cond)
    A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert len(after) == n
    for r in range(n):
        if r in NEW: assert after[r][0] == NEW[r] and after[r][1:] == before[r][1:], r
        else: assert after[r] == before[r], r
    print(P[-50:], {r: after[r][0] for r in NEW})
