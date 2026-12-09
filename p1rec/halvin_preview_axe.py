"""Owner 2026-12-09: "make her battlemaster class model preview hold a short axe instead. (and her eternal holds a sagaris)".
The class-change / exam preview shows the class's Job.bin CC表示武器: IID_銀の斧 for both Battlemaster and The Eternal (field +0x208,
resolved by the Job row builder 0x677F8C through 0x676760 like CC必要アイテム). That field is per class, so changing it would change every
unit's preview. Instead, new last rows in both AssetTable copies, copies of the game's weapon rows, with Halvin's asset tag added:
  [AID_ハルヴィン, AID_銀の斧, JID_バトルマスター]   -> copy of row [AID_ショートアクス] (右手 W3_006, 魔法 WP_HandAxe, Metal2)
  [AID_ハルヴィン, AID_銀の斧, JID_ジ・エターナル] -> copy of row [AID_サガリス]     (右手 W3_007, 魔法 WP_HandAxe, Metal2)
Owner 2026-12-09 follow-up: "make her brigand and warrior hold a hand axe":
  [AID_ハルヴィン, AID_鉄の斧, JID_ブリガンド] (Brigand's preview weapon is IID_鉄の斧) and [AID_ハルヴィン, AID_銀の斧, JID_ウォーリアー] -> copy of [AID_手斧] (W3_005)
Juggler (halvin_juggler.py) keeps her from equipping a Silver or Iron Axe, so for her these rows only meet the preview's axe. Units without
Juggler (her story / enemy copies) would also show the short axe / sagaris if they equip a Silver Axe in those classes.
Backup bak_prevaxe/; idempotent; diff against the backup: only the new rows added."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_prevaxe/'; os.makedirs(BK, exist_ok=True)
F = {'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin', 'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
NEW = [([['AID_ハルヴィン', 'AID_銀の斧', 'JID_バトルマスター']], 'AID_ショートアクス'), ([['AID_ハルヴィン', 'AID_銀の斧', 'JID_ジ・エターナル']], 'AID_サガリス'),
       ([['AID_ハルヴィン', 'AID_鉄の斧', 'JID_ブリガンド']], 'AID_手斧'), ([['AID_ハルヴィン', 'AID_銀の斧', 'JID_ウォーリアー']], 'AID_手斧')]
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k, P in F.items():
    if not os.path.exists(BK + k): shutil.copy(P, BK + k)
    added = 0
    for cond, src in NEW:
        T = SK(P); R = rows(T); rs = T.t['rs']; m = T.i['count']
        if any(x[0] == cond for x in R): continue
        tm = [r for r in range(len(R)) if R[r][0] == [[src]]]; assert len(tm) == 1, (src, tm); tm = tm[0]
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, cond); U.save(P); added += 1
    X, Z = rows(SK(BK + k)), rows(SK(P)); assert Z[:len(X)] == X and len(Z) == len(X) + len(NEW), (len(X), len(Z))
    for z, (cond, src) in zip(Z[len(X):], NEW): assert z[0] == cond and z[1:] == next(x for x in X if x[0] == [[src]])[1:]
    print(k, 'rows added now', added, '| new rows', [[v for v in z if v not in (0, None, [], '', 0.0)] for z in Z[len(X):]])
