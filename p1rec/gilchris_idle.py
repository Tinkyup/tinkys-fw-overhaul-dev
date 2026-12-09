"""Gilchris on heavy cavalry (Great Knight, Cataphract): straighter torso in the standing idle (owner 2026-12-09: "the cape is too much to the side").
The set's idle (AB_999MD) twists the torso about 40 degrees to the side while the horse faces the other way, so his long cape (CD_115) slides off the left flank.
New clips AB_991MD_W1..W3 IdleLoop / IdleStart = the game's clips with five rider bones baked: spine turned by TURN degrees about the vertical (half in Spine1, half
in Spine2), neck and both upper arms turned back by the same angle, so head, shield and weapon keep their directions. IdleStart ramps the turn in. Horse and events unchanged.
AnimSet.bin: new rows AB_991MD_W1..3 (those two slots; the low-HP idles = the game's AB_999MD clips). AssetTable.bin (both copies): new last row AID_ギルキルス + 重騎移動 + デフォルト衣装 -> AB_991MD_W#.
Run after ludia_idle.py. Backups bak_gilidle/; idempotent; diffs against the backups."""
import sys, os, shutil, struct
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/animtool']
import numpy as np
from sk import SK
from dump import cell
from isfile import IsFile
from transplant import Merger
from bfres import load, fskas, u32
from crit_jump import comps, m2e
from splice import splice
from bake_clip import entry
from fk import euler
from verify import verify
D = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_gilidle/'; os.makedirs(BK, exist_ok=True)
F = {'AnimSet.bin': D + 'Mods/romfs/GameData/AnimSet.bin', 'AssetTable.bin': D + 'Mods/romfs/GameData/AssetTable.bin',
     'AssetTable_timeskip.bin': D + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'}
for k, p in F.items():
    if not os.path.exists(BK + k): shutil.copy(p, BK + k)
TURN = {'W1': 27, 'W2': 27, 'W3': 22}; SLOTS = ('IdleLoop', 'IdleStart')
PAR = {'Jnt_C_Hip': 'Loc_C_Trans', 'Jnt_C_Spine1': 'Jnt_C_Hip', 'Jnt_C_Spine2': 'Jnt_C_Spine1', 'Jnt_C_Neck': 'Jnt_C_Spine2', 'Jnt_L_Clavicle': 'Jnt_C_Spine2', 'Jnt_R_Clavicle': 'Jnt_C_Spine2',
       'Jnt_L_Arm1': 'Jnt_L_Clavicle', 'Jnt_R_Arm1': 'Jnt_R_Clavicle'}
SHARE = {'Jnt_C_Spine1': .5, 'Jnt_C_Spine2': 1., 'Jnt_L_Clavicle': 1., 'Jnt_R_Clavicle': 1.}      # world turn of each bone as a share of TURN; neck and arms 0
TGT = (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)
def Y(a): a = np.radians(a); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
def clip(w, s):
    src = '/mnt/user-data/uploads/131072/romfs/Animation/AB/999MD/%s/AB_999MD_%s_%s.bfres.zst' % (w, w, s); new = 'AB_991MD_%s_%s' % (w, s)
    out = D + 'Mods/romfs/Animation/AB/991MD/%s/%s.bfres.zst' % (w, new); os.makedirs(os.path.dirname(out), exist_ok=True)
    d = load(src); R = fskas(d)[0]; bm = {b.name: b for b in R.bones}; n = u32(d, R.o + 0x40); S = {b: {t: [] for t in TGT} for b in ('Jnt_C_Spine1', 'Jnt_C_Spine2', 'Jnt_C_Neck', 'Jnt_L_Arm1', 'Jnt_R_Arm1')}; prev = {}
    for f in range(n + 1):
        x = f / n; a = TURN[w] * (1 if s == 'IdleLoop' else x * x * (3 - 2 * x)); c = {k: comps(d, bm[k], f) for k in ['Loc_C_Trans'] + list(PAR)}; W = {}
        for k in c: L = euler(c[k][0x20], c[k][0x24], c[k][0x28]); W[k] = W[PAR[k]] @ L if k in PAR else L
        for k in S:
            p = PAR[k]; L = (Y(a * SHARE.get(p, 0)) @ W[p]).T @ Y(a * SHARE.get(k, 0)) @ W[k]; e = m2e(L, prev.get(k, tuple(c[k][t] for t in (0x20, 0x24, 0x28)))); prev[k] = e
            assert abs(euler(*e) - L).max() < 1e-4
            for t in TGT[:6]: S[k][t].append(c[k][t])
            for t, v in zip(TGT[6:], e): S[k][t].append(v)
    bake = {}
    for k in S: e = entry(S[k], (bm[k].flags >> 23) & 1); bake[k] = dict(base=e['base'], flags=e['flags'], curves=[(t, [float(i) for i in range(n + 1)], v) for t, v in e['curves']])
    splice(src, src, out, new, bake=bake); v = verify(out, src)
    assert v['names'][0] == new and not v['ptr_out_of_range'] and not v['unrelocated'] and not v['bad_frames'] and v['mount_identical'] and v['rider_lower_identical'] and all(x for k, x in v.items() if k.startswith('curvecount')), v
    print(new, 'frames', n, v['names'], os.path.getsize(out))
for w in TURN:
    for s in SLOTS: clip(w, s)
A = SK(F['AnimSet.bin']); n = [f[0] for f in A.F]; NEW = ['AB_991MD_' + w for w in TURN]
for k in NEW:
    if k in A.rows: continue
    A.clone('AB_992FC_W2', k)
    for s in ('IdleStart', 'IdleLoop', 'IdleDStart', 'IdleDLoop'): A.sptr(k, n.index(s), '&' if s in SLOTS else k.replace('991', '999') + '&')
    A.sptr(k, n.index('兵種名'), '重装騎馬_ギルキルス' + k[-2:]); A.save(F['AnimSet.bin']); A = SK(F['AnimSet.bin'])
A, B = SK(F['AnimSet.bin']), SK(BK + 'AnimSet.bin'); assert list(A.rows) == list(B.rows) + NEW and all(A.get(k, j) == B.get(k, j) for k in B.rows for j in range(len(n)))
for k in NEW: print(k, {n[j]: A.get(k, j) for j in range(len(n)) if A.get(k, j) not in (None, '', 0, [], 0.0)})
COND = [['AID_ギルキルス', '重騎移動', 'デフォルト衣装']]
def rows(T): return [[cell(T.K, T.i['rows'] + T.t['rs'] * r, f) for f in T.F] for r in range(T.i['count'])]
for k in ('AssetTable.bin', 'AssetTable_timeskip.bin'):
    P = F[k]; T = SK(P); R = rows(T); an = [f[0].replace('\n', ' ') for f in T.F].index('アニメ'); rs = T.t['rs']; m = T.i['count']
    if not any(x[0] == COND for x in R):
        tm = next(r for r in range(2853) if R[r][0] and R[r][an] and all(v in (0, None, [], '', 0.0) for j, v in enumerate(R[r]) if j not in (0, an)))
        Merger(T.K, IsFile(open(P, 'rb').read())).insert_rows('アセットテーブル', None, [T.i['rows'] + rs * tm], rs)
        U = SK.__new__(SK); U.K = T.K; U.reload(); U.log = []; U.rows = {'x': U.i['rows'] + rs * m}; U.nested('x', 0, COND); U.strs('x', an, ['AB_991MD_W#']); U.save(P)
    X, Z = rows(SK(BK + k)), rows(SK(P)); assert Z[:len(X)] == X and len(Z) == len(X) + 1; print(k, 'new row', len(X), [v for v in Z[-1] if v not in (0, None, [], '', 0.0)])
