"""Halvin's own Battlemaster axe idle (owner 2026-12-10: "Can you make your own animation idle for Halvin in battle master? Consider her circus
background"; v2 "character does not toss it"; v3 "robotic as hell"). Base: the Brigand idle AB_314FA_W3_IdleLoop (120 frames; it keeps the axe clear
of her sleeves, halvin_idle.py). On top, a juggler's toss:
- right hand (two-bone IK on Jnt_R_Arm1 / Arm2): dips, whips up, lets go at REL, drops back to a relaxed height while the axe is up, reaches for the
  catch at CAT, rides the axe down past its rest height and settles. The hand path is a smooth spline through the keys (no stops at keys: v2 eased
  into and out of every key, which read as robotic). Wrist (Jnt_R_Hand) cocks back before the throw, flicks through the release, gives on the catch.
- the axe (Loc_R_Weapon, child of the hand): free flight REL -> CAT on a parabola (about H m above the release point), one full forward flip.
- body: upper spine (Jnt_C_Spine1) leans in on the dip, back as she throws and watches, and gives forward on the catch; the left hand lifts a
  little for balance at the throw and the catch (IK on Jnt_L_Arm1 / Arm2); the neck tilts up to look at the axe (its actual height), clamped.
Baked bones: Jnt_C_Spine1, Jnt_C_Neck, Jnt_R_Arm1, Jnt_R_Arm2, Jnt_R_Hand, Loc_R_Weapon, Jnt_L_Arm1, Jnt_L_Arm2. All other bones as the base;
frames outside 26..106 equal the base.
Output: Mods/romfs/Animation/AB/990FA/W3/AB_990FA_W3_IdleLoop.bfres.zst (IdleLoop slot of AnimSet row AB_990FA_W3, see halvin_idle.py).
Idempotent (always from the game's clip)."""
import sys, os, math
sys.path[:0] = ['/home/claude', '/home/claude/animtool']
import numpy as np
from bfres import load, fskas, u32
from crit_jump import comps, m2e
from splice import splice
from bake_clip import entry
from fk import euler
SRC = '/mnt/user-data/uploads/131072/romfs/Animation/AB/314FA/W3/AB_314FA_W3_IdleLoop.bfres.zst'; NEW = 'AB_990FA_W3_IdleLoop'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Animation/AB/990FA/W3/%s.bfres.zst' % NEW
REL, CAT, H, FWD, OUTW, TILT = 50, 76, 0.72, 0.10, 0.10, 28.
# right hand offset from its base position: (frame, up m, forward m)
RH = [(26, 0, 0), (40, -.11, .03), (REL, .40, .14), (55, .34, .13), (63, .18, .08), (71, .40, .13), (CAT, .44, .14), (81, .20, .08), (88, -.05, .01), (95, .015, 0), (104, 0, 0)]
WR_ = [(26, 0), (40, -28), (47, -10), (REL + 1, 22), (57, 0), (CAT - 2, -6), (CAT + 3, 14), (88, -4), (100, 0)]      # wrist bend, degrees
SP = [(26, 0), (40, 4), (REL, -5), (63, -4), (CAT, -5), (82, 3.5), (92, -.8), (104, 0)]                                # spine lean (+ = forward), degrees
LH = [(30, 0, 0), (REL, .07, .03), (63, .02, 0), (CAT, .06, .03), (92, 0, 0)]                                           # left hand (up, forward)
PAR = {'Jnt_C_Hip': 'Loc_C_Trans', 'Jnt_C_Spine1': 'Jnt_C_Hip', 'Jnt_C_Spine2': 'Jnt_C_Spine1', 'Jnt_C_Neck': 'Jnt_C_Spine2', 'Jnt_R_Clavicle': 'Jnt_C_Spine2',
       'Jnt_R_Arm1': 'Jnt_R_Clavicle', 'Jnt_R_Arm2': 'Jnt_R_Arm1', 'Jnt_R_Hand': 'Jnt_R_Arm2', 'Loc_R_Weapon': 'Jnt_R_Hand',
       'Jnt_L_Clavicle': 'Jnt_C_Spine2', 'Jnt_L_Arm1': 'Jnt_L_Clavicle', 'Jnt_L_Arm2': 'Jnt_L_Arm1', 'Jnt_L_Hand': 'Jnt_L_Arm2'}
