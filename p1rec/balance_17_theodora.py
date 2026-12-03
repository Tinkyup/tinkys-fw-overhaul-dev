"""Balance proposal 17 (approved 2026-11-30): Theodora, Elephant's Weight enemy-phase first strike Trigger % = Def -> Def / 2
(SID_FW_ucls_セオドラ 引数１ 1016 -> 1017; the [e] row carries no roll). Bld +5 unchanged. Help EN / CN.
Backups bak_balance/*.p17."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p17'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); k = 'SID_FW_ucls_セオドラ'
assert [S.get(k, j) for j in (23, 24, 25)] == [1016, 5, 1006] and S.get('SID_[e]FW_ucls_セオドラ', 23) == 0
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
TX = ("[Elephant Rider] In enemy's phase, unit attacks first\nduring combat. Trigger % = Def ÷ 2. Grants Bld+5.",
      '【战象兵】在敌方行动阶段中战斗时，\n根据（防守÷2）%几率发动。自己变为先攻。\n体格+5。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55, 24)[li]
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Seo']
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
