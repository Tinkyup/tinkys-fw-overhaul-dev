"""AssetTable rows for the Blender-pass outfit copies of capework/clothfix.py (owner 2026-12-09: all units in their current class and
paired classes). For each copy in blendwork/fixes.json, one new last row per class in both AssetTable copies:
  [AID_<unit>, デフォルト衣装, JID_<class>] -> 体モデル <copy>
as mount_variant_rows.py (make_exclude.py adds '3部' in the no-outfits table, pack_switch turns it into FWT3). Classes that already wear a
mount copy are left out (buildfix.py). Backup bak_clothfix/; idempotent. Run after mount_variant_rows.py."""
import sys, os, shutil, json
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_clothfix/'; os.makedirs(BK, exist_ok=True)
F = {'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin', 'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
NEW = [([['AID_' + f['unit'], 'デフォルト衣装', j]], f['new']) for f in json.load(open('/home/claude/blendwork/fixes.json')) for j in f['jids']]
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k, P in F.items():
    if not os.path.exists(BK + k): shutil.copy(P, BK + k)
    added = 0
    for cond, body in NEW:
        T = SK(P); R = rows(T); names = [f[0].replace('\n', ' ') for f in T.F]; bm = names.index('体モデル'); rs = T.t['rs']; m = T.i['count']
        if any(x[0] == cond and x[bm] == body for x in R): continue   # a game row with the same condition but no body (Bendits: accessory only) does not count
        tm = next(r for r in range(len(R)) if R[r][0] and R[r][bm] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(R[r]) if j not in (0, bm)))
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, cond); U.sptr('x', bm, body); U.save(P); added += 1
    X, Z = rows(SK(BK + k)), rows(SK(P)); dif = [r for r in range(len(X)) if Z[r] != X[r]]
    assert dif in ([], [2176, 2190]) and len(Z) == len(X) + len(NEW), (len(X), len(Z), dif)
    print(k, 'rows added now', added, 'total new', len(Z) - len(X))
    for z in Z[len(X):]: print('  ', [v for v in z if v not in (0, None, [], '', 0.0)])
