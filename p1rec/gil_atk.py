"""Gilchris, Tyrant's Command (owner: must not overlap Klapka's aura): the ally Hit+10 aura is replaced by
'If unit attacks first, grants Atk+3 during combat'. Shown row SID_FW_ucls_ギルキルス takes the body of SID_FW_炉心
(the pack's attacks-first Atk / Hit row, same shape as the game's 恐れ知らず), 物攻 / 魔攻 3, 命中 0, no
個人スキル無効 line, 種類 11 / 表示 32780, class marker Great Knight. [h] row no longer referenced."""
import sys, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin')
def body(src, dst):
    rs = S.t['rs']; a, b = S.o(src), S.o(dst)
    for sl in [x for x in S.K.ptr if b + 0x20 <= x < b + rs]: S.K.ptr.pop(sl)
    S.K.data[b + 0x20:b + rs] = S.K.data[a + 0x20:a + rs]
    for sl, v in list(S.K.ptr.items()):
        if a + 0x20 <= sl < a + rs:
            if b + sl - a not in S.K.slot_order: S.K.slot_order.append(b + sl - a)
            S.K.ptr[b + sl - a] = v
before = {k: [S.get(k, j) for j in range(len(S.F))] for k in S.rows if k}
A = 'SID_FW_ucls_ギルキルス'; assert S.get(A, 120) == ['SID_FW_ucls_ギルキルス[h]'] and S.get('SID_FW_炉心', 57) == 4
nm, hp = S.get(A, 0), S.get(A, 2); body('SID_FW_炉心', A); S.sptr(A, 0, nm); S.sptr(A, 2, hp)
S.num(A, 8, 11); S.num(A, 140, 32780); S.num(A, 57, 3); S.num(A, 58, 3); S.num(A, 61, 0)
S.nested(A, 31, []); S.nested(A, 30, [['SID_[e]FW_job_グレートナイト']]); S.sptr(A, 154, 'IconSkill_SID_恐れ知らず')
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin'); fn = [f[0].replace('\n', ' ') for f in S.F]
print(A, {(j, fn[j]): S.get(A, j) for j in range(len(fn)) if S.get(A, j) not in (0, None, [], '', 1065353216, -1)})
print('rows changed', sorted(k for k in before if [S.get(k, j) for j in range(len(S.F))] != before[k]))
TX = ("[Great Knight] If unit attacks first, grants Atk+3\nduring combat. After defeating a foe, allows unit to\nact again. Trigger % = Def.",
      "【英勇骑士】若战斗时为先攻，攻击力+3。\n打倒敌人后，根据防守%几率发动，\n可再次行动。")
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i_ = M.labels['MSID_H_FW_UCls_Gil']
    old = M.texts[i_]; z = old.index(b'\0'); M.texts[i_] = TX[li].encode() + old[z:]
    assert max(len(x) for x in TX[li].split('\n')) <= (56 if li == 0 else 24)
    open(p, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(p); print(lang, repr(M.texts[M.labels['MSID_H_FW_UCls_Gil']].decode()))
