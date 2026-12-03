"""Balance proposal 1 (approved): Yanjin, Furnace Heart Atk+4 / Hit+15 -> Atk+3 / Hit+10."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); k = 'SID_FW_炉心'
assert [S.get(k, j) for j in (57, 58, 61)] == [4, 4, 15]
S.num(k, 57, 3); S.num(k, 58, 3); S.num(k, 61, 10); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (57, 58, 61)])
C = zstandard.ZstdCompressor(level=19)
for lang, a, b in (('USen', 'Atk+4 and Hit+15', 'Atk+3 and Hit+10'), ('CNzh', '攻击+4、命中+15', '攻击+3、命中+10')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_Furnace']
    t = M.texts[i].decode('utf8'); assert a in t; M.texts[i] = t.replace(a, b).encode('utf8')
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode('utf8')))
