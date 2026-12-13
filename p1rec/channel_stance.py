"""Channel (凝神) stance, 2026-12-13 (owner: "I don't want guard stance, I want a different stance that is fitting";
picked "Trace the close-up code"). A unit with the Channel status stands in a slow Tai Chi loop on the map and in the
R3 close-up, instead of the guard stance.
How it plays (traced and logged in Eden, see CHANGES.md 2026-12-13):
  stance_idle_code.py (CHCLIP = 'StrokeLoop') makes the map idle chooser 0x81F560 return the StrokeLoop hash for the
  Channel status; 0x10AB560 accepts it only when the unit's AnimSet slot for that column holds a loaded clip, then
  ctrl+0x70 = StrokeLoop and 0x1097FC0 plays it. closeup_stance_code.py turns the close-up idle (0xD31BD0) into the
  same hash. The column StrokeLoop is used in vanilla only by the mounted W0 sets (AB_999MC_W0 ...); on-foot sets
  leave it empty, so it is a free slot.
AnimSet.bin: column StrokeLoop = the full clip name on every generic on-foot row AB_(999|998|700)(M|F)A_W0..W7 and
AB_999w(M|F)A_W1 (the loader fills a unit's empty slots from its set list; the logging run showed the generic women's
base set has to hold it, a W6-only edit left the slot empty). Female rows -> AB_999FA_W0_ChanLoop, male rows ->
AB_999MA_W0_ChanLoop (animtool/chan_taichi.py: AE_999x_TaiChiLoop rebaked on the AB idle file, seam cross-faded).
Mounted / flier / other body types keep their sets (their skeletons differ; mounts use StrokeLoop themselves).
Backup bak_channelstance/ (first run). In place and idempotent."""
import sys, os, re, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_channelstance/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'AnimSet.bin'): shutil.copy(G + 'AnimSet.bin', BK + 'AnimSet.bin')
CLIP = {'F': 'AB_999FA_W0_ChanLoop', 'M': 'AB_999MA_W0_ChanLoop'}
for c in CLIP.values():
    assert os.path.exists(R + 'Animation/AB/%s/W0/%s.bfres.zst' % (c[3:8], c)), c
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; j = af.index('StrokeLoop')
ROWS = [r for r in AS.rows if re.fullmatch(r'AB_(999|998|700)([MF])A_W[0-7]|AB_999w([MF])A_W1', r)]
B = SK(BK + 'AnimSet.bin')
for r in ROWS:
    assert B.get(r, j) in (None, ''), (r, B.get(r, j))   # only empty slots are taken
    c = CLIP[re.search(r'([MF])A_W', r).group(1)]
    if AS.get(r, j) != c: AS.sptr(r, j, c)
AS.save(G + 'AnimSet.bin')
N = SK(G + 'AnimSet.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
# column-scoped (later scripts change other AnimSet columns: dw_stance.py ProvokeLoop, revup_bark.py Bark)
diff = [k for k in N.rows if N.get(k, j) != B.get(k, j)]
assert set(diff) <= set(ROWS) and len(N.rows) == len(B.rows) and list(N.rows) == list(B.rows), diff
print('AnimSet rows changed (StrokeLoop only):', len(diff), diff)
