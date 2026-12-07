"""Owner 2026-12-07 (approved): the older mod base's blanket +10 on Person 相対成長 removed. Every row that is relative-level in the
base game and the mod and is exactly 10 above the base game -> the base game's value. Kept: persons the player's skills
summon (Skill 召喚対象) and the dragon-form rows PID_竜化_*. Rows the base game has at a fixed level (duels, side stories:
made relative on purpose) and Part 1 map rows (p1gap.py) are not touched.
In place, list of changed rows in bak_offset10/rows.json, backup bak_offset10/Person.bin, idempotent, diffed."""
import sys, os, shutil, json
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; F = G + 'Person.bin'; BK = '/home/claude/p1rec/bak_offset10/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Person.bin'): shutil.copy(F, BK + 'Person.bin')
P = SK(F); V = SK('/home/claude/gd/x/GameData/Person.bin'); S = SK(G + 'Skill.bin')
i = {f[0]: n for n, f in enumerate(P.F) if f[0] in ('相対成長', '固定成長')}; jr, jf = i['相対成長'], i['固定成長']
js = [n for n, f in enumerate(S.F) if f[0] == '召喚対象'][0]; keep = {S.get(k, js) for k in S.rows if k and S.get(k, js)}
for k in P.rows:
    if not k or k not in V.rows or k in keep or k.startswith('PID_竜化_'): continue
    if P.get(k, jf) == 0 and V.get(k, jf) == 0 and P.get(k, jr) - V.get(k, jr) == 10: P.num(k, jr, V.get(k, jr))
P.save(F)
A, B = SK(BK + 'Person.bin'), SK(F); d = []
assert list(A.rows) == list(B.rows)
for k in B.rows:
    for n in range(len(B.F)):
        a, b = A.get(k, n), B.get(k, n)
        if a != b: assert n == jr and a - b == 10 and b == V.get(k, jr), (k, B.F[n][0], a, b); d.append(k)
json.dump(d, open(BK + 'rows.json', 'w'), ensure_ascii=False); print('rows changed vs backup', len(d))