TGT = (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)
BAKE = ('Jnt_C_Spine1', 'Jnt_C_Neck', 'Jnt_R_Arm1', 'Jnt_R_Arm2', 'Jnt_R_Hand', 'Loc_R_Weapon', 'Jnt_L_Arm1', 'Jnt_L_Arm2')
d = load(SRC); R = fskas(d)[0]; bm = {b.name: b for b in R.bones}; n = u32(d, R.o + 0x40)
def local(c): M = np.eye(4); M[:3, :3] = euler(c[0x20], c[0x24], c[0x28]); M[:3, 3] = [c[0x10], c[0x14], c[0x18]]; return M
def rot(axis, a):
    axis = np.asarray(axis, float) / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def spline(keys, f, j):
    """C1 cubic through the keys (Catmull-Rom tangents on uneven spacing, zero at the first / last key); outside the keys: the end values"""
    t = [k[0] for k in keys]; v = [k[1 + j] for k in keys]
    if f <= t[0]: return v[0]
    if f >= t[-1]: return v[-1]
    i = max(q for q in range(len(t) - 1) if t[q] <= f); h = t[i + 1] - t[i]; s = (f - t[i]) / h
    def m(q): return 0. if q in (0, len(t) - 1) else (v[q + 1] - v[q - 1]) / (t[q + 1] - t[q - 1])
    return (2 * s ** 3 - 3 * s * s + 1) * v[i] + (s ** 3 - 2 * s * s + s) * h * m(i) + (-2 * s ** 3 + 3 * s * s) * v[i + 1] + (s ** 3 - s * s) * h * m(i + 1)
def align(u, v):
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); c = float(np.clip(u @ v, -1, 1)); ax = np.cross(u, v)
    return np.eye(3) if np.linalg.norm(ax) < 1e-9 else rot(ax, math.acos(c))
def turn(M, piv, Rr): N = M.copy(); N[:3, :3] = Rr @ M[:3, :3]; N[:3, 3] = piv + Rr @ (M[:3, 3] - piv); return N
fwd = np.array([0, 0, 1.]); lat = np.array([1., 0, 0])
def fk(C, Lm):
    W = {'Loc_C_Trans': local(C['Loc_C_Trans'])}
    for k in PAR: W[k] = W[PAR[k]] @ Lm[k]
    return W
def ik(W, a1, a2, hd, up, fw):
    """two-bone IK: hand hd moved by (up, fw); elbow bends as in W; returns new world matrices of a1, a2, hd"""
    A1, A2, Hn = W[a1], W[a2], W[hd]; p1, e, h = A1[:3, 3], A2[:3, 3], Hn[:3, 3]
    if abs(up) < 1e-6 and abs(fw) < 1e-6: return A1, A2, Hn
    T = h + np.array([0, up, 0]) + fwd * fw; l1, l2 = np.linalg.norm(e - p1), np.linalg.norm(h - e)
    dv = T - p1; dd = min(np.linalg.norm(dv), l1 + l2 - 1e-3); u = dv / np.linalg.norm(dv); T = p1 + u * dd
    pole = (e - p1) - u * ((e - p1) @ u); pole /= np.linalg.norm(pole)
    aa = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); e2 = p1 + u * aa + pole * math.sqrt(max(l1 * l1 - aa * aa, 0))
    R1 = align(e - p1, e2 - p1); A1 = turn(A1, p1, R1); A2 = turn(A2, p1, R1); Hn = turn(Hn, p1, R1)
    R2 = align(Hn[:3, 3] - A2[:3, 3], T - A2[:3, 3]); A2 = turn(A2, A2[:3, 3], R2); Hn = turn(Hn, A2[:3, 3], R2)
    return A1, A2, Hn
