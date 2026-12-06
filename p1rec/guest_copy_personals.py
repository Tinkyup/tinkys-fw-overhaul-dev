"""Guest copies get their character's mod personal abilities (owner 2026-12-06: "why Theodora only has 1 personal when the
mod gave another one?"; owner chose "Approve all").
The mod's personals are forced skills (Person 強制スキル) on the roster rows only, so a story copy fighting on your side
(no roster flag, Person アセット流用 chain ending at a roster character, placed on Dispos 軍 0 in some map) lacked them.
For every such copy that is never placed on 軍 1: each forced skill of its roster character that the vanilla row does not
have (gd/x/GameData/Person.bin) and the copy lacks is appended to the copy's list, in the roster row's order.
Person.bin backup p1rec/bak_guestpersonal/Person.bin (first run); always rebuilds from it; diffs the result against it."""
import sys, os, shutil, collections
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_guestpersonal/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Person.bin'): shutil.copy(G + 'Person.bin', BK + 'Person.bin')
src = open('/home/claude/p1rec/enemy_tiers.py').read()
sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
ns = {'collections': collections, 'IsFile': IsFile, 'Schema': Schema, 'cell': cell, 'struct': __import__('struct')}
exec(src[src.index('def groups'):src.index('return out', src.index('def groups')) + len('return out')], ns)   # Dispos reader
groups = ns['groups']
P = SK(BK + 'Person.bin'); V = SK('/home/claude/gd/x/GameData/Person.bin'); S = SK(G + 'Skill.bin')
FI = next(i for i, f in enumerate(P.F) if f[0] == '強制スキル'); assert P.F[FI][1:3] == ('data[]', 16), P.F[FI]   # 16-byte entries: string pointer at +0, 8 zero bytes (all 4132 vanilla entries); SK.strs writes that
AS = next(i for i, f in enumerate(P.F) if f[0] == 'アセット流用'); FL = 3; assert P.F[FL][0] == 'フラグ'
side = collections.defaultdict(set)
for f in sorted(os.listdir(G + 'Dispos/')):
    for d in groups(G + 'Dispos/' + f): side[d.get('個人')].add(d.get('軍'))
def end(k):
    c = P.get(k, AS); n = 0
    while c and c in P.rows and P.get(c, AS) and n < 9: c = P.get(c, AS); n += 1
    return c
plan = collections.OrderedDict()
for k in P.rows:
    if not isinstance(k, str) or (P.get(k, FL) or 0) & 1: continue
    s = side.get(k, set())
    if 0 not in s or 1 in s: continue
    r = end(k)
    if not r or r not in P.rows or not (P.get(r, FL) or 0) & 1: continue
    van = (V.get(r, FI) or []) if r in V.rows else []
    have = P.get(k, FI) or []
    add = [x for x in (P.get(r, FI) or []) if x not in van and x not in have]
    for x in add: assert x in S.rows, (k, x)
    if add: plan[k] = (r, have + add)
for k, (r, new) in plan.items(): P.strs(k, FI, new)
P.save(G + 'Person.bin')
# ---- checks against the backup
B, N = SK(BK + 'Person.bin'), SK(G + 'Person.bin')
assert list(B.rows) == list(N.rows)
for k in B.rows:
    for j in range(len(B.F)):
        b, n = B.get(k, j), N.get(k, j)
        if k in plan and j == FI:
            assert n == plan[k][1] and n[:len(b or [])] == (b or []), k
        else: assert b == n, (k, B.F[j][0])
chars = collections.Counter(r for r, _ in plan.values())
print('guest copies updated:', len(plan), 'of', len(chars), 'characters;', sum(len(n) - len(B.get(k, FI) or []) for k, (r, n) in plan.items()), 'skills added')
for r, c in chars.items(): print(' ', r, c)
