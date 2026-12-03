"""Owner 2026-12-01: Orpheus in data form in Dagsion "as long as he reverts back when joined and is normal in combat".
Why the previous [AID_オルフェウス, 拠点, !デモ] never matched: the condition set for script-placed characters (0x114DAA0)
adds デモ whenever the scene manager [0x2273900] exists and 拠点 for the hub scene type (0x11B68C0() == 1), so in Dagsion
デモ is set as well. New conditions (both AssetTable files):
  6191 / 6192 (white colours): [AID_オルフェウス, 拠点, !加入_オルフェウス] (+ Spine for 6192)
  6181 (Vision material / footsteps / keyword): [SID_電子兵, !AID_オルフェウス] (the game's data soldiers as before, not
       Orpheus via his hub row flag) and [AID_オルフェウス, 拠点, !加入_オルフェウス].
加入_<name> is the per-character join variable the game creates (0x6877xx: 面識 / 加入 / 死亡 / ...). Battles have no 拠点.
Dagsion scenes before he joins show data form too (owner accepted). Idempotent; backups p1rec/bak_orpheusjoin/."""
import sys, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'
PATHS = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
J = ['AID_オルフェウス', '拠点', '!加入_オルフェウス']
NEW = {6181: [['SID_電子兵', '!AID_オルフェウス'], J], 6191: [J], 6192: [J + ['Spine']]}
OLD = {6181: [['SID_電子兵'], ['AID_オルフェウス', '拠点', '!デモ']],
       6191: [['AID_オルフェウス', 'SID_電子兵'], ['AID_オルフェウス', '拠点', '!デモ']],
       6192: [['AID_オルフェウス', 'SID_電子兵', 'Spine'], ['AID_オルフェウス', '拠点', '!デモ', 'Spine']]}
BK = '/home/claude/p1rec/bak_orpheusjoin/'; os.makedirs(BK, exist_ok=True)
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
    print(P[len(R):], {r: after[r][0] for r in NEW})