C0 = {k: comps(d, bm[k], 0) for k in ['Loc_C_Trans'] + list(PAR)}; W0 = fk(C0, {k: local(C0[k]) for k in PAR})
side = np.sign(W0['Jnt_R_Hand'][0, 3] - W0['Jnt_C_Hip'][0, 3]) * lat
def sgn_forward():   # spine turn that moves the head forward (+z)
    p = W0['Jnt_C_Spine1'][:3, 3]; return 1 if (rot(lat, .2) @ (W0['Jnt_C_Neck'][:3, 3] - p))[2] > (W0['Jnt_C_Neck'][:3, 3] - p)[2] else -1
SPS = sgn_forward(); UPS = 1 if (rot(lat, -0.3) @ fwd)[1] > 0 else -1
def posed(f):
    C = {k: comps(d, bm[k], f) for k in ['Loc_C_Trans'] + list(PAR)}; Lm = {k: local(C[k]) for k in PAR}
    Wb = fk(C, Lm); Wp = Wb['Jnt_C_Hip'][:3, :3]; Rl = Wp.T @ rot(lat, SPS * math.radians(spline(SP, f, 0))) @ Wp
    Lm['Jnt_C_Spine1'] = Lm['Jnt_C_Spine1'].copy(); Lm['Jnt_C_Spine1'][:3, :3] = Rl @ Lm['Jnt_C_Spine1'][:3, :3]; W = fk(C, Lm)
    A1, A2, Hn = ik(W, 'Jnt_R_Arm1', 'Jnt_R_Arm2', 'Jnt_R_Hand', spline(RH, f, 0), spline(RH, f, 1))
    Hn = turn(Hn, Hn[:3, 3], rot(lat, -UPS * math.radians(spline(WR_, f, 0))))
    B1, B2, _ = ik(W, 'Jnt_L_Arm1', 'Jnt_L_Arm2', 'Jnt_L_Hand', spline(LH, f, 0), spline(LH, f, 1))
    W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand'] = A1, A2, Hn; W['Loc_R_Weapon'] = Hn @ Lm['Loc_R_Weapon']; W['Jnt_L_Arm1'], W['Jnt_L_Arm2'] = B1, B2
    out = {'Jnt_C_Spine1': Lm['Jnt_C_Spine1'], 'Jnt_R_Arm1': np.linalg.inv(W['Jnt_R_Clavicle']) @ A1, 'Jnt_R_Arm2': np.linalg.inv(A1) @ A2,
           'Jnt_R_Hand': np.linalg.inv(A2) @ Hn, 'Jnt_L_Arm1': np.linalg.inv(W['Jnt_L_Clavicle']) @ B1, 'Jnt_L_Arm2': np.linalg.inv(B1) @ B2}
    return C, W, out
_, WRl, _ = posed(REL); _, WCa, _ = posed(CAT); A0, A1_ = WRl['Loc_R_Weapon'], WCa['Loc_R_Weapon']
def axe(f):   # world matrix of the axe in flight
    s = (f - REL) / (CAT - REL); arc = 4 * s * (1 - s)
    p = A0[:3, 3] * (1 - s) + A1_[:3, 3] * s + np.array([0, H * arc, 0]) + fwd * FWD * arc + side * OUTW * arc
    M = np.eye(4); M[:3, :3] = rot(lat, -2 * math.pi * s) @ (A0[:3, :3] if s < .5 else A1_[:3, :3]); M[:3, 3] = p; return M
