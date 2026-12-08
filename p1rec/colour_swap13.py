"""Owner 2026-12-08: "swap their primary and tertiary" (Lechner, Mars, Fortuna). AssetTable rows [AID_レヒネル] / [AID_マーズ] / [AID_フォトナ]: マスク０ <-> マスク２. Both AssetTable.bin files.
In place. The fixed scene rows (no condition, CD_143 / 004 / 008 / 165) are unchanged. Backups bak_swap13/. Idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from dump import cell
C = {'AID_レヒネル': ('373332', '6a58a2'), 'AID_マーズ': ('344c64', 'a85643'), 'AID_フォトナ': ('cf885a', 'ebeb70')}   # the game's first, third colour
R = '/home/claude/out143/04007EF01F8AE000/'; os.makedirs('/home/claude/p1rec/bak_swap13', exist_ok=True)
for n, P in enumerate((R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin')):
    b = '/home/claude/p1rec/bak_swap13/%d.bin' % n
    if not os.path.exists(b): shutil.copy(P, b)
    A = SK(P); F = {f[0]: f for f in A.F}; a0, a2 = F['マスク０'][3], F['マスク２'][3]; D = A.K.data; hit = []
    for r in range(A.i['count']):
        o = A.i['rows'] + A.t['rs'] * r; c = cell(A.K, o, A.F[0])
        if c and len(c) == 1 and len(c[0]) == 1 and c[0][0] in C:
            x, y = (bytes(D[o + a:o + a + 3]).hex() for a in (a0, a2))
            if x == y == '000000': continue   # rows of the same unit without colours
            p, t = C[c[0][0]]; assert (x, y) in ((p, t), (t, p)), (c, x, y); hit.append(c[0][0])
            D[o + a0:o + a0 + 3] = bytes.fromhex(t); D[o + a2:o + a2 + 3] = bytes.fromhex(p)
    assert sorted(hit) == sorted(C), hit
    A.save(P); x, y = open(b, 'rb').read(), open(P, 'rb').read(); print(P[-45:], hit, 'size', len(x), len(y), 'bytes changed', sum(p != q for p, q in zip(x, y)))
