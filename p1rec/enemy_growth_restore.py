"""Owner 2026-12-08: "Make skirmishes and dungeons match stats too for enemies . You can restore all growths in that case". Enemy growths back to the base
game's (gd/x), now that army_match_code.py matches monsters too. Run last, after enemy_tiers.py / enemy_growth_lower.py.
- Job.bin 56-63 (generic growth HP..Res) of every base-game class. Kept: JID_バロール竜 and JID_冥界の柱 (no growths in the base game; final battle).
  JID_シャドーシーカー Spd 35 (base 55): the same share of his total as the 50 the owner got for "still too overtuned".
- Person.bin 87-96 (own growth, marker) of the persons without the roster flag that differ. Kept: your summons (召喚).
Fields 65 / 76 (Original Difficulty) stay. Backups bak_growthrestore/. Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'; BK = '/home/claude/p1rec/bak_growthrestore/'; os.makedirs(BK, exist_ok=True)
for f in ('Job.bin', 'Person.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
KEEP = ('JID_バロール竜', 'JID_冥界の柱'); SS = 'JID_シャドーシーカー'
J, J0, P, P0 = SK(G + 'Job.bin'), SK(V + 'Job.bin'), SK(G + 'Person.bin'), SK(V + 'Person.bin')
assert J.F[56][0] == 'HP' and J.F[60][0] == '速さ' and J.F[63][0] == '魔防' and P.F[87][0] == 'HP' and P.F[96][0] == '視界'
for k in J.rows:
    if not isinstance(k, str) or k not in J0.rows or k in KEEP: continue
    for i in range(56, 64):
        v = 35 if (k, i) == (SS, 60) else J0.get(k, i)
        if J.get(k, i) != v: J.num(k, i, v)
for k in P.rows:
    if not isinstance(k, str) or k not in P0.rows or (P.get(k, 3) or 0) & 1 or '召喚' in k: continue
    for i in range(87, 97):
        if P.get(k, i) != P0.get(k, i): P.num(k, i, P0.get(k, i))
J.save(G + 'Job.bin'); P.save(G + 'Person.bin')
for f, rg in (('Job.bin', range(56, 64)), ('Person.bin', range(87, 97))):
    A, B, C = SK(BK + f), SK(G + f), SK(V + f); assert list(A.rows) == list(B.rows); n = set()
    for k in B.rows:
        if not k: continue
        for i in range(len(B.F)):
            if A.get(k, i) != B.get(k, i): assert i in rg, (f, k, i); n.add(k)
    print(f, 'rows changed', len(n), '| still not the base game\'s:', [k for k in B.rows if k and k in C.rows and (f == 'Job.bin' or not (B.get(k, 3) or 0) & 1) and any(B.get(k, i) != C.get(k, i) for i in rg)])
