"""Balance proposal 10 (approved 2026-11-30): Baozi, Sucker Punch enemy-phase first strike Trigger % = Lck -> Lck / 2
(SID_FW_ucls_ヒョウシ 引数１ 1016 -> 1017; the [e] row carries no roll). Crit immunity unchanged. Help EN / CN.
Backups bak_balance/*.p10."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p10'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); k = 'SID_FW_ucls_ヒョウシ'
assert [S.get(k, j) for j in (23, 24, 25)] == [1016, 5, 1005] and S.get('SID_[e]FW_ucls_ヒョウシ', 23) == 0
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
TX = ("[War Monk] In enemy's phase, unit attacks first\nduring combat. Trigger % = Lck ÷ 2. Unit cannot\nsuffer a critical attack.",
      '【武僧】在敌方行动阶段中战斗时，\n根据（幸运÷2）%几率发动。自己变为先攻。\n不会受到必杀的一击。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55, 24)[li]
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Hyo']
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
