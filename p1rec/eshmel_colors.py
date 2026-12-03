"""Owner 2026-11-30: Eshmel's outfit (class) colours, AssetTable rows [AID_イシュマール, 男] and [AID_イシュマール, 女]:
マスク０ (primary) F0F7F9 unchanged; マスク１ (secondary) 607384 -> gold FFD54A (owner: flipped); マスク２ (tertiary) D4DCDC unchanged.
Both AssetTable.bin files (main, `Timeskip looks in Part 1`). Backups bak_eshcolor/."""
import sys, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
NEW = {'マスク０': 'f0f7f9ff', 'マスク１': 'ffd54aff', 'マスク２': 'd4dcdcff'}
OLD = {'マスク０': 'f0f7f9ff', 'マスク１': '607384ff', 'マスク２': 'd4dcdcff'}
os.makedirs('/home/claude/p1rec/bak_eshcolor', exist_ok=True)
for n, P in enumerate(FILES):
    b = '/home/claude/p1rec/bak_eshcolor/%d.bin' % n
    if not os.path.exists(b): shutil.copy(P, b)
    shutil.copy(b, P)
    A = SK(P); b0 = A.i['rows']; rs = A.t['rs']; F = {f[0]: f for f in A.F}
    rows = [r for r in range(A.i['count']) if cell(A.K, b0 + rs * r, A.F[0]) in ([['AID_イシュマール', '男']], [['AID_イシュマール', '女']])]
    assert len(rows) == 2, rows
    for r in rows:
        o = b0 + rs * r
        for k, v in NEW.items():
            f = F[k]; assert bytes(A.K.data[o + f[3]:o + f[3] + 4]).hex() == OLD[k] and f[2] == 4, (k, cell(A.K, o, f), f)
            A.K.data[o + f[3]:o + f[3] + 4] = bytes.fromhex(v)
    A.save(P)
    B = SK(P); print(P[-50:], [(r, [bytes(B.K.data[B.i['rows'] + rs * r + F[k][3]:B.i['rows'] + rs * r + F[k][3] + 4]).hex() for k in NEW]) for r in rows])
    before = SK(b); assert B.i['count'] == before.i['count']
    diff = [r for r in range(B.i['count']) if [cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] != [cell(before.K, before.i['rows'] + rs * r, f) for f in before.F]]
    assert diff == rows, diff
