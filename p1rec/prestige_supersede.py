"""Owner 2026-12-07 ("prestige always supersedes", approved): every lower tier of a prestige ability (same tier group by skill number
and 習得優先, as 0x6FF7C0 builds them; 種類 10 or 1) gets the prestige in its 無効スキル, so it is off once the unit has the prestige.
Run after prestige_skills.py. In place, backup bak_supersede/Skill.bin, idempotent, diffed."""
import sys, os, shutil, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_supersede/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(F, BK + 'Skill.bin')
S = SK(F); num = lambda k: struct.unpack_from('<H', S.K.data, S.o(k) + 0x16)[0]
g = 0; prev = 255; grp = {}
for k in sorted((k for k in S.rows if k), key=num):
    q = S.get(k, 12)
    if not q: prev = 255; continue
    if prev > q: g += 1
    grp[k] = g; prev = q
low = {k: q for q in grp if q.startswith('SID_FW_P_') for k in grp if grp[k] == grp[q] and S.get(k, 12) < S.get(q, 12) and S.get(k, 8) in (1, 10)}
assert not any(k.startswith('SID_FW_P_') for k in low); n = 0
for k, q in low.items():
    cur = S.get(k, 31) or []
    if [q] not in cur: S.nested(k, 31, cur + [[q]]); n += 1
if n: S.save(F)
A, B = SK(BK + 'Skill.bin'), SK(F); d = 0
for k in B.rows:
    for j in range(len(B.F)):
        a, b = A.get(k, j), B.get(k, j)
        if a != b: assert j == 31 and b == (a or []) + [[low[k]]], (k, j, a, b); d += 1
print('lower tiers', len(low), 'added now', n, 'changed vs backup', d)
