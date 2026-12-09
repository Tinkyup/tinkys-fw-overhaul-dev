"""Build the 'exclude' pack (no timeskip outfits in Part 1, no same-outfit-in-every-class lock)
from the 'include' pack. Usage: python3 make_exclude.py <include_dir> <out_dir>
- drops the "Timeskip looks in Part 1" folder
- AssetTable.bin = vanilla + every row edit the include pack made on top of the original timeskip file
  (only rows the timeskip file left vanilla; asserts otherwise) + appended rows
- Person.bin 前期/後期デフォルト兵種 back to vanilla (Fortuna: Unemployed + The Apsaras)
"""
import sys, glob, shutil, os, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
from transplant import Merger
from isfile import IsFile
from isschema import Schema

VAN = '/home/claude/gd/x/GameData/'
TSO = glob.glob('/home/claude/ts_orig/**/AssetTable.bin', recursive=True)[0]
inc, out = sys.argv[1], sys.argv[2]
if os.path.exists(out): shutil.rmtree(out)
shutil.copytree(inc, out)
shutil.rmtree(os.path.join(out, 'Timeskip looks in Part 1'), ignore_errors=True)
G = os.path.join(out, 'Mods/romfs/GameData/')

rw = lambda Q, r: [cell(Q.K, Q.i['rows'] + Q.t['rs'] * r, f) for f in Q.F]
V = SK(VAN + 'AssetTable.bin'); O = SK(TSO); M = SK(G + 'AssetTable.bin')
nV = V.i['count']; rs = V.t['rs']
# no-outfits pack: Maria (104) and Castor (CD_110) keep their own Part 1/2 looks; Part 3 rows are appended below
NO_OUTFIT_VANILLA = {2223, 2224, 2226, 2241, 2242, 2244, 3723, 5550, 5635, 5889}
# rows the include pack inserted inside the vanilla range (lyrah_newpid.py: AID_FW_ライラー copies of 2210-2213 at
# 2218-2221); every include row after them sits 4 further down than its vanilla / timeskip row
# (2026-12-06: first alternative starting with AID_FW_ライラー; lyrah_dragon_data.py added [AID_FW_ライラー, JID_FW_ライラー竜] as a
# later alternative of the game's Lyrah dragon look row 2222, which is an edited row, not an inserted one)
INS = [r for r in range(M.i['count']) if (rw(M, r)[0] or [[None]])[0][0] == 'AID_FW_ライラー']
assert INS == list(range(2218, 2222)), INS
mv = lambda m: m - sum(1 for x in INS if x < m)          # include row -> vanilla / timeskip row
vm = lambda v: v + (len(INS) if v >= INS[0] else 0)      # vanilla row -> include row (P3 below uses vanilla numbers)
nM_v = nV + len(INS)                                      # include rows covering the vanilla range
edited = [m for m in range(nM_v) if m not in INS and rw(M, m) != rw(O, mv(m)) and mv(m) not in NO_OUTFIT_VANILLA]
for m in edited: assert rw(O, mv(m)) == rw(V, mv(m)), ('timeskip row also edited', m, mv(m))
D = IsFile(open(VAN + 'AssetTable.bin', 'rb').read()); sd = Schema(D); di = sd.inst[0]
mg = Merger(D, M.K)
for m in edited: mg.copy_bytes(M.i['rows'] + rs * m, di['rows'] + rs * mv(m), rs)
mg.insert_rows(di['name'], None, [M.i['rows'] + rs * m for m in INS], rs, at_index=INS[0])
extra = list(range(nM_v, M.i['count']))
# cape-off-when-mounted rows (cape_mounted.py) are built for the include pack's looks; the no-outfits table gets its own below
cape = [r for r in extra if rw(M, r)[0] and len(rw(M, r)[0]) == 1 and 'SID_乗り降り' in rw(M, r)[0][0] and 'デフォルト衣装' in rw(M, r)[0][0]]
assert cape == extra[len(extra) - len(cape):], 'cape rows must be the last rows'
extra = extra[:len(extra) - len(cape)]
if extra: mg.insert_rows(di['name'], None, [M.i['rows'] + rs * r for r in extra], rs)
# Part 3 (post-timeskip) looks, like the game's own '3部' rows for Cai and co.: copies of the include pack's rows
# with '3部' added to every condition. Maria's need her marker skill so the enemy underworld general keeps 104.
MK = 'SID_[e]FW_mk_MariaLook'
P3 = [(2223, [['AID_マーナ', '3部', MK]]),                                   # 105 head, hair, face, accessory
      (2224, [['AID_マーナ', '3部', MK, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')]),   # CD_105 body
      (2241, [['AID_カストール', '3部', x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')]),   # armour CD_348a
      (2242, [['AID_カストール', '3部', 'AID_カストール腰の武器なし']])]
mg.insert_rows(di['name'], None, [M.i['rows'] + rs * vm(r) for r, _ in P3], rs)
sc_ = Schema(D); cpos = sc_.types[sc_.inst[0]['type']]['fields'][0][3]
n_now = Schema(D).inst[0]['count']
for k, (r, conds) in enumerate(P3):
    o = Schema(D).inst[0]['rows'] + rs * (n_now - len(P3) + k); a = o + cpos
    outer = D.append(bytes(16 * len(conds)))
    for m, cl in enumerate(conds):
        inner = D.append(bytes(8 * len(cl)))
        for q, t in enumerate(cl): D.set_ptr(inner + 8 * q, ('s', t))
        struct.pack_into('<HH', D.data, outer + 16 * m, len(cl), 8); D.set_ptr(outer + 16 * m + 8, ('d', inner))
    struct.pack_into('<HH', D.data, a, len(conds), 16); D.set_ptr(a + 8, ('d', outer))
open(G + 'AssetTable.bin', 'wb').write(D.encode())
X = SK(G + 'AssetTable.bin')
assert all(rw(X, r) == rw(M, r) for r in edited + extra + INS)
assert all(rw(X, m) == rw(V, mv(m)) for m in range(nM_v) if m not in edited and m not in INS)
for k, (r, conds) in enumerate(P3):
    got = rw(X, X.i['count'] - len(P3) + k); assert got[0] == conds and got[1:] == rw(M, vm(r))[1:]
# mount-only outfit copies (mount_variant_rows.py, 2026-12-09): the include rows hold no Part token (mod looks = Part 3 looks
# everywhere); here they get '3部', so pack_switch_outfit_data.py turns the pair into FWT3 (worn exactly with the Part 3 look)
bmi = [f[0].replace('\n', ' ') for f in X.F].index('体モデル'); MV = []
import json as _j   # + the Blender-pass copies (clothfix_rows.py, 2026-12-09)
import ast as _a, re as _r   # only units that have a Part 3 look (outfit_alt_data.P3_PIDS): for the others a Part 3 row would add an
_P3 = set(_a.literal_eval(_r.search(r'\nP3_PIDS = (\[.*?\])', open('/home/claude/p1rec/outfit_alt_data.py').read(), _r.S).group(1)))   # empty P3 outfit step; their row stays unconditional (same look in every Part)
MVB = {'CD_037q', 'CD_045q', 'CD_027q', 'CD_017q'} | {f['new'] for f in _j.load(open('/home/claude/blendwork/fixes.json')) if 'PID_' + f['unit'] in _P3}
for r in range(X.i['count']):
    q = rw(X, r)
    if q[bmi] in MVB and not any('3部' in c for c in q[0]): MV.append((r, [c + ['3部'] for c in q[0]]))
for r, conds in MV:
    X.rows = {'x': X.i['rows'] + X.t['rs'] * r}; X.log = getattr(X, 'log', []); X.nested('x', 0, conds)
if MV:
    X.save(G + 'AssetTable.bin'); X = SK(G + 'AssetTable.bin')
    for r, conds in MV: assert rw(X, r)[0] == conds and rw(X, r)[1:] == rw(M, r)[1:], r

P = SK(G + 'Person.bin'); PV = SK(VAN + 'Person.bin')
for k in P.rows:
    if k in PV.rows:
        for j in (8, 9):
            if P.get(k, j) != PV.get(k, j): P.strs(k, j, list(PV.get(k, j) or []))
for j in (8, 9): P.strs('PID_フォトナ', j, ['JID_無職', 'JID_ジ・アプサラス'])
P.save(G + 'Person.bin')
print('AssetTable rows edited', len(edited), 'appended', len(extra), '+ Part 3 looks', len(P3), '; outfit lock reverted')
import subprocess
# cape-off rows withdrawn on the owner's request (2026-11-29): cape_mounted.py is no longer run
for cmd in (['python3', '-I', '/home/claude/p1rec/asset_cond8.py', G + 'AssetTable.bin'],):
    r_ = subprocess.run(cmd, capture_output=True, text=True); assert r_.returncode == 0, r_.stderr[-800:]
    open('/tmp/excl_cape.log', 'a').write(r_.stdout)
print('AssetTable rows edited', len(edited), 'appended', len(extra), '+ Part 3 looks', len(P3), '+ cape rows (own plan, see /tmp/excl_cape.log)')
