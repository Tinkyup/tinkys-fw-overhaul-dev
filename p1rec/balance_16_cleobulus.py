"""Balance proposal 16, part 1 only (owner 2026-11-30): Cleobulus, Chief Scholar Mag x1.5 -> Mag +5 to allies within 2.
SID_FW_学頭[h]: 魔力 rate (field 88) 1.5 -> 1.0, flat 魔力 (field 77) 0 -> 5. Part 2 (bond Mag x1.5) not approved: unchanged.
Help EN / CN in the game's wording ("Grants Res+3 to allies within 2 spaces"). Backups bak_balance/*.p16."""
import sys, os, shutil, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p16'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
ONE, ONEHALF = struct.unpack('<I', struct.pack('<f', 1.0))[0], struct.unpack('<I', struct.pack('<f', 1.5))[0]
S = SK(G + 'Skill.bin'); k = 'SID_FW_学頭[h]'
assert S.get(k, 88) == ONEHALF and S.get(k, 77) == 0
o = S.o(k) + S.F[88][3]; struct.pack_into('<I', S.K.data, o, ONE); S.num(k, 77, 5)
assert SK.__dict__ and S.get('SID_[e]FW_Cleobulus_with_Myson', 88) == ONEHALF      # bond untouched
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin'); print(k, S.get(k, 77), S.get(k, 88) == ONE)
TX = ('Grants Mag+5 to allies within 2 spaces.', '周围2格内的我方魔力+5。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_ChiefScholar']
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
