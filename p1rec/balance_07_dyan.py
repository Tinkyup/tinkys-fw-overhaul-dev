"""Balance proposal 7 (approved 2026-11-30): Dyan, King's Retinue Crit +15 -> +10 (SID_[e]FW_王臣[m] 必殺).
Also fixes a leftover found while doing it: the crit row still needed SID_[e]FW_job_ソードマスター (missed when the
ability moved to Shadow Seeker), so the crit part never applied as a Shadow Seeker -> SID_[e]FW_job_シャドーシーカー.
Help text EN / CN. Backups bak_balance/*.p07."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p07'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); k = 'SID_[e]FW_王臣[m]'
assert S.get(k, 63) == 15 and S.get(k, 30) == [['SID_ダヤン本人', 'SID_[e]FW_job_ソードマスター']]
S.num(k, 63, 10); S.nested(k, 30, [['SID_ダヤン本人', 'SID_[e]FW_job_シャドーシーカー']])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin'); print(S.get(k, 63), S.get(k, 30))
TX = ('[Shadow Seeker] If an ally is within 2 spaces, grants\nCrit+10 to unit. Grants Dex+3.', '【探影者】周围2格内有我方时，\n必杀+10。技巧+3。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Day']
    old = M.texts[i]; assert b'+15' in old; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
