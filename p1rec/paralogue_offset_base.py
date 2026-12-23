"""Owner 2026-12-23 ("Fix both" on the enemy level audit): the paralogue enemies (maps SCXX_00-SCXX_08) lose the leftover +10.

The mod made these persons relative to the army on purpose (base game: 固定成長, one fixed level), but every one of them got
相対成長 = (base game's fixed level - the map's recommended level, BattleField 絶対) + 10. enemy_offset_base.py (2026-12-07)
took the blanket +10 off the persons the base game itself has relative and left the fixed ones out. Now 相対成長 = base game's
fixed level - recommended level, so the gap to the army is the base game's gap to its recommended level.
Only rows with exactly that +10 are touched. Not matched, so kept: the guests the mod keeps at a fixed level, the
civilians of SCXX_07 (already without the +10) and Orhel (relative in the base game).
argv: [romfs folder] [--backup folder] (default: the repo's Mods/romfs and p1rec/bak_paralogue10). Backup Person.bin and
rows.json there; idempotent; diffed against the backup, which must be the file this script last changed."""
import sys, os, shutil, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ('', 'work72', 'gd', 'work33'): sys.path.insert(0, os.path.join(ROOT, p))
from sk import SK
ap = argparse.ArgumentParser(); ap.add_argument('romfs', nargs='?', default=ROOT + '/out143/04007EF01F8AE000/Mods/romfs')
ap.add_argument('--backup', default=HERE + '/bak_paralogue10'); arg = ap.parse_args()
F = arg.romfs + '/GameData/Person.bin'; BK = arg.backup + '/Person.bin'; os.makedirs(arg.backup, exist_ok=True)
if not os.path.exists(BK): shutil.copy(F, BK)
P, A = SK(F), SK(BK); V = SK(ROOT + '/gd/x/GameData/Person.bin'); B = SK(ROOT + '/gd/x/GameData/BattleField.bin')
col = lambda T, n: [f[0] for f in T.F].index(n)
jr, jf, rec = col(P, '相対成長'), col(P, '固定成長'), col(B, '絶対'); assert (jf, jr) == (col(V, '固定成長'), col(V, '相対成長'))
want = {}
for k in A.rows:
    if not k or not k.startswith('PID_SCXX_') or k not in V.rows: continue
    fixed, gap = V.get(k, jf), V.get(k, jf) - B.get(k[4:11], rec)
    if fixed and A.get(k, jf) == 0 and A.get(k, jr) == gap + 10: want[k] = gap
assert len(want) == 85, len(want)
for k, v in want.items():
    assert P.get(k, jr) in (v, v + 10), (k, P.get(k, jr))
    if P.get(k, jr) != v: P.num(k, jr, v)
if P.log: P.save(F)
P = SK(F); assert list(A.rows) == list(P.rows); d = {}
for k in P.rows:
    for n in range(len(P.F)):
        a, b = A.get(k, n), P.get(k, n)
        if a != b: assert n == jr and b == want[k] == a - 10, (k, P.F[n][0], a, b); d[k] = [a, b]
assert d.keys() == want.keys()
json.dump(d, open(arg.backup + '/rows.json', 'w'), ensure_ascii=False, indent=0)
print('rows changed vs backup', len(d))
