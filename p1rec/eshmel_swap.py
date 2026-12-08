"""Owner 2026-12-08: "swap eshmel primary and secondary". AssetTable rows [AID_イシュマール, 男] / [.., 女]: マスク０ F0F7F9 -> gold FFD54A, マスク１ FFD54A -> F0F7F9. Both AssetTable.bin files. In place, after
eshmel_colors.py (which restores an old backup: don't run it again). The fixed scene rows (CD_Ism..., no condition) are unchanged. Backups bak_eshswap/. Idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; os.makedirs('/home/claude/p1rec/bak_eshswap', exist_ok=True); W, Y = bytes.fromhex('f0f7f9ff'), bytes.fromhex('ffd54aff')
for n, P in enumerate((R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin')):
    b = '/home/claude/p1rec/bak_eshswap/%d.bin' % n
    if not os.path.exists(b): shutil.copy(P, b)
    A = SK(P); F = {f[0]: f for f in A.F}; a0, a1 = F['マスク０'][3], F['マスク１'][3]; D = A.K.data; hit = 0
    for r in range(A.i['count']):
        o = A.i['rows'] + A.t['rs'] * r
        if cell(A.K, o, A.F[0]) in ([['AID_イシュマール', '男']], [['AID_イシュマール', '女']]):
            hit += 1; v = (bytes(D[o + a0:o + a0 + 4]), bytes(D[o + a1:o + a1 + 4])); assert v in ((W, Y), (Y, W)), v
            D[o + a0:o + a0 + 4] = Y; D[o + a1:o + a1 + 4] = W
    assert hit == 2; A.save(P); x, y = open(b, 'rb').read(), open(P, 'rb').read(); print(P[-45:], 'rows', hit, 'size', len(x), len(y), 'bytes changed', sum(p != q for p, q in zip(x, y)))
