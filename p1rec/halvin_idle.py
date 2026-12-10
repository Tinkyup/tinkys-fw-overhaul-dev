"""Halvin as a Battlemaster with an axe: Brigand idle (owner 2026-12-10: "halvin hand axe still clipping. are you able to try a different pose for battlemaster?").
Scored in the cloth model (blendwork/halidle.py) on her shipped Battlemaster body CD_054r, 8 IdleLoop + 4 IdleDLoop frames, axe axis vs each cloth group:
crossings bare / 3 cm tube: Battlemaster AB_378FA 68 / 233 (sleeve flaps Hr_ Ir_, skirt Er_), Brigand AB_314FA 0 / 0 (cloth inside the body 0.6 %);
the other female axe idles 414FA 0 / 18, 342FA 0 / 10, 021FA 16 / 56, 999FA 24 / 84, 103FA 54 / 97, 344FA 98 / 240.
AnimSet.bin: new row AB_990FA_W3, clone of AB_992FC_W2 (idle slots only), the four idle slots = 'AB_314FA_W3&'. Attacks / critical stay the Battlemaster's.
AssetTable.bin (both copies): new last row [AID_ハルヴィン, JID_バトルマスター, 斧] -> AB_990FA_W3 (every outfit; not The Eternal).
All 4 idle slots = the Brigand's (the juggling loop, p1rec/halvin_juggle_idle.py, was dropped on 2026-12-10; don't run it). Run after gilchris_idle.py. Backups bak_halidle/; idempotent; diffs against the backups."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/animtool']
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_halidle/'; os.makedirs(BK, exist_ok=True)
F = {'AnimSet.bin': D + 'Mods/romfs/GameData/AnimSet.bin', 'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin',
     'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
for k, p in F.items():
    if not os.path.exists(BK + k): shutil.copy(p, BK + k)
NEW, SRC = 'AB_990FA_W3', 'AB_314FA_W3'; IDLE = ('IdleStart', 'IdleLoop', 'IdleDStart', 'IdleDLoop')
A = SK(F['AnimSet.bin']); n = [f[0] for f in A.F]; assert all(A.get(SRC, n.index(s)) == '&' for s in IDLE)
if NEW not in A.rows:
    A.clone('AB_992FC_W2', NEW)
    for s in IDLE: A.sptr(NEW, n.index(s), SRC + '&')
    A.sptr(NEW, n.index('兵種名'), 'バトルマスター女斧_ハルヴィン'); A.save(F['AnimSet.bin'])
A = SK(F['AnimSet.bin'])
if A.get(NEW, n.index('IdleLoop')) != SRC + '&':   # 2026-12-10: the juggling loop was dropped (owner: "just give up on the juggling ... just give it brigand idle")
    A.sptr(NEW, n.index('IdleLoop'), SRC + '&'); A.save(F['AnimSet.bin'])
A, B = SK(F['AnimSet.bin']), SK(BK + 'AnimSet.bin'); assert list(A.rows) == list(B.rows) + [NEW] and all(A.get(k, j) == B.get(k, j) for k in B.rows for j in range(len(n)))
print(NEW, {n[j]: A.get(NEW, j) for j in range(len(n)) if A.get(NEW, j) not in (None, '', 0, [], 0.0)})
COND = [['AID_ハルヴィン', 'JID_バトルマスター', '斧']]
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k in ('AssetTable.bin', 'AssetTable_timeskip.bin'):
    P = F[k]; T = SK(P); R = rows(T); an = [f[0].replace('\n', ' ') for f in T.F].index('アニメ'); rs = T.t['rs']; m = T.i['count']
    if not any(x[0] == COND for x in R):
        tm = next(r for r in range(2853) if R[r][0] and R[r][an] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(R[r]) if j not in (0, an)))
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, COND); U.strs('x', an, [NEW]); U.save(P)
    X, Z = rows(SK(BK + k)), rows(SK(P)); assert Z[:len(X)] == X and len(Z) == len(X) + 1; print(k, 'new row', len(X), [v for v in Z[-1] if v not in (0, None, [], '', 0.0)])
