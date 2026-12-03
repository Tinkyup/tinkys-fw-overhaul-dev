"""Balance proposal 3 (approved): Smyrnos, Archmage enemy-phase first strike Trigger % = Mag -> Mag / 2 (roll 1016 -> 1017).
The follow-up row SID_[e]FW_ucls_スミルノス already rolls Mag / 2."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); k = 'SID_FW_ucls_スミルノス'
assert S.get(k, 23) in (1016, 1017) and [S.get(k, j) for j in (24, 25)] == [5, 1002] and S.get('SID_[e]FW_ucls_スミルノス', 23) == 1017
S.num(k, 23, 1017); S.save(G + 'Skill.bin'); print([SK(G + 'Skill.bin').get(k, j) for j in (23, 24, 25)])
lab = S.get(k, 2); C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i = M.labels[lab]; t = M.texts[i].decode('utf8')
    print(lang, repr(t))
    if lang == 'USen':
        pass
    else:
        pass
    t = ("[The Avatar] In enemy's phase, unit attacks first.\nTrigger % = Mag ÷ 2. When equipped with magic, will\nmake a follow-up regardless of AS. Trigger % = Mag ÷ 2.\x00",
         "【圣转神将】在敌方行动阶段中，\n根据（魔力÷2）%几率先攻。装备魔法时，\n根据（魔力÷2）%几率无视攻速追击。\x00")[lang == 'CNzh']   # re-wrapped to the game's 55 / 24 per line
    assert max(len(x) for x in t.rstrip('\x00').split('\n')) <= (55 if lang == 'USen' else 24)
    M.texts[i] = t.encode('utf8'); open(p, 'wb').write(C.compress(M.encode())); print('  ->', repr(msbtx.load(p)[0].texts[i].decode()))
