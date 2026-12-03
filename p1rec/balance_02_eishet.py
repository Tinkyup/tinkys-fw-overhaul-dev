"""Balance proposal 2 (approved): Eishet. Devoted Tide heals a third of the damage dealt (was half);
Undertow Trigger % = Str / 2 (was Str); Undertow+ Trigger % = Str (was always).
Roll codes as in the pack's other rows: 引数１ 1016 = stat %, 1017 = stat / 2 %."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin')
A, B, T = 'SID_FW_引潮', 'SID_FW_引潮＋', 'SID_FW_献潮'
assert [S.get(A, j) for j in (27, 28, 29)] == [1016, 5, 1001] and [S.get(B, j) for j in (27, 28, 29)] == [0, 0, 0] and S.get(T, 39) == ['3200']
S.num(A, 27, 1017)
S.num(B, 27, 1016); S.num(B, 28, 5); S.num(B, 29, 1001)
S.val(T, 33)
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
print([S.get(A, j) for j in (27, 28, 29)], [S.get(B, j) for j in (27, 28, 29)], S.get(T, 39), S.get(T, 3))
HA, HB, HT = S.get(A, 2), S.get(B, 2), S.get(T, 2); assert HA != HB
TX = {HA: ("If unit's attack hits, inflicts Slow on foe.\nTrigger % = Str ÷ 2.", '攻击命中时，\n根据（力量÷2）%几率发动。\n使敌人陷入钝化状态。'),
      HB: ("If unit's attack hits, inflicts Slow on foe.\nTrigger % = Str.", '攻击命中时，\n根据力量%几率发动。\n使敌人陷入钝化状态。'),
      HT: ('Unit recovers HP equal to a third of the damage\nthey deal. Trigger % = Lck.', '根据幸运%几率发动。\n以所造成伤害的三分之一回复自身HP。')}
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, tx in TX.items():
        i = M.labels[l]; old = M.texts[i]; z = old.index(b'\0'); M.texts[i] = tx[li].encode() + old[z:]
        assert max(len(x) for x in tx[li].split('\n')) <= (56 if li == 0 else 24), tx[li]
    open(p, 'wb').write(C.compress(M.encode())); M, _ = msbtx.load(p)
    print(lang, [repr(M.texts[M.labels[l]].split(b'\0')[0].decode()) for l in TX])
