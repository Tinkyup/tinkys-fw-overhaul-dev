"""Owner 2026-12-08: "Rider armor plate and cape should also match, same as glow and dissolve edge" (as the mount: plates and cloth second colour, glow and dissolve edge first colour).
1. CD_426a-d / 427a-b colour mask: cloth / cape from the red channel (first colour) to the green one (second), where the plates are: cavalier_cloth_colour.py's code on these six models.
2. AssetTable rows [JID_ザ・キャバリアー下馬, 男 / 女, !デモ]: cavalier_glow.py's marker (scar and tattoo colour 0x464C5743), which only the two mounted rows had, so the rider on foot glows the same.
Both AssetTable.bin files, in place, backups bak_cavrider/. Idempotent. Previous models: git."""
import sys, os, shutil, struct
sys.path[:0] = ['/home/claude/p1rec', '/home/claude', '/home/claude/work72', '/home/claude/gd']
src = open('/home/claude/p1rec/cavalier_cloth_colour.py', encoding='utf8').read(); a = "for c in ('298', '298m'):"; assert src.count(a) == 1
exec(src.replace(a, "for c in ('426a', '426b', '426c', '426d', '427a', '427b'):"))
from sk import SK
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_cavrider/'; os.makedirs(BK, exist_ok=True); MG = struct.pack('<I', 0x464C5743)
ROWS = [[['JID_ザ・キャバリアー下馬', s, '!デモ']] for s in '男女']
for k, P in enumerate((R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin')):
    b = BK + '%d.bin' % k
    if not os.path.exists(b): shutil.copy(P, b)
    A = SK(P); F = {f[0]: f for f in A.F}; D = A.K.data; hit = 0
    for r in range(A.i['count']):
        q = A.i['rows'] + A.t['rs'] * r
        if cell(A.K, q, A.F[0]) in ROWS:
            hit += 1
            for nm in ('傷カラー', 'タトゥーカラー'):
                f = F[nm]; z = q + f[3]; assert f[2] == 4 and bytes(D[z:z + 4]) in (bytes(4), MG), (nm, bytes(D[z:z + 4])); D[z:z + 4] = MG
    assert hit == 2; A.save(P); x, y = open(b, 'rb').read(), open(P, 'rb').read(); print(P[-45:], 'rows', hit, 'size', len(x), len(y), 'bytes changed', sum(p != q for p, q in zip(x, y)))
