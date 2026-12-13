"""Dual Wield (双持) stance, 2026-12-13 (owner: "the stance is the magic idle with one hand holding the weapon").
stance_idle_code.py (DWCLIP = 'ProvokeLoop') makes the map idle chooser 0x81F560 return the ProvokeLoop hash for a unit with
SID_[e]FW_双持[効果]; closeup_stance_code.py does the same for the R3 close-up. As with Channel's StrokeLoop (channel_stance.py),
0x10AB560 plays it only when the unit's AnimSet slot for that column holds a clip, so units whose sets are not filled keep their idle.
AnimSet.bin column ProvokeLoop (vanilla: used only by the monster set AB_273zFE_W0; empty or 'null' on every human set) = the tome
(W6, item 種類 5) idle of the same body set, on every weapon row of the sets Caladrius and High Savant use (AssetTable: Caladrius
AB_999MG / AB_999FG on the Ornius, AB_999MA / AB_999FA on foot; High Savant AB_998MC + AB_384MC / FC on the horse, AB_998MA / FA on
foot), so the unit keeps its own weapon in hand while playing the tome idle:
  AB_999MA_W* / AB_998MA_W* -> AB_999MA_W6_IdleLoop (F likewise), AB_999MG_W* -> AB_999MG_W6_IdleLoop (F likewise),
  AB_998MC_W* -> AB_999MC_W6_IdleLoop (F likewise; AB_998MC_W6's own IdleLoop is 'AB_999MC_W6&'), AB_384MC_W* -> AB_384MC_W6_IdleLoop.
Clip files checked on the PC (base romfs Animation/AB/<set>/W6/<clip>.bfres.zst): all 8 exist.
Backup bak_dwstance/ (first run). In place and idempotent."""
import sys, os, re, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_dwstance/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'AnimSet.bin'): shutil.copy(G + 'AnimSet.bin', BK + 'AnimSet.bin')
def clip(r):
    m = re.fullmatch(r'AB_(999|998|384)([MF])([AGC])_W[0-7]', r)
    if not m: return None
    s, g, b = m.groups()
    if b == 'A' and s in ('999', '998'): return 'AB_999%sA_W6_IdleLoop' % g
    if b == 'G' and s == '999': return 'AB_999%sG_W6_IdleLoop' % g
    if b == 'C' and s == '998': return 'AB_999%sC_W6_IdleLoop' % g
    if b == 'C' and s == '384': return 'AB_384%sC_W6_IdleLoop' % g
    return None
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; j = af.index('ProvokeLoop'); idl = af.index('IdleLoop')
B = SK(BK + 'AnimSet.bin')
ROWS = [r for r in AS.rows if clip(r)]
# the W6 rows that the clips come from exist and have their own IdleLoop
for src in ('AB_999MA_W6', 'AB_999FA_W6', 'AB_999MG_W6', 'AB_999FG_W6', 'AB_998MC_W6', 'AB_998FC_W6', 'AB_384MC_W6', 'AB_384FC_W6'):
    assert src in AS.rows and AS.get(src, idl), src
for r in ROWS:
    assert B.get(r, j) in (None, '', 'null'), (r, B.get(r, j))   # only empty slots are taken
    if AS.get(r, j) != clip(r): AS.sptr(r, j, clip(r))
AS.save(G + 'AnimSet.bin')
N = SK(G + 'AnimSet.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
# column-scoped (revup_bark.py changes the Bark column after this script)
diff = [k for k in N.rows if N.get(k, j) != B.get(k, j)]
assert set(diff) <= set(ROWS) and len(N.rows) == len(B.rows) and list(N.rows) == list(B.rows), diff
print('AnimSet rows changed (ProvokeLoop only):', len(diff), diff)
