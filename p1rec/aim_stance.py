"""Aim (瞄准) stance, 2026-12-13 (owner: "aim also does not keep the bow draw stance").
AnimSet.bin: column GambitLoop (empty on every W4 row, read 2026-12-13) = the drawn-bow loop of animtool/aim_draw.py on the
generic bow rows AB_(999|998|700)(M|F)(A|C)_W4 (the same generic families channel_stance.py fills; the loader fills a
unit's empty slots from its set list). Foot rows -> AB_999xA_W4_DrawLoop, mounted (C) rows -> AB_999xC_W4_DrawLoop.
stance_idle_code.py / closeup_stance_code.py return GambitLoop for SID_[e]FW_狙い[効果].
Backup bak_aimstance/ (first run). In place and idempotent; diff against the backup: only GambitLoop, only these rows."""
import sys, os, re, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_aimstance/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'AnimSet.bin'): shutil.copy(G + 'AnimSet.bin', BK + 'AnimSet.bin')
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; j = af.index('GambitLoop')
ROWS = [r for r in AS.rows if re.fullmatch(r'AB_(999|998|700)([MF])([AC])_W4', r)]
B = SK(BK + 'AnimSet.bin')
for r in ROWS:
    assert B.get(r, j) in (None, ''), (r, B.get(r, j))
    m = re.fullmatch(r'AB_\d+([MF])([AC])_W4', r); c = 'AB_999%s%s_W4_DrawLoop' % (m.group(1), m.group(2))
    assert os.path.exists(R + 'Animation/AB/%s/W4/%s.bfres.zst' % (c[3:8], c)), c
    if AS.get(r, j) != c: AS.sptr(r, j, c)
AS.save(G + 'AnimSet.bin')
N = SK(G + 'AnimSet.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
diff = [k for k in N.rows if row(N, k) != row(B, k)]
assert set(diff) <= set(ROWS) and list(N.rows) == list(B.rows), diff
assert all(N.get(k, i) == B.get(k, i) for k in diff for i in range(len(N.F)) if i != j)
print('AnimSet rows changed (GambitLoop only):', len(diff), diff)
