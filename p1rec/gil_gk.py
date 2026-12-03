"""Gilchris's class ability Tyrant's Command moves from Castle Knight to Great Knight (owner's request):
required class marker on its rows and the class tag in its help text."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
S = SK(G + 'GameData/Skill.bin'); OLD, NEW = 'SID_[e]FW_job_フォートレス', 'SID_[e]FW_job_グレートナイト'
for k in ('SID_FW_ucls_ギルキルス', 'SID_[e]FW_ucls_ギルキルス', 'SID_[e]FW_ucls_ギルキルス[計]'):
    v = S.get(k, 30); assert any(OLD in g for g in v), (k, v)
    S.nested(k, 30, [[NEW if x == OLD else x for x in g] for g in v]); print(k, v, '->', S.get(k, 30))
S.save(G + 'GameData/Skill.bin')
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = G + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Gil']
    t = M.texts[i].decode('utf8'); old, new = (('[Castle Knight]', '[Great Knight]'), ('【要塞】', '【英勇骑士】'))[lang == 'CNzh']
    assert old in t, t; M.texts[i] = t.replace(old, new).encode('utf8'); print(lang, repr(M.texts[i].decode('utf8')))
    open(p, 'wb').write(C.compress(M.encode()))
