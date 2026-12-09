"""Ludia on the Orichaldia with a lance: upright-lance idle (owner 2026-12-09: "the spear pieces through her cape- possible to fix?").
Bardinger's idle (orichaldia_idle.py) runs the shaft along her side, next to the flare of the Part 3 cape (CD_036y).
AnimSet.bin: new row AB_992FC_W2, clone of AB_354FC_W2 (only the four idle slots), slots = Seere's clips 'AB_394FC_W2&'.
Not AB_394FC_W2 itself: that also replaces the critical hit. AssetTable.bin (both copies): her row lists AB_992FC_W2.
Run after orichaldia_idle.py. Backups bak_ludiaidle/; idempotent; diffs against the backups."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from dump import cell
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_ludiaidle/'; os.makedirs(BK, exist_ok=True)
F = {'AnimSet.bin': D + 'Mods/romfs/GameData/AnimSet.bin', 'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin',
     'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
for k, p in F.items():
    if not os.path.exists(BK + k): shutil.copy(p, BK + k)
SRC, NEW = 'AB_354FC_W2', 'AB_992FC_W2'; IDLE = ('IdleStart', 'IdleLoop', 'IdleDStart', 'IdleDLoop')
A = SK(F['AnimSet.bin']); n = [f[0] for f in A.F]; assert all(A.get('AB_394FC_W2', n.index(s)) == '&' for s in IDLE)
if NEW not in A.rows:
    A.clone(SRC, NEW)
    for s in IDLE: A.sptr(NEW, n.index(s), 'AB_394FC_W2&')
    A.sptr(NEW, n.index('兵種名'), 'オリハルディア女槍_ルルディヤー'); A.save(F['AnimSet.bin'])
A, B = SK(F['AnimSet.bin']), SK(BK + 'AnimSet.bin'); assert list(A.rows) == list(B.rows) + [NEW]
assert all(A.get(k, j) == B.get(k, j) for k in B.rows for j in range(len(n)))
print(NEW, {n[j]: A.get(NEW, j) for j in range(len(n)) if A.get(NEW, j) not in (None, '', 0, [], 0.0)})
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k in ('AssetTable.bin', 'AssetTable_timeskip.bin'):
    T = SK(F[k]); an = [f[0].replace('\n', ' ') for f in T.F].index('アニメ'); R = rows(T)
    hit = [r for r, x in enumerate(R) if x[0] == [['JID_オリハルディア', '女', '槍', 'AID_ルルディヤー', '!ダンジョン']]]
    assert len(hit) == 1 and R[hit[0]][an] in (['AB_354FC_W#'], [NEW]), (k, hit)
    if R[hit[0]][an] != [NEW]: T.rows = {'x': T.i['rows'] + T.t['rs'] * hit[0]}; T.strs('x', an, [NEW]); T.save(F[k])
    X, Y = rows(SK(BK + k)), rows(SK(F[k])); assert len(X) == len(Y)
    print(k, [(r, j, X[r][j], Y[r][j]) for r in range(len(X)) for j in range(len(X[r])) if X[r][j] != Y[r][j]])
