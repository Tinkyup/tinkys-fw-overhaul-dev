"""Dancer can use black magic, The Cavalier (mounted and dismounted) white magic: Job.bin weapon field -1 (cannot) -> 0
(usable, no class bonus; the value Dancer already has for white magic). Eshmel's class ability moves from The Trident
to The Cavalier: the required class marker on its two rows and the class tag in its help text."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
J = SK(G + 'GameData/Job.bin'); jf = [f[0] for f in J.F]; B, W = jf.index('黒魔'), jf.index('白魔')
for k, j in (('JID_踊り子', B), ('JID_ザ・キャバリアー', W), ('JID_ザ・キャバリアー下馬', W)):
    print(k, jf[j], J.get(k, j), '-> 0'); assert J.get(k, j) in (-1, 0); J.num(k, j, 0)
J.save(G + 'GameData/Job.bin')
S = SK(G + 'GameData/Skill.bin')
for k in ('SID_FW_ucls_イシュマール', 'SID_[e]FW_ucls_イシュマール'):
    assert S.get(k, 30) == [['SID_[e]FW_job_ザ・トライデント']], S.get(k, 30)
    S.nested(k, 30, [['SID_[e]FW_job_ザ・キャバリアー']]); print(k, S.get(k, 30))
S.save(G + 'GameData/Skill.bin')
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = G + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Ism']
    t = M.texts[i].decode('utf8'); old, new = (('[The Trident]', '[The Cavalier]'), ('【岚枪神将】', '【烈骏神将】'))[lang == 'CNzh']
    assert old in t, t; M.texts[i] = t.replace(old, new).encode('utf8'); print(lang, repr(M.texts[i].decode('utf8')))
    open(p, 'wb').write(C.compress(M.encode()))
