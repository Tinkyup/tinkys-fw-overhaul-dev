"""Owner 2026-12-27, card "Only cap Evasion": your units' Evasion triggers at a flat 20 %, Evasion+ at a flat 30 % (were Lck / 2 % and Lck %, so
at Lck 100 and more Evasion+ gave its Avo+100 in every battle). Replaces the Lck rates set by the older skill scripts; an enemy's 10 % (avo_tuning.py)
stays. All four rows take the game's own help text, which shows the number of the row (the Chinese one named Lck for the enemies' 10 % too).
usage: evasion_rate.py [romfs folder] [--backup folder]. Edits every GameData/Skill*.bin that has the rows. Idempotent."""
import sys, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / p) for p in ('', 'gd', 'work33', 'work72')]
from sk import SK
args = sys.argv[1:]; backup = root / 'p1rec/bak_evasionrate'
if '--backup' in args: i = args.index('--backup'); backup = Path(args[i + 1]); del args[i:i + 2]
romfs = Path(args[0]) if args else root / 'out143/04007EF01F8AE000/Mods/romfs'
HELP = 'MSID_H_BarelyAvoid'
RATE = {'SID_咄嗟の回避': 20, 'SID_咄嗟の回避＋': 30, 'SID_FW_敵_咄嗟の回避': 10, 'SID_[e]FW_敵_咄嗟の回避': 10}
NAMES = {2: 'ヘルプ', 3: '引数0', 23: '引数１', 24: '比較', 25: '引数２', 62: '回避'}
found = set()
for f in sorted((romfs / 'GameData').glob('Skill*.bin')):
    S = SK(str(f)); assert all(S.F[j][0] == n for j, n in NAMES.items()), f
    rows = [k for k in RATE if k in S.rows]
    if not rows: continue
    backup.mkdir(parents=True, exist_ok=True)
    if not (backup / f.name).exists(): shutil.copy2(f, backup / f.name)
    for k in rows:
        found.add(k); assert S.get(k, 24) == 5 and S.get(k, 62) == 100, k
        # 1016 = a roll of 0 to 99, 1017 = a roll of 0 to 199 (for "stat / 2")
        want = {2: HELP, 3: [str(RATE[k]), '+100'], 23: 1016, 25: RATE[k]}
        if S.get(k, 2) != want[2]: S.sptr(k, 2, want[2])
        if S.get(k, 3) != want[3]: S.strs(k, 3, want[3])
        for j in (23, 25):
            if S.get(k, j) != want[j]: S.num(k, j, want[j])
    if S.log: S.save(str(f))
    A, B = SK(str(backup / f.name)), SK(str(f)); assert list(A.rows) == list(B.rows)
    for k in B.rows:
        for j in range(len(B.F)):
            if k and A.get(k, j) != B.get(k, j):
                assert k in RATE and j in (2, 3, 23, 25), (k, j)
                print(f.name, k, B.F[j][0], A.get(k, j), '->', B.get(k, j))
assert found == set(RATE), found
