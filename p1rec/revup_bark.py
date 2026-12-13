"""Rev Up (蓄势, SID_FW_疾走): the mount rears up on the map, 2026-12-13 (owner: "Effects and a unique mount animation").
Before: BMAPモーション (Skill field 148) 'Charge' = the rider's charge-up clip; its horse part barely moves (hip pitch <= 5 deg,
measured with animtool/fk.py on AB_999RC_W2_Charge).
Now 148 = 'Bark', an AnimSet column (field 148 takes column names: vanilla values include Charge, Thanks, Dance, DamageN,
AttackM1, BmapArtsS). Vanilla fills Bark only on the unarmed mounted sets (AB_999MC_W0 -> AB_266MC_W0&, AB_999MG_W0 ->
AB_270MG_W0&), so on the armed rows of the Rev Up classes' sets it is free:
  - Horse sets AB_998MC_W1..W7 / AB_998FC_W1..W7 (The Cavalier, Bardinger, Orichaldia; AssetTable lists them with the class
    sets 426 / 354 / 392, whose Bark stays empty) -> the same row's victory rear-up AB_999(M|F)C_W<n>_WinPStart (W7 -> W6).
    Measured: the horse body (AB_999RC_W1 / W2_WinPStart, Jnt_C_Hip) pitches up 47 deg around frame 40; the rider keeps the
    weapon of that row. The horse's own AB_266RC_W0_Bark only tosses the head (hip 0 deg), so it is not used.
  - Ornius sets AB_999MG_W1..W7 / AB_999FG_W1..W7 (Armored Ornius Rider) -> AB_270MG_W0_Bark, the Ornius call that vanilla
    already plays for both men and women (hip up to 28 deg, head 60 deg). No Ornius clip rears like the horse.
  - W0 rows keep vanilla (the unarmed sets list AB_999MC_W0 / AB_999MG_W0, which have Bark).
All 10 WinPStart files and AB_270MG_W0_Bark were checked on the PC (base romfs). Only empty Bark slots are taken.
Backups bak_revupbark/ (first run). In place and idempotent; diff: AnimSet only Bark, Skill only SID_FW_疾走 field 148."""
import sys, os, re, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_revupbark/'
os.makedirs(BK, exist_ok=True)
for n in ('AnimSet.bin', 'Skill.bin'):
    if not os.path.exists(BK + n): shutil.copy(G + n, BK + n)
def CLIP(r):                       # r = AB_998MC_W2 / AB_999FG_W3 ...
    g, body, w = r[6], r[7], int(r[-1])
    if body == 'G': return 'AB_270MG_W0_Bark'
    return 'AB_999%sC_W%d_WinPStart' % (g, 6 if w == 7 else w)
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; j = af.index('Bark')
B = SK(BK + 'AnimSet.bin')
ROWS = [r for r in AS.rows if r and re.fullmatch(r'AB_(998[MF]C|999[MF]G)_W[1-7]', r) and B.get(r, j) in (None, '', 'null')]
for r in ROWS:
    c = CLIP(r)
    if AS.get(r, j) != c: AS.sptr(r, j, c)
AS.save(G + 'AnimSet.bin')
N = SK(G + 'AnimSet.bin'); row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
diff = [k for k in N.rows if row(N, k) != row(B, k)]   # only Bark changed since the backup
assert set(diff) == set(ROWS) and len(N.rows) == len(B.rows), diff
for k in diff: assert [i for i in range(len(N.F)) if N.get(k, i) != B.get(k, i)] == [j], k
S = SK(G + 'Skill.bin'); assert [f[0] for f in S.F][148] == 'BMAPモーション'
assert S.get('SID_FW_疾走', 148) in ('Charge', 'Bark')
if S.get('SID_FW_疾走', 148) != 'Bark': S.sptr('SID_FW_疾走', 148, 'Bark')
S.save(G + 'Skill.bin')
SB = SK(BK + 'Skill.bin'); SN = SK(G + 'Skill.bin')
sd = [(k, i) for k in SN.rows for i in range(len(SN.F)) if SN.get(k, i) != SB.get(k, i)]
assert sd == [('SID_FW_疾走', 148)], sd
print('AnimSet Bark rows:', len(diff), diff); print('Skill:', sd)
