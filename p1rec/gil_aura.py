"""Gilchris, Tyrant's Command on Great Knight (owner's choice): gambit +1 -> Hit+10 to allies within 2 spaces.
Shown row SID_FW_ucls_ギルキルス takes the body of Klapka's aura row (same class, same effect), kept as a shown
class-ability row (種類 11, 表示 32780, as Orpheus's shown aura row); its state row SID_FW_ucls_ギルキルス[h] takes
the body of Klapka's [h] (命中 +10). The act-again row is untouched."""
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
A, H = 'SID_FW_ucls_ギルキルス', 'SID_FW_ucls_ギルキルス[h]'
assert S.get(A, 38) == 39 and S.get('SID_[e]FW_ucls_クラプカ[h]', 61) == 10 and S.get('SID_FW_ucls_オルフェウス', 140) == 32780
for src, dst in (('SID_[e]FW_ucls_クラプカ', A), ('SID_[e]FW_ucls_クラプカ[h]', H)):
    nm, hp = S.get(dst, 0), S.get(dst, 2); body(src, dst); S.sptr(dst, 0, nm); S.sptr(dst, 2, hp)
S.num(A, 8, 11); S.num(A, 140, 32780); S.strs(A, 120, [H]); S.nested(A, 30, [['SID_[e]FW_job_グレートナイト']])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin'); fn = [f[0].replace('\n', ' ') for f in S.F]
for k in (A, H, 'SID_[e]FW_ucls_ギルキルス'):
    print(k, {(j, fn[j]): S.get(k, j) for j in range(len(fn)) if S.get(k, j) not in (0, None, [], '', 1065353216, -1)})
print('rows changed', sorted(k for k in before if [S.get(k, j) for j in range(len(S.F))] != before[k]))
TX = {'MSID_H_FW_UCls_Gil': ("[Great Knight] Grants Hit+10 to allies within 2 spaces.\nAfter defeating a foe, allows unit to act again.\nTrigger % = Def.",
                             "【英勇骑士】周围2格内的我方命中+10。\n打倒敌人后，根据防守%几率发动，\n可再次行动。")}
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, tx in TX.items():
        i_ = M.labels[l]; old = M.texts[i_]; z = old.index(b'\0'); M.texts[i_] = tx[li].encode() + old[z:]
        assert max(len(x) for x in tx[li].split('\n')) <= (56 if li == 0 else 24), (l, tx[li])
    open(p, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(p); print(lang, repr(M.texts[M.labels['MSID_H_FW_UCls_Gil']].decode()))
