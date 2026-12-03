"""Gilchris: secondary and tertiary colours swapped (owner request), on his base appearance row (AID_ギルキルス)."""
import sys, struct; sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work33')
from sk import SK
from dump import cell
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/AssetTable.bin'
S = SK(P); F = [f[0] for f in S.F]; j1, j2 = F.index('マスク１'), F.index('マスク２')
for r in range(S.i['count']):
    o = S.i['rows'] + S.t['rs'] * r
    if cell(S.K, o, S.F[0]) == [['AID_ギルキルス']]:
        a1, a2 = o + S.F[j1][3], o + S.F[j2][3]
        v1, v2 = struct.unpack_from('<I', S.K.data, a1)[0], struct.unpack_from('<I', S.K.data, a2)[0]
        assert (v1, v2) == (0xFF6C3739, 0xFF6E9BBC), (hex(v1), hex(v2))
        struct.pack_into('<I', S.K.data, a1, v2); struct.pack_into('<I', S.K.data, a2, v1); print('row', r, 'swapped')
S.save(P)
