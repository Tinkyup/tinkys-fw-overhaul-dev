"""Owner 2026-12-07: (1) the mod's Hard buff keeps only HP x1.5: SID_FW_難易度_強化 力 / 魔力 / 技 / 速さ / 守備 / 魔防 -> 1.0
(were 1.25 / 1.25 / 1.2 / 1.2 / 1.25 / 1.25); (2) Underworld Generals (every Person row with 冥将 in its PID, 37 rows)
相対成長 10 -> 0 (the base game's value; the +10 came from the older mod base in143, origin not recorded).
In place, backups p1rec/bak_hardhp/ (first run), idempotent, diffs against the backups.
Order: after pack_switch_hard_data.py (it rebuilds SID_FW_難易度_強化 from an older backup)."""
import sys, os, shutil, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'
BK = '/home/claude/p1rec/bak_hardhp/'; os.makedirs(BK, exist_ok=True)
for f in ('Skill.bin', 'Person.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
ROW = 'SID_FW_難易度_強化'; STATS = ['力', '魔力', '技', '速さ', '守備', '魔防']
S = SK(G + 'Skill.bin'); idx = {f[0]: j for j, f in enumerate(S.F) if f[1] == 'float'}
for n in STATS:
    j = idx[n]; struct.pack_into('<f', S.K.data, S.o(ROW) + S.F[j][-1], 1.0)
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin'); VP = SK(V + 'Person.bin'); jr = [j for j, f in enumerate(P.F) if f[0] == '相対成長'][0]
gens = [k for k in P.rows if k and '冥将' in k]
for k in gens:
    assert k in VP.rows and VP.get(k, jr) == 0, k
    if P.get(k, jr) != 0: P.num(k, jr, 0)
P.save(G + 'Person.bin')
# diffs vs backups
A, B = SK(BK + 'Skill.bin'), SK(G + 'Skill.bin'); d = []
for k in B.rows:
    for j in range(len(B.F)):
        if A.get(k, j) != B.get(k, j): d.append((k, B.F[j][0]))
assert sorted(d) == sorted((ROW, n) for n in STATS), d
f1 = struct.pack('<f', 1.0)
for n in STATS: assert struct.pack('<I', B.get(ROW, idx[n])) == f1, n
assert struct.unpack('<f', struct.pack('<I', B.get(ROW, idx['HP'])))[0] == 1.5
A, B = SK(BK + 'Person.bin'), SK(G + 'Person.bin'); d = []
for k in B.rows:
    for j in range(len(B.F)):
        if A.get(k, j) != B.get(k, j): d.append((k, B.F[j][0]))
assert all(x[1] == '相対成長' and x[0] in gens for x in d), d
print('Skill cells', len(STATS), '| generals', len(gens), 'changed vs backup', len(d))
