"""Owner 2026-12-01: "Give the enemy Maria copies their underworld look back, while still keeping your Maria out of it on
every screen." AssetTable row 2225 (Maria's underworld look 104, 容姿 マリア冥闘士) only had [PID_冥将_マリア] since
2026-11-24, which no map uses, so the Part 3 enemy copies (PID_SC00_12_マリア, PID_SC00_15_マリア) had lost it. Restored the
game's two groups with the exclusions used for Shenlo / Baozi (look_pid_fix.py): [AID_マーナ, SID_冥界兵, !SID_[e]FW_mk_MariaLook,
!PID_マーナ, !拠点], [AID_マーナ, AID_マリア冥将, !SID_[e]FW_mk_MariaLook, !PID_マーナ, !拠点] (AID_マリア冥将 is set by the Part 3
Ishmael timeline row 5); [PID_冥将_マリア] kept. Your Maria is PID_マーナ with the marker skill; !拠点 also keeps the row out
of the hub. Both AssetTable copies (Mods, Timeskip looks in Part 1). Backups p1rec/bak_mariauw/."""
import sys, os, struct, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'
PATHS = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
BK = '/home/claude/p1rec/bak_mariauw/'; os.makedirs(BK, exist_ok=True)
OLD = [['PID_冥将_マリア']]
EX = ['!SID_[e]FW_mk_MariaLook', '!PID_マーナ', '!拠点']
NEW = [['AID_マーナ', 'SID_冥界兵'] + EX, ['AID_マーナ', 'AID_マリア冥将'] + EX, ['PID_冥将_マリア']]
for i, path in enumerate(PATHS):
    b = BK + '%d_AssetTable.bin' % i
    if not os.path.exists(b): shutil.copy(path, b)
    A = SK(path); K = A.K; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; f0 = A.F[0]
    before = [[cell(K, b0 + rs * r, f) for f in A.F] for r in range(n)]
    hit = [r for r in range(n) if before[r][0] in (OLD, NEW)]
    assert hit == [2225], (path, hit)
    if before[2225][0] == OLD:
        a = b0 + rs * 2225 + f0[3]; no = K.append(bytes(16 * len(NEW)))
        for m, cl in enumerate(NEW):
            inner = K.append(bytes(8 * len(cl)))
            for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
            struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(NEW), 16); K.set_ptr(a + 8, ('d', no))
        open(path, 'wb').write(K.encode())
    B = SK(path); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    for r in range(n):
        if r == 2225: assert after[r][0] == NEW and after[r][1:] == before[r][1:]
        else: assert after[r] == before[r], r
    print(path[len(R):], 'row 2225 ->', after[2225][0])
