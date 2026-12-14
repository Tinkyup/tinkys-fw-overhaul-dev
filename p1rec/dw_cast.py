"""Dual Wield (双持) magic strike plays a spell cast, 2026-12-14 (owner: "Currently using dual wield enables unit to hit an enemy up to 4
times, but all using ONE equipped weapon or magic. I want the unit to be able to equip both, or when the unit attacks with a weapon,
make them follow up with the last used magic").
Measured in Eden (log build, Kai with a lance after 双持): the battle scene asks only for Attack1 / Attack2 / Attack3 / AttackR clips
(0x1097FC0 from ActionAttack 0x107ECC0, hash in the strike data +0x40); a tome only looks like a cast because the tome (W6) sets
have no Attack* clip and the resolver 0x10902C0 falls back to AttackM1. A weapon set has Attack*, so the tome strike that DWD makes
played the weapon swing.
duel_code.py DWC changes the hash of the Dual Wield magic strike to AttackM2. AttackM2 is requested by no game code (only the resolver
0x10902C0 names it, as a fallback target; checked by searching main.mem for its hash 0x23F6E9ED), and on the weapon rows below it is
empty or 'null'. This script fills AnimSet.bin AttackM2 on those rows with the same body's tome cast (W6 AttackM1), so the unit casts
with its weapon still in hand:
  AB_999/998 MA|FA -> AB_999MA|FA_W6_AttackM1, AB_999 MG|FG -> AB_999MG|FG_W6_AttackM1, AB_999/998/384 MC|FC -> AB_999MC|FC_W6_AttackM1
  (the sets Caladrius and High Savant use, as dw_stance.py; weapon rows W0..W5). Clip files checked on the PC (base romfs
  Animation/AB/<set>/W6/): all 6 exist. 384MC / FC has no AttackM1 of its own, so the 999 horse cast is used.
Backup bak_dwcast/ (first run). In place and idempotent."""
import sys, os, re, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_dwcast/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'AnimSet.bin'): shutil.copy(G + 'AnimSet.bin', BK + 'AnimSet.bin')
def clip(r):
    m = re.fullmatch(r'AB_(999|998|384)([MF])([AGC])_W[0-5]', r)
    if not m: return None
    s, g, b = m.groups()
    if b == 'A' and s in ('999', '998'): return 'AB_999%sA_W6_AttackM1' % g
    if b == 'G' and s == '999': return 'AB_999%sG_W6_AttackM1' % g
    if b == 'C': return 'AB_999%sC_W6_AttackM1' % g
    return None
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; j = af.index('AttackM2'); m1 = af.index('AttackM1')
B = SK(BK + 'AnimSet.bin')
ROWS = [r for r in AS.rows if clip(r)]
for src in ('AB_999MA_W6', 'AB_999FA_W6', 'AB_999MG_W6', 'AB_999FG_W6', 'AB_999MC_W6', 'AB_999FC_W6'):
    assert src in AS.rows and AS.get(src, m1) == '&', src      # '&' = the row's own <row>_AttackM1 clip
for r in ROWS:
    assert B.get(r, j) in (None, '', 'null'), (r, B.get(r, j))   # only empty slots are taken
    if AS.get(r, j) != clip(r): AS.sptr(r, j, clip(r))
AS.save(G + 'AnimSet.bin')
N = SK(G + 'AnimSet.bin')
diff = [k for k in N.rows if any(N.get(k, i) != B.get(k, i) for i in range(len(N.F)))]
assert set(diff) <= set(ROWS) and list(N.rows) == list(B.rows), diff
assert all(N.get(k, i) == B.get(k, i) for k in N.rows for i in range(len(N.F)) if i != j)
print('AnimSet rows changed (AttackM2 only):', len(diff), diff)
