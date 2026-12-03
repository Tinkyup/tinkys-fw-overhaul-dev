"""Klapka, class ability on Great Knight (owner's choice 3): gambit +2 (dead: a mounted class holds no battalion)
-> the aura becomes Hit+10 and Atk+2 to allies within 2 spaces.
Shown row SID_FW_ucls_クラプカ takes the body of her aura row SID_[e]FW_ucls_クラプカ (種類 11 / 表示 32780 kept, as
Orpheus's shown aura row); the old aura row leaves every forced list so the aura is not handed out twice;
state row [h]: 物攻 / 魔攻 +2 next to 命中 +10."""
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
A, E, H = 'SID_FW_ucls_クラプカ', 'SID_[e]FW_ucls_クラプカ', 'SID_[e]FW_ucls_クラプカ[h]'
assert S.get(A, 38) == 39 and S.get(E, 120) == [H] and S.get(H, 61) == 10
nm, hp = S.get(A, 0), S.get(A, 2); body(E, A); S.sptr(A, 0, nm); S.sptr(A, 2, hp); S.num(A, 8, 11); S.num(A, 140, 32780)
S.num(H, 57, 2); S.num(H, 58, 2)
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin'); fn = [f[0].replace('\n', ' ') for f in S.F]
for k in (A, H): print(k, {(j, fn[j]): S.get(k, j) for j in range(len(fn)) if S.get(k, j) not in (0, None, [], '', 1065353216, -1)})
print('rows changed', sorted(k for k in before if [S.get(k, j) for j in range(len(S.F))] != before[k]))
for k in S.rows:
    if k and k not in (A,) and any(E in (S.get(k, j) or []) for j in (119, 120)): print('still handed out by', k)
P = SK(G + 'Person.bin'); n = 0
for pid in list(P.rows):
    cur = P.get(pid, 13) or []
    if E in cur: P.strs(pid, 13, [x for x in cur if x != E]); n += 1; print(pid, cur, '->')
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin'); print(n, 'forced lists;', P.get('PID_クラプカ', 13))
TX = ("[Great Knight] Grants Hit+10 and Atk+2 to allies within\n2 spaces.", "【英勇骑士】周围2格内的我方\n命中+10，攻击力+2。")
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); i_ = M.labels['MSID_H_FW_UCls_Kra']
    old = M.texts[i_]; z = old.index(b'\0'); M.texts[i_] = TX[li].encode() + old[z:]
    assert max(len(x) for x in TX[li].split('\n')) <= (56 if li == 0 else 24)
    open(p, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(p); print(lang, repr(M.texts[M.labels['MSID_H_FW_UCls_Kra']].decode()))
