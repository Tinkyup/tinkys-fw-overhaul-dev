"""Halvin's own Battlemaster axe idle (owner 2026-12-10: "Can you make your own animation idle for Halvin in battle master? Consider her circus
background"). Base: the Brigand idle AB_314FA_W3_IdleLoop (120 frames; it keeps the axe clear of her sleeves, halvin_idle.py). Added on top:
- a juggler's toss: at frame REL the axe leaves her hand, flies up about H m in an arc (a little forward and out from her side), turning one full
  forward flip, and lands back in her hand at frame CAT, where the hand already is in the base idle (the hand itself keeps the base motion);
- her head follows it: the neck tilts up to TILT degrees at the top of the toss and back.
Baked bones: Loc_R_Weapon (child of Jnt_R_Hand; animated locally, the base clip has no curves on it), Jnt_C_Neck, and (v2) Jnt_R_Arm1 / Jnt_R_Arm2:
the right arm dips, throws up, follows through, reaches up for the catch and carries the axe back down (KEYS). All other bones as the base.
Output: Mods/romfs/Animation/AB/990FA/W3/AB_990FA_W3_IdleLoop.bfres.zst (the IdleLoop slot of AnimSet row AB_990FA_W3, see halvin_idle.py).
Idempotent (always from the game's clip)."""
import sys, os, math
sys.path[:0] = ['/home/claude', '/home/claude/animtool']
import numpy as np
from bfres import load, fskas, u32
from crit_jump import comps, m2e
from splice import splice
from bake_clip import entry
from fk import euler
from verify import verify
SRC = '/mnt/user-data/uploads/131072/romfs/Animation/AB/314FA/W3/AB_314FA_W3_IdleLoop.bfres.zst'; NEW = 'AB_990FA_W3_IdleLoop'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Animation/AB/990FA/W3/%s.bfres.zst' % NEW
REL, CAT, H, FWD, OUTW, TILT = 50, 76, 0.70, 0.10, 0.10, 20.
PAR = {'Jnt_C_Hip': 'Loc_C_Trans', 'Jnt_C_Spine1': 'Jnt_C_Hip', 'Jnt_C_Spine2': 'Jnt_C_Spine1', 'Jnt_C_Neck': 'Jnt_C_Spine2', 'Jnt_R_Clavicle': 'Jnt_C_Spine2',
       'Jnt_R_Arm1': 'Jnt_R_Clavicle', 'Jnt_R_Arm2': 'Jnt_R_Arm1', 'Jnt_R_Hand': 'Jnt_R_Arm2', 'Loc_R_Weapon': 'Jnt_R_Hand'}
TGT = (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)
d = load(SRC); R = fskas(d)[0]; bm = {b.name: b for b in R.bones}; n = u32(d, R.o + 0x40)
def local(c): M = np.eye(4); M[:3, :3] = euler(c[0x20], c[0x24], c[0x28]); M[:3, 3] = [c[0x10], c[0x14], c[0x18]]; return M
def rot(axis, a):
    axis = np.asarray(axis, float) / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def world(f):
    C = {k: comps(d, bm[k], f) for k in ['Loc_C_Trans'] + list(PAR)}; W = {'Loc_C_Trans': local(C['Loc_C_Trans'])}
    for k in PAR: W[k] = W[PAR[k]] @ local(C[k])
    return C, W
C0, W0 = world(0); fwd = np.array([0, 0, 1.]); side = np.sign(W0['Jnt_R_Hand'][0, 3] - W0['Jnt_C_Hip'][0, 3]) * np.array([1., 0, 0])
lat = np.array([1., 0, 0]); up_sign = 1 if (rot(lat, -0.3) @ fwd)[1] > 0 else -1   # neck turn that lifts the face
print('frames', n, '| hand side', side, '| hand height at release %.2f' % world(REL)[1]['Jnt_R_Hand'][1, 3])
# ---- v2 (owner: "only the axe moved? ... character does not toss it"): the right arm throws and catches.
# Two-bone IK on the right arm (Jnt_R_Arm1 shoulder, Jnt_R_Arm2 elbow): the hand is moved to the base hand position + an offset (up, forward)
# keyed below; the elbow keeps bending the way it bends in the base pose; the hand keeps its orientation relative to the forearm.
# Keys (frame: up m, forward m): rest, dip, throw (release at REL), follow-through, wait, reach up for the catch (CAT), carry back down.
KEYS = [(0, 0, 0), (34, 0, 0), (44, -.12, .04), (REL, .42, .14), (REL + 6, .38, .12), (CAT - 8, .36, .12), (CAT, .46, .14), (CAT + 6, .28, .08), (CAT + 22, 0, 0), (n, 0, 0)]
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def keyed(f, j):
    for (f0, *a), (f1, *b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1: return a[j] + (b[j] - a[j]) * smooth((f - f0) / max(f1 - f0, 1))
    return 0.
def align(u, v):   # smallest rotation taking direction u to direction v
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); c = float(np.clip(u @ v, -1, 1)); ax = np.cross(u, v)
    return np.eye(3) if np.linalg.norm(ax) < 1e-9 else rot(ax, math.acos(c))
