"""Balance proposal 5 (owner: Royal Guard unchanged, only Tyrant's Command): act-again roll Def -> Def / 2 (1016 -> 1017)."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); k = 'SID_[e]FW_ucls_ギルキルス'
assert S.get(k, 23) in (1016, 1017) and [S.get(k, j) for j in (24, 25)] == [5, 1006]
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
TX = ("[Great Knight] If unit attacks first, grants Atk+3\nduring combat. After defeating a foe, allows unit to\nact again. Trigger % = Def ÷ 2.",
      "【英勇骑士】若战斗时为先攻，攻击力+3。\n打倒敌人后，根据（防守÷2）%几率发动，\n可再次行动。")
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    assert max(len(x) for x in TX[li].split('\n')) <= (55 if li == 0 else 24), TX[li]
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels['MSID_H_FW_UCls_Gil']
    old = M.texts[i]; z = old.index(b'\0'); M.texts[i] = TX[li].encode() + old[z:]
    open(p, 'wb').write(C.compress(M.encode())); print(lang, repr(msbtx.load(p)[0].texts[i].decode()))
