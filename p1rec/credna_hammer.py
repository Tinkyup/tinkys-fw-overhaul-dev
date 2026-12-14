"""Credna plays the forge hammering for Repair in any class (owner 2026-12-14: "the hammer should always appear when Credna isn't a
Blacksmith!").
Repair's gesture is the motion 'Dance' of the acting unit's animation sets (Skill 戦闘モーション, see path_cmd_combat_motion.py). The
Blacksmith gets it from the class set AB_342MA_W3 / AB_342FA_W3 (clips from repair_forge.py); Orchel gets it in every class from her
own person set: AssetTable row [AID_オルヘル] -> アニメ [AB_021FA_W0, AE_021F], whose AnimSet row has Dance = AB_342FA_W3_Dance
(repair.py). Credna's person row [AID_クレール] had only [AE_006M], and the game has no AB_006 AnimSet row.
Same pattern for Credna:
  - AnimSet.bin: new row AB_006MA_W0 (copy of AB_342MA_W0: 兵種名 鍛冶師男素手, only Dance = AB_342MA_W3_Dance).
  - AssetTable.bin (both copies: Mods and 'Timeskip looks in Part 1'): the row [[AID_クレール]] アニメ [AE_006M] ->
    [AB_006MA_W0, AE_006M], edited in place (Orchel's row is in the same place in the table, after the class rows).
Tested in Eden before this script (test files built the same way): a unit given Credna's look (Person アセットフラグ AID_クレール),
The Trident with a lance, makes the hammering motion with the spark streaks during Repair, as a unit with Orchel's look does.
Backups p1rec/bak_crednahammer/ (first run); idempotent; diffs against the backups: AnimSet one new row, AssetTable that one cell.
usage: python3 credna_hammer.py"""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from dump import cell
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_crednahammer/'; os.makedirs(BK, exist_ok=True)
AN = D + 'Mods/romfs/GameData/AnimSet.bin'
AT = {'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin',
      'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
for k, p in [('AnimSet.bin', AN)] + list(AT.items()):
    if not os.path.exists(BK + k): shutil.copy(p, BK + k)
NEW, SRC, OLD, ANIM = 'AB_006MA_W0', 'AB_342MA_W0', ['AE_006M'], ['AB_006MA_W0', 'AE_006M']
# AnimSet
A = SK(AN)
if NEW not in A.rows: A.clone(SRC, NEW); A.save(AN)
A, B = SK(AN), SK(BK + 'AnimSet.bin')
assert NEW not in B.rows and set(A.rows) == set(B.rows) | {NEW}
assert all(A.get(k, j) == B.get(k, j) for k in B.rows for j in range(len(B.F)))
assert all(A.get(NEW, j) == A.get(SRC, j) for j in range(1, len(A.F))) and A.get(SRC, [f[0] for f in A.F].index('Dance')) == 'AB_342MA_W3_Dance'
print('AnimSet', NEW, {A.F[j][0]: A.get(NEW, j) for j in range(1, len(A.F)) if A.get(NEW, j) not in (0, None, '', [])})
# AssetTable
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k, P in AT.items():
    T = SK(P); an = [f[0].replace('\n', ' ') for f in T.F].index('アニメ'); rs = T.t['rs']; R = rows(T)
    hit = [r for r in range(len(R)) if R[r][0] == [['AID_クレール']]]; assert len(hit) == 1, hit; r = hit[0]
    assert R[r][an] in (OLD, ANIM), R[r][an]
    if R[r][an] != ANIM:
        T.rows = {'x': T.i['rows'] + rs * r}; T.strs('x', an, ANIM); T.save(P)
    X, Z = rows(SK(BK + k)), rows(SK(P)); assert len(X) == len(Z)
    d = [(i, j) for i in range(len(X)) for j in range(len(X[i])) if X[i][j] != Z[i][j]]
    assert d == [(r, an)] and Z[r][an] == ANIM, d
    print(k, 'row', r, X[r][an], '->', Z[r][an])
