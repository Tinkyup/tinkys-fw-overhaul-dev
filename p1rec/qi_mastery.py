"""Owner 2026-12-07 ("Qi mastery is too OP", approved: Avo+20 for Long and Gaitz, Dex % kept; "why gaitz does not have the icon flash").
Skill.bin: SID_気の熟知 (Long) and SID_[e]FW_Gaitz: 回避 40 -> 20, 引数0 '+40' -> '+20'. SID_[e]FW_Gaitz had no name / icon and 表示 4, so nothing
showed when it triggered: name, help and icon of his display row, 表示 7 (as the game's hidden rolled rows, e.g. SID_[e]勝利の風[回避]).
Text: MSID_H_FW_Disp_Gaitz from hidden_display_data.py (Long's help uses 引数0). Backups bak_qi/. Idempotent."""
import sys, os, shutil, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; BK = '/home/claude/p1rec/bak_qi/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
S = SK(R + 'GameData/Skill.bin'); Z, D = 'SID_[e]FW_Gaitz', 'SID_[e]FW_disp_Gaitz'
for k in ('SID_気の熟知', Z):
    assert S.get(k, 62) in (40, 20); S.num(k, 62, 20)
    if S.get(k, 3) != ['+20']: S.strs(k, 3, ['+20'])
for j in (0, 2, 154):
    if S.get(Z, j) != S.get(D, j): S.sptr(Z, j, S.get(D, j))
S.num(Z, 140, 7); S.save(R + 'GameData/Skill.bin')
ns = {'B': None}; src = open('/home/claude/p1rec/hidden_display_data.py').read(); exec(src, ns)
h = next(e for e in ns['H'] if e[1] == 'Gaitz')
for lang, txt in (('USen', h[4]), ('CNzh', h[5])):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_Disp_Gaitz']
    if M.texts[i] != txt.encode() + b'\0': M.texts[i] = txt.encode() + b'\0'; b = zstandard.ZstdCompressor(level=19).compress(M.encode()); open(p, 'wb').write(b)
A, B = SK(BK + 'GameData_Skill.bin'), SK(R + 'GameData/Skill.bin')
print([(k, B.F[j][0], A.get(k, j), B.get(k, j)) for k in B.rows for j in range(len(B.F)) if A.get(k, j) != B.get(k, j)])
for l in ('USen', 'CNzh'):
    x, y = [msbtx.Msbt(msbtx.raw(p)) for p in (BK + 'Msg_%s_Skill.msbt.zst' % l, R + 'Msg/%s/Skill.msbt.zst' % l)]
    print(l, [(k, y.texts[y.labels[k]].decode()) for k in y.labels if x.texts[x.labels[k]] != y.texts[y.labels[k]]])