def turn(M, piv, Rr): N = M.copy(); N[:3, :3] = Rr @ M[:3, :3]; N[:3, 3] = piv + Rr @ (M[:3, 3] - piv); return N
def posed(f):
    C, W = world(f); up, fw = keyed(f, 0), keyed(f, 1)
    p1, e, h = W['Jnt_R_Arm1'][:3, 3], W['Jnt_R_Arm2'][:3, 3], W['Jnt_R_Hand'][:3, 3]
    A1, A2, Hn = W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand']
    if up or fw:
        T = h + np.array([0, up, 0]) + fwd * fw; l1, l2 = np.linalg.norm(e - p1), np.linalg.norm(h - e)
        dv = T - p1; dd = min(np.linalg.norm(dv), l1 + l2 - 1e-3); u = dv / np.linalg.norm(dv); T = p1 + u * dd
        pole = (e - p1) - u * ((e - p1) @ u); pole /= np.linalg.norm(pole)
        aa = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); e2 = p1 + u * aa + pole * math.sqrt(max(l1 * l1 - aa * aa, 0))
        R1 = align(e - p1, e2 - p1); A1 = turn(A1, p1, R1); A2 = turn(A2, p1, R1); Hn = turn(Hn, p1, R1)
        R2 = align(Hn[:3, 3] - A2[:3, 3], T - A2[:3, 3]); A2 = turn(A2, A2[:3, 3], R2); Hn = turn(Hn, A2[:3, 3], R2)
        assert np.linalg.norm(Hn[:3, 3] - T) < 1e-3, (f, Hn[:3, 3], T)
    W = dict(W); W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand'] = A1, A2, Hn; W['Loc_R_Weapon'] = Hn @ local(C['Loc_R_Weapon'])
    return C, W, {'Jnt_R_Arm1': np.linalg.inv(W['Jnt_R_Clavicle']) @ A1, 'Jnt_R_Arm2': np.linalg.inv(A1) @ A2}
_, Wb = world(REL)
_, WR, _ = posed(REL); _, WC, _ = posed(CAT); A0, A1_ = WR['Loc_R_Weapon'], WC['Loc_R_Weapon']
print('hand at release %.2f m (base %.2f), at catch %.2f m' % (WR['Jnt_R_Hand'][1, 3], Wb['Jnt_R_Hand'][1, 3], WC['Jnt_R_Hand'][1, 3]))
BK_ = ('Loc_R_Weapon', 'Jnt_C_Neck', 'Jnt_R_Arm1', 'Jnt_R_Arm2'); S = {k: {t: [] for t in TGT} for k in BK_}; prev = {}
for f in range(n + 1):
    C, W, out = posed(f)
    if REL < f < CAT:   # axe in the air
        s = (f - REL) / (CAT - REL); arc = 4 * s * (1 - s)
        p = A0[:3, 3] * (1 - s) + A1_[:3, 3] * s + np.array([0, H * arc, 0]) + fwd * FWD * arc + side * OUTW * arc
        Rw = rot(lat, -2 * math.pi * s) @ (A0[:3, :3] if s < .5 else A1_[:3, :3])
        Mw = np.eye(4); Mw[:3, :3] = Rw; Mw[:3, 3] = p; out['Loc_R_Weapon'] = np.linalg.inv(W['Jnt_R_Hand']) @ Mw
    else: out['Loc_R_Weapon'] = local(C['Loc_R_Weapon'])
    s = (f - (REL - 6)) / (CAT + 8 - (REL - 6)); k = math.sin(math.pi * min(1, max(0, s))) ** 2 if 0 < s < 1 else 0.   # neck: up and back, smooth
    Wn = W['Jnt_C_Neck'].copy(); Wn[:3, :3] = rot(lat, -up_sign * math.radians(TILT) * k) @ Wn[:3, :3]
    out['Jnt_C_Neck'] = np.linalg.inv(W['Jnt_C_Spine2']) @ Wn
    for k_ in BK_:
        L = out[k_]; c = C[k_]; e = m2e(L[:3, :3], prev.get(k_, (c[0x20], c[0x24], c[0x28]))); prev[k_] = e
        assert abs(euler(*e) - L[:3, :3]).max() < 1e-4
        for t in TGT[:3]: S[k_][t].append(c[t])
        for t, v in zip(TGT[3:6], L[:3, 3]): S[k_][t].append(float(v))
        for t, v in zip(TGT[6:], e): S[k_][t].append(float(v))
# unchanged frames reproduce the base exactly
for k_ in S:
    c = comps(d, bm[k_], 0); assert all(abs(S[k_][t][0] - c[t]) < 1e-4 for t in TGT), (k_, [(t, S[k_][t][0], c[t]) for t in TGT])
bake = {}
for k_ in S: e = entry(S[k_], (bm[k_].flags >> 23) & 1); bake[k_] = dict(base=e['base'], flags=e['flags'], curves=[(t, [float(i) for i in range(n + 1)], v) for t, v in e['curves']])
os.makedirs(os.path.dirname(OUT), exist_ok=True); splice(SRC, SRC, OUT, NEW, bake=bake)
# verify.py expects a mounted clip (two FSKAs); checked here instead: name, frame count, every bone reads back (baked as baked, others as the base)
X = load(OUT); FX = fskas(X)[0]; bx = {b.name: b for b in FX.bones}
assert FX.name == NEW and u32(X, FX.o + 0x40) == n and [b.name for b in FX.bones] == [b.name for b in R.bones]
for f in (0, 30, REL + 5, (REL + CAT) // 2, CAT - 2, CAT + 3, n):
    for b in R.bones:
        c, c2 = comps(d, b, f), comps(X, bx[b.name], f)
        if b.name in S: assert all(abs(c2[t] - S[b.name][t][f]) < 1e-4 for t in TGT), (b.name, f)
        else: assert all(abs(c2[t] - c[t]) < 1e-5 for t in TGT), (b.name, f)
v = {'names': [FX.name]}
pk = max(range(REL, CAT), key=lambda f: S['Loc_R_Weapon'][0x14][f]); print(NEW, 'written', os.path.getsize(OUT), '| peak frame', pk, '| neck tilt sign', up_sign, v['names'])