_, Wb0, _ = posed(0); print('frames', n, '| hand at release %.2f m, at catch %.2f m (base %.2f)' % (WRl['Jnt_R_Hand'][1, 3], WCa['Jnt_R_Hand'][1, 3], Wb0['Jnt_R_Hand'][1, 3]))
S = {k: {t: [] for t in TGT} for k in BAKE}; prev = {}; pitch = []
for f in range(n + 1):
    C, W, out = posed(f)
    ap = (axe(f) if REL < f < CAT else W['Loc_R_Weapon'])[:3, 3]
    if REL < f < CAT: out['Loc_R_Weapon'] = np.linalg.inv(W['Jnt_R_Hand']) @ axe(f)
    else: out['Loc_R_Weapon'] = local(C['Loc_R_Weapon'])
    hp = W['Jnt_C_Neck'][:3, 3]; look = math.degrees(math.atan2(ap[1] - hp[1] - .15, max(np.hypot(ap[0] - hp[0], ap[2] - hp[2]), .25)))
    pitch.append(min(TILT, max(0., look)))
pitch = np.array(pitch); env = np.clip([spline([(30, 0), (44, 1), (84, 1), (98, 0)], f, 0) for f in range(n + 1)], 0, 1)
pitch = np.convolve(np.pad(pitch * env, 4, mode='edge'), np.ones(9) / 9, 'valid')   # smoothed, so the head lags and eases like a real look
for f in range(n + 1):
    C, W, out = posed(f)
    if REL < f < CAT: out['Loc_R_Weapon'] = np.linalg.inv(W['Jnt_R_Hand']) @ axe(f)
    else: out['Loc_R_Weapon'] = local(C['Loc_R_Weapon'])
    Wn = W['Jnt_C_Neck'].copy(); Wn[:3, :3] = rot(lat, -UPS * math.radians(pitch[f])) @ Wn[:3, :3]; out['Jnt_C_Neck'] = np.linalg.inv(W['Jnt_C_Spine2']) @ Wn
    for k_ in BAKE:
        L = out[k_]; c = C[k_]; e = m2e(L[:3, :3], prev.get(k_, (c[0x20], c[0x24], c[0x28]))); prev[k_] = e
        assert abs(euler(*e) - L[:3, :3]).max() < 1e-4
        for t in TGT[:3]: S[k_][t].append(c[t])
        for t, v in zip(TGT[3:6], L[:3, 3]): S[k_][t].append(float(v))
        for t, v in zip(TGT[6:], e): S[k_][t].append(float(v))
for k_ in S:   # frame 0 reproduces the base (the loop joins the base seamlessly)
    for f in (0, n):
        c = comps(d, bm[k_], f); assert all(abs(S[k_][t][f] - c[t]) < 1e-4 for t in TGT[:6]), (k_, f)
        # rotation: the same pose (the axe's flip leaves its angles 2 pi on from the start, as in v1 / v2; frame n -> 0 is the loop's jump)
        assert abs(euler(*[S[k_][t][f] for t in TGT[6:]]) - euler(c[0x20], c[0x24], c[0x28])).max() < 1e-4, (k_, f)
bake = {}
for k_ in S: e = entry(S[k_], (bm[k_].flags >> 23) & 1); bake[k_] = dict(base=e['base'], flags=e['flags'], curves=[(t, [float(i) for i in range(n + 1)], v) for t, v in e['curves']])
os.makedirs(os.path.dirname(OUT), exist_ok=True); splice(SRC, SRC, OUT, NEW, bake=bake)
X = load(OUT); FX = fskas(X)[0]; bx = {b.name: b for b in FX.bones}
assert FX.name == NEW and u32(X, FX.o + 0x40) == n and [b.name for b in FX.bones] == [b.name for b in R.bones]
for f in (0, 30, 45, REL + 5, 63, CAT - 2, CAT + 3, 90, n):
    for b in R.bones:
        c, c2 = comps(d, b, f), comps(X, bx[b.name], f)
        if b.name in S: assert all(abs(c2[t] - S[b.name][t][f]) < 1e-4 for t in TGT), (b.name, f)
        else: assert all(abs(c2[t] - c[t]) < 1e-5 for t in TGT), (b.name, f)
print(NEW, 'written', os.path.getsize(OUT), '| max head pitch %.1f' % pitch.max(), '| spine sign', SPS)
