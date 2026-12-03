"""Balance proposal 18 (approved 2026-11-30): Alexandra, Bucephalus's Charge (cannot be countered when attacking first)
Trigger % = Spd -> Spd / 2 (SID_FW_ucls_アレキサンドラ 引数１ 1016 -> 1017, as in proposals 6 / 17). The [e] row (10 HP after
combat) carries no roll and is unchanged. Help EN / CN. Backups bak_balance/*.p18."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_balance/'
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    b = BK + f.replace('/', '_') + '.p18'
    if not os.path.exists(b): shutil.copy(R + f, b)
    shutil.copy(b, R + f)
S = SK(G + 'Skill.bin'); k = 'SID_FW_ucls_アレキサンドラ'
assert [S.get(k, j) for j in (23, 24, 25)] == [1016, 5, 1004] and S.get('SID_[e]FW_ucls_アレキサンドラ', 23) == 0
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
TX = ("[Celestial Trooper] If unit attacks first, unit cannot\nbe countered. Trigger % = Spd ÷ 2. After combat,\nrestores 10 HP to unit.",
      '【圣天翼兵】若战斗时为先攻，\n根据（速度÷2）%几率发动。不会受到反击。\n战斗后，自己的HP回复10。')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55, 24)[li] and TX[li].count('\n') <= 2
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Ale']
    old = M.texts[i]; M.texts[i] = TX[li].encode() + old[old.index(b'\0'):]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
