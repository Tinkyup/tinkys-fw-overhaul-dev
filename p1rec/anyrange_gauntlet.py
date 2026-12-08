"""Counter at any range with a melee gauntlet (Tahonia's Coiled Strike, Mu): owner 2026-12-07 "there is no animations".
AnimSet row AB_993FA_W5 (2026-11-26; used only by the AssetTable rows for Mu and Tahonia, both Battlemaster (Tahonia: The Eternal until tahonia_battlemaster.py), with a gauntlet that is
not a ring or a gun) only filled AttackR. AttackR is the running strike (battle motion 走; its clips have Signal_Hit, no Signal_Shoot), not
the ranged attack: that is AttackM* (魔, Signal_Shoot) or AttackS* (射, Signal_Shoot). Gauntlet rows have no AttackM clips, and AttackS is the
ring throw. Now AttackM1-3 / MC and AttackS1-3 / SC = the advanced-class running strike AB_998FA_W5_AttackR (owner 2026-12-07 "use
running strikes"; the first version had the standing punches, .before_run.py); AttackR is empty again (the class's own running strike). Backup bak_anyrange/AnimSet.bin; always rebuilds from the current file, idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/AnimSet.bin'; BK = '/home/claude/p1rec/bak_anyrange/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'AnimSet.bin'): shutil.copy(P, BK + 'AnimSet.bin')
K = 'AB_993FA_W5'; C = dict.fromkeys('123C', 'AB_998FA_W5_AttackR')
W = {'Attack' + t + h: c for t in 'MS' for h, c in C.items()}
A = SK(P); n = [f[0] for f in A.F]
for c in C.values():
    b = c.split('_'); f = '/mnt/user-data/uploads/131072/romfs/Animation/AB/%s/%s/%s.bfres.zst' % (b[1], b[2], c)
    assert not os.path.isdir('/mnt/user-data/uploads/131072') or os.path.exists(f), f
for a, c in W.items():
    if A.get(K, n.index(a)) != c: A.sptr(K, n.index(a), c)
r = A.o(K) + A.F[n.index('AttackR')][3]
if A.get(K, n.index('AttackR')): A.K.ptr.pop(r); A.K.data[r:r + 8] = bytes(8)
A.save(P)
X, Y = SK(BK + 'AnimSet.bin'), SK(P); assert list(X.rows) == list(Y.rows)
d = [(k, n[i], X.get(k, i), Y.get(k, i)) for k in Y.rows for i in range(len(n)) if X.get(k, i) != Y.get(k, i)]
assert {(k, a) for k, a, _, _ in d} == {(K, a) for a in list(W) + ['AttackR']}, d
print(*d, sep='\n')
