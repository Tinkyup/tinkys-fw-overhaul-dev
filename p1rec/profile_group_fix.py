"""Eishet / Yanjin facility lines (bath, theatre, dining, perch) never showed: the game finds a unit's facility code
(施設会話用識別子 'Ish' / 'Gan') through the profile *group* resolver (0x982200), which picks the last group member
whose 条件 holds. Vanilla puts two placeholder rows in their groups: PRF_イリアナ (group PRF_イシエト, condition
AID_イリアナ) and PRF_ペリアンドロス (group PRF_ガンシン, no condition at all). Those win, have no code, and every
facility label comes out empty. No Person uses either row, so they are taken out of the groups."""
import sys; sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Profile.bin'
Pr = SK(P)
for k in ('PRF_イリアナ', 'PRF_ペリアンドロス'):
    o = Pr.o(k) + Pr.F[1][3]
    Pr.K.ptr.pop(o, None); Pr.K.data[o:o + 16] = bytes(16)
Pr.save(P); Pr = SK(P)
for k in ('PRF_イリアナ', 'PRF_ペリアンドロス', 'PRF_イシエト', 'PRF_ガンシン'): print(k, 'group', Pr.get(k, 1), 'code', Pr.get(k, 15))
