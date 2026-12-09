"""AssetTable rows for the mount-only outfit copies of capework/mount_variant.py (owner 2026-12-09, Lysander on the Great Knight,
Fianna's ribbons on Badhbh Cath). Two new last rows in both AssetTable copies (like gilchris_idle.py):
  [AID_フィアナ, デフォルト衣装, JID_バイヴ・カハ] -> 体モデル CD_037q
  [AID_ライサンダー, デフォルト衣装, JID_グレートナイト] -> 体モデル CD_045q
No Part token here (FWT3 is not allowed in the source tables): make_exclude.py adds '3部' to these two rows in the no-outfits table and
pack_switch_outfit_data.py turns the pair into FWT3, the key under which the Part 3 looks are worn. デフォルト衣装 = own outfit, not the
class outfit. JID_グレートナイト is the mounted class only (dismounted is JID_グレートナイト下馬). Backup bak_mountvariant/; idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_mountvariant/'; os.makedirs(BK, exist_ok=True)
F = {'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin', 'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
NEW = [([['AID_フィアナ', 'デフォルト衣装', 'JID_バイヴ・カハ']], 'CD_037q'), ([['AID_ライサンダー', 'デフォルト衣装', 'JID_グレートナイト']], 'CD_045q'),
       ([['AID_ウルタンド', 'デフォルト衣装', 'JID_ホーリーランサー']], 'CD_027q'),   # Ultand as Sentinel (2026-12-09)
       ([['AID_カイ', 'デフォルト衣装', 'JID_飛駝兵'], ['AID_カイ', 'デフォルト衣装', 'JID_騎甲駝兵'], ['AID_カイ', 'デフォルト衣装', 'JID_カラドリオス']], 'CD_017q')]   # Cai on the Ornius classes and Caladrius (2026-12-09)
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k, P in F.items():
    if not os.path.exists(BK + k): shutil.copy(P, BK + k)
    for cond, body in NEW:
        T = SK(P); R = rows(T); names = [f[0].replace('\n', ' ') for f in T.F]; bm = names.index('体モデル'); rs = T.t['rs']; m = T.i['count']
        old = [r for r in range(len(R)) if R[r][bm] == body and R[r][0] != cond]   # an earlier version of this row (fewer conditions): update in place
        if old:
            U = SK(P); U.rows = {'x': U.i['rows'] + rs * old[0]}; U.log = []; U.nested('x', 0, cond); U.save(P); continue
        if any(x[0] == cond for x in R): continue
        tm = next(r for r in range(len(R)) if R[r][0] and R[r][bm] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(R[r]) if j not in (0, bm)))
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, cond); U.sptr('x', bm, body); U.save(P)
    X, Z = rows(SK(BK + k)), rows(SK(P)); dif = [r for r in range(len(X)) if Z[r] != X[r]]
    assert dif in ([], [2176, 2190]) and len(Z) == len(X) + len(NEW), (len(X), len(Z), dif)   # 2176 / 2190: Jurah / Smyrnos colours, colour_swap14.py (run later)
    for z in Z[len(X):]: print(k, 'new row', [v for v in z if v not in (0, None, [], '', 0.0)])
