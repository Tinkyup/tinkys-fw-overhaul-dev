"""Owner 2026-12-01 ("All 69 copies"): rival Long (PID_SC12_03_ロン) did not equip his record's SID_FW_逆掌＋ / SID_調魂＋; both
exist only in LID_ロン, and his copies had only LID_汎用 (cd_equip_code.py re-equips only abilities the unit has).
Every Person row whose look chain (アセット流用) ends at a roster character gets that character's 技能習得 entries it lacks,
appended after its own (the copy's current sets, incl. the game's enemy sets like LID_カイ_敵, are kept and stay first).
Side effect (owner told): copies also learn those personal abilities by level without clear data.
Writes with work72/sk.py strs() (schema entry size). Backup p1rec/Person.before_copylearn.bin. Idempotent."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
B = '/home/claude/p1rec/Person.before_copylearn.bin'
if not os.path.exists(B): shutil.copy(G, B)
P = SK(G); N = [f[0] for f in P.F]
J = N.index('技能習得'); A = N.index('アセット流用'); NUM = N.index('通し番号')
before = {k: [P.get(k, j) for j in range(len(P.F))] for k in P.rows if k}
def end(k):
    seen = {k}
    while True:
        n = before[k][A]
        if not n or n in seen or n not in before: return k
        seen.add(n); k = n
changed = {}
for k in before:
    e = end(k)
    if e == k or not before[e][NUM]: continue
    mine = before[k][J] or []; add = [x for x in (before[e][J] or []) if x not in mine]
    if add: P.strs(k, J, mine + add); changed[k] = (e, add)
P.save(G)
Q = SK(G)
for k in before:
    now = [Q.get(k, j) for j in range(len(Q.F))]
    if k in changed:
        assert now[:J] == before[k][:J] and now[J + 1:] == before[k][J + 1:], k
        assert now[J] == (before[k][J] or []) + changed[k][1], k
    else: assert now == before[k], k
    a = Q.rows[k] + Q.F[J][3]; n, es = struct.unpack_from('<HH', Q.K.data, a)
    assert n == 0 or es == Q.F[J][2], (k, es)
print('copies updated', len(changed), 'characters', len({v[0] for v in changed.values()}))
for k, (e, add) in sorted(changed.items()): print(' ', k, '+', add)
