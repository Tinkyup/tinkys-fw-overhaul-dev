"""Owner 2026-12-01 ("apply to all"): every Person row whose look chain (アセット流用) ends at a roster character gets that
character's unique-class skills (its 強制スキル entries containing 'ucls_': SID_FW_ucls_<name>, plus SID_[e]FW_ucls_<name>
where the character has one) appended to its 強制スキル if missing; they need the class marker SID_[e]FW_job_<unique
class>, so they only act when the copy is in that class (e.g. a rival copy that takes it from the record). Where the copy's
除外スキル does not reach SID_[e]FW_zz_exclpad, that entry is appended (the reclass code needs it; check_class_abilities.py).
Long's copies were done by long_copy_skills.py. Nothing else changes. Backup p1rec/Person.before_copyucls.bin."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'; B = '/home/claude/p1rec/Person.before_copyucls.bin'
if not os.path.exists(B): shutil.copy(G, B)
P = SK(G); K = P.K; rs = P.t['rs']; b0 = P.i['rows']; FS = P.F[13]; FX = P.F[14]
rows = {key(K, b0 + rs * r): r for r in range(P.i['count'])}
before = {k: [cell(K, b0 + rs * r, f) for f in P.F] for k, r in rows.items() if k}
def chain(k):
    out = [k]; seen = {k}
    while k in rows:
        n = before[k][136]
        if not n or n == k or n in seen: break
        out.append(n); seen.add(n); k = n
    return out
def setlist(k, F, lst):
    a = b0 + rs * rows[k] + F[3]; arr = K.append(bytes(8 * len(lst)))
    for q, t in enumerate(lst): K.set_ptr(arr + 8 * q, ('s', t))
    struct.pack_into('<HH', K.data, a, len(lst), 8); K.set_ptr(a + 8, ('d', arr))
changed = {}
for k in before:
    e = chain(k)[-1]
    if e == k or not (before[e][2] or 0): continue
    want = [s for s in (before[e][13] or []) if 'ucls_' in s]
    cur = before[k][13] or []
    add = [s for s in want if s not in cur]
    if not add: continue
    setlist(k, FS, cur + add)
    ex = before[k][14] or []
    if 'SID_[e]FW_zz_exclpad' not in ex: setlist(k, FX, ex + ['SID_[e]FW_zz_exclpad'])
    changed[k] = add
open(G, 'wb').write(K.encode())
Q = SK(G)
for k, r in rows.items():
    if not k: continue
    now = [cell(Q.K, Q.i['rows'] + rs * r, f) for f in Q.F]
    if k in changed:
        assert now[:13] == before[k][:13] and now[15:] == before[k][15:]
        assert now[13] == (before[k][13] or []) + changed[k]
    else: assert now == before[k], k
print('copies updated', len(changed))
