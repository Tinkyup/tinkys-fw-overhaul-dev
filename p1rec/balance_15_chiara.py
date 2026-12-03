"""Balance proposal 15 (approved 2026-11-30): Chiara, Huntress's Tally enemy-phase first strike Trigger % = Dex -> Dex / 2
(SID_FW_ucls_チェイエン 引数１ 1016 -> 1017; the [e] row carries no roll). Dex +2 per kill unchanged. Help EN / CN.
Backups bak_balance/*.p15."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p15'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); k = 'SID_FW_ucls_チェイエン'
assert [S.get(k, j) for j in (23, 24, 25)] == [1016, 5, 1003] and S.get('SID_[e]FW_ucls_チェイエン', 23) == 0
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
TX = ("[Bow Adept] In enemy's phase, unit attacks first\nduring combat. Trigger % = Dex ÷ 2. After defeating a\nfoe, grants Dex+2 until the end of the map. (Max +10)",
      '【宗师射手】在敌方行动阶段中战斗时，\n根据（技巧÷2）%几率先攻。打倒敌人时，\n技巧+2（上限为+10）。（持续到战斗地图结束）')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55, 24)[li]
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Che']
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
