"""Solel / Lyrah copies (owner rules 2026-12-01 'apply to all' / 'All 69 copies'): the two Person rows whose look chain ends
at them - PID_SCXX_08_ソレル (Solel's paralogue guest) and PID_SC00_14_ライラー人 (Lyrah's Part 3 human boss) - get the
character's unique-class pair (SID_FW_ucls_* + SID_[e]FW_ucls_*) appended to 強制スキル, SID_[e]FW_zz_exclpad in 除外スキル,
and the character's learn sets appended to 技能習得. Written with work72/sk.py strs() (schema entry size). Idempotent."""
import sys, struct
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
P = SK(G); N = [f[0] for f in P.F]; J13, J14, J12 = 13, 14, N.index('技能習得')
before = {k: [P.get(k, j) for j in range(len(N))] for k in P.rows if k}
for cp, ch in (('PID_SCXX_08_ソレル', 'PID_ソレル'), ('PID_SC00_14_ライラー人', 'PID_ライラー')):
    assert before[cp][N.index('アセット流用')] == ch
    want = [s for s in before[ch][J13] if 'ucls_' in s]; cur = before[cp][J13] or []
    add = [s for s in want if s not in cur]
    if add: P.strs(cp, J13, cur + add)
    ex = before[cp][J14] or []
    if 'SID_[e]FW_zz_exclpad' not in ex: P.strs(cp, J14, ex + ['SID_[e]FW_zz_exclpad'])
    ls = before[cp][J12] or []; la = [x for x in before[ch][J12] if x not in ls]
    if la: P.strs(cp, J12, ls + la)
P.save(G); Q = SK(G)
for k in before:
    now = [Q.get(k, j) for j in range(len(N))]
    if k in ('PID_SCXX_08_ソレル', 'PID_SC00_14_ライラー人'):
        for j in range(len(N)):
            if j not in (J12, J13, J14): assert now[j] == before[k][j], (k, N[j])
        print(k, now[J12], now[J13], now[J14])
    else: assert now == before[k], k
    for j in (J12, J13, J14):
        n, es = struct.unpack_from('<HH', Q.K.data, Q.rows[k] + Q.F[j][3]); assert n == 0 or es == Q.F[j][2], (k, j, es)
print('ok')
