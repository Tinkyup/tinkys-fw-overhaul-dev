"""Owner 2026-12-08: "Also Eshmel's primary color should be brighter and match his eye color". AssetTable rows [AID_イシュマール, 男] / [.., 女]: マスク０ FFD54A -> FFFF87, the bright yellow of his iris
(most common iris colour in HD_IsmM01..04 / F01..04 _EBC; the iris also has orange F7CF87 and a teal top 5FB3B3). Both AssetTable.bin files. In place, after eshmel_swap.py (which accepts only the old gold). Backups bak_esheye/. Idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; os.makedirs('/home/claude/p1rec/bak_esheye', exist_ok=True); OLD, NEW = bytes.fromhex('ffd54aff'), bytes.fromhex('ffff87ff')
for n, P in enumerate((R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin')):
    b = '/home/claude/p1rec/bak_esheye/%d.bin' % n
    if not os.path.exists(b): shutil.copy(P, b)
    A = SK(P); F = {f[0]: f for f in A.F}; a0 = F['マスク０'][3]; D = A.K.data; hit = 0
    for r in range(A.i['count']):
        o = A.i['rows'] + A.t['rs'] * r
        if cell(A.K, o, A.F[0]) in ([['AID_イシュマール', '男']], [['AID_イシュマール', '女']]):
            hit += 1; assert bytes(D[o + a0:o + a0 + 4]) in (OLD, NEW); D[o + a0:o + a0 + 4] = NEW
    assert hit == 2; A.save(P); x, y = open(b, 'rb').read(), open(P, 'rb').read(); print(P[-45:], 'rows', hit, 'size', len(x), len(y), 'bytes changed', sum(p != q for p, q in zip(x, y)))
