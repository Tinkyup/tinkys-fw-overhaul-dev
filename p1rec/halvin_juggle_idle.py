"""Halvin's own Battlemaster axe idle (owner 2026-12-10: "Can you make your own animation idle for Halvin in battle master? Consider her circus
background"; v2 "character does not toss it"; v3 "robotic as hell"; v4 "modeled after how you juggle an axe?"; v5 after the owner's in-game video,
"how much clipping and how absurd this looks ... model after a person actually juggling").
In v1-v4 the axe kept the shoulder-carry grip when the hand came down, so it lay across her body, and in flight it turned about the grip, so the
head swept a 1 m circle through her head and torso. v5 is modelled on a real single-axe (club) toss:
- The hand leaves the shoulder and comes to a juggling spot in front of her right hip (JX m out from the shoulder, at height JY, JZ m in front),
  elbow bent (two-bone IK on Jnt_R_Arm1 / Arm2), and the grip slides GS m down the handle. There the grip is set: handle pointing up and a little forward, blade facing forward
  (the hand's world rotation is set from the weapon's: Loc_R_Weapon local +z is the handle axis, local x the blade).
- Two tosses (TOSS). For each, the hand dips, lifts and lets go with a small wrist flick. The axe's centre of mass (CM m up the handle) flies
  straight up on a parabola (H m), in front of her right shoulder, while the axe makes one spin about the centre, head going forward first. It drops
  back into the hand handle first; the hand gives downward on the catch.
- Afterwards the axe goes back to the shoulder carry. The head looks at the axe (pitch clamped to TILT); the spine and left hand barely move.
Baked bones: Jnt_C_Spine1, Jnt_C_Neck, Jnt_R_Arm1, Jnt_R_Arm2, Jnt_R_Hand, Loc_R_Weapon, Jnt_L_Arm1, Jnt_L_Arm2. All other bones as the base;
frames outside 22..108 equal the base.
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
TOSS = [(42, 62), (70, 90)]; REL, CAT = TOSS[0]; H, CM, TILT = 0.50, 0.65, 22.
GS = 0.45   # grip slides GS m down the handle while juggling: game axes are held mid-handle (pommel 0.3-0.7 m below the hand); a juggler holds the end
JX, JY, JZ = 0.20, 1.02, 0.40; VIA_Y, VIA_Z = 1.30, 0.38          # juggling spot: out from the right shoulder, height, in front of the shoulder (m)
GRIP_UP = 0.30                         # handle direction (0, 1, GRIP_UP): up, a little forward
WV = [(22, 0), (30, 1), (98, 1), (106, 0)]; WGT = [(28, 0), (36, 1), (93, 1), (100, 0)]; WR = [(22, 0), (31, 1), (97, 1), (106, 0)]
# the axe comes off the shoulder the way a person lifts it: forward to VIA (in front, shoulder height) while it turns upright (WR), then down to
# the spot (WGT); back the same way
JK = [(36, 0, 0), (39, -.07, -.01), (REL, .10, .03), (46, .01, 0), (57, 0, 0), (CAT, .05, .02), (65, -.07, -.01), (70, .10, .03), (74, .01, 0),
      (85, 0, 0), (90, .05, .02), (93, -.04, 0)]                                                # hand (up, forward) about the spot
FL = [(36, 0), (39, -14), (REL, 12), (46, 0), (CAT - 1, 0), (CAT + 2, -6), (66, -14), (70, 12), (74, 0), (89, 0), (92, -6), (96, 0)]   # wrist flick, deg
SP = [(22, 0), (39, 1.5), (REL, -1), (CAT, 1), (66, 1.5), (70, -1), (90, 1), (100, 0)]          # spine lean (+ = forward), deg
LH = [(26, 0, 0), (40, .04, .04), (92, .04, .04), (104, 0, 0)]                                 # left hand (up, forward)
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
def ikT(W, a1, a2, hd, T):
    """two-bone IK to the absolute target T; the elbow bends as in W"""
    A1, A2, Hn = W[a1], W[a2], W[hd]; p1, e, h = A1[:3, 3], A2[:3, 3], Hn[:3, 3]
    return ik(W, a1, a2, hd, 0, 0) if np.linalg.norm(T - h) < 1e-7 else ik_abs(A1, A2, Hn, T)
def ik_abs(A1, A2, Hn, T):
    p1, e, h = A1[:3, 3], A2[:3, 3], Hn[:3, 3]; l1, l2 = np.linalg.norm(e - p1), np.linalg.norm(h - e)
    dv = T - p1; dd = min(np.linalg.norm(dv), l1 + l2 - 1e-3); u = dv / np.linalg.norm(dv); T = p1 + u * dd
    pole = (e - p1) - u * ((e - p1) @ u); pole /= np.linalg.norm(pole)
    aa = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); e2 = p1 + u * aa + pole * math.sqrt(max(l1 * l1 - aa * aa, 0))
    R1 = align(e - p1, e2 - p1); A1 = turn(A1, p1, R1); A2 = turn(A2, p1, R1); Hn = turn(Hn, p1, R1)
    R2 = align(Hn[:3, 3] - A2[:3, 3], T - A2[:3, 3]); A2 = turn(A2, A2[:3, 3], R2); Hn = turn(Hn, A2[:3, 3], R2)
    return A1, A2, Hn
def quat(Rm):
    w = math.sqrt(max(0, 1 + Rm[0, 0] + Rm[1, 1] + Rm[2, 2])) / 2; x = math.sqrt(max(0, 1 + Rm[0, 0] - Rm[1, 1] - Rm[2, 2])) / 2
    y = math.sqrt(max(0, 1 - Rm[0, 0] + Rm[1, 1] - Rm[2, 2])) / 2; z = math.sqrt(max(0, 1 - Rm[0, 0] - Rm[1, 1] + Rm[2, 2])) / 2
    x = math.copysign(x, Rm[2, 1] - Rm[1, 2]); y = math.copysign(y, Rm[0, 2] - Rm[2, 0]); z = math.copysign(z, Rm[1, 0] - Rm[0, 1])
    q = np.array([w, x, y, z]); return q / np.linalg.norm(q)
def qmat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def slerp(Ra, Rb, t):
    a, b = quat(Ra), quat(Rb)
    if a @ b < 0: b = -b
    c = float(np.clip(a @ b, -1, 1))
    if c > 0.9995: q = a + t * (b - a)
    else: th = math.acos(c); q = (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)
    return qmat(q / np.linalg.norm(q))
# grip: weapon local +z (handle, towards the head) -> up and a little forward, local x (blade) -> forward
zh = np.array([0, 1, GRIP_UP]); zh /= np.linalg.norm(zh); xb = fwd - zh * (fwd @ zh); xb /= np.linalg.norm(xb)
RG = np.column_stack([xb, np.cross(zh, xb), zh]); assert abs(np.linalg.det(RG) - 1) < 1e-9
SPIN = 1 if (rot(lat, .1) @ zh)[2] > zh[2] else -1     # head forward first
sh0 = W0['Jnt_R_Arm1'][:3, 3]; SPOT = np.array([sh0[0] + side[0] * JX, JY, sh0[2] + JZ]); VIA = np.array([SPOT[0], VIA_Y, sh0[2] + VIA_Z])
def posed(f):
    C = {k: comps(d, bm[k], f) for k in ['Loc_C_Trans'] + list(PAR)}; Lm = {k: local(C[k]) for k in PAR}
    Wb = fk(C, Lm); Wp = Wb['Jnt_C_Hip'][:3, :3]; Rl = Wp.T @ rot(lat, SPS * math.radians(spline(SP, f, 0))) @ Wp
    Lm['Jnt_C_Spine1'] = Lm['Jnt_C_Spine1'].copy(); Lm['Jnt_C_Spine1'][:3, :3] = Rl @ Lm['Jnt_C_Spine1'][:3, :3]; W = fk(C, Lm)
    w, wv, wr = (float(np.clip(spline(K, f, 0), 0, 1)) for K in (WGT, WV, WR)); Lw = Lm['Loc_R_Weapon'].copy(); Lw[:3, 3] += Lw[:3, :3] @ np.array([0, 0, GS * wr]); Lm['Loc_R_Weapon'] = Lw
    h0 = W['Jnt_R_Hand'][:3, 3]; T = SPOT + np.array([0, spline(JK, f, 0), 0]) + fwd * spline(JK, f, 1)
    A1, A2, Hn = ik_abs(W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand'], (h0 * (1 - wv) + VIA * wv) * (1 - w) + T * w) if wv > 0 else (W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand'])
    Rj = rot(lat, SPIN * math.radians(spline(FL, f, 0))) @ RG @ Lw[:3, :3].T      # hand rotation that gives the grip (with the flick)
    Hn = Hn.copy(); Hn[:3, :3] = slerp(W['Jnt_R_Hand'][:3, :3], Rj, wr)
    B1, B2, _ = ik(W, 'Jnt_L_Arm1', 'Jnt_L_Arm2', 'Jnt_L_Hand', spline(LH, f, 0), spline(LH, f, 1))
    W['Jnt_R_Arm1'], W['Jnt_R_Arm2'], W['Jnt_R_Hand'] = A1, A2, Hn; W['Loc_R_Weapon'] = Hn @ Lw; W['Jnt_L_Arm1'], W['Jnt_L_Arm2'] = B1, B2
    out = {'Jnt_C_Spine1': Lm['Jnt_C_Spine1'], 'Jnt_R_Arm1': np.linalg.inv(W['Jnt_R_Clavicle']) @ A1, 'Jnt_R_Arm2': np.linalg.inv(A1) @ A2,
           'Jnt_R_Hand': np.linalg.inv(A2) @ Hn, 'Jnt_L_Arm1': np.linalg.inv(W['Jnt_L_Clavicle']) @ B1, 'Jnt_L_Arm2': np.linalg.inv(B1) @ B2}
    return C, W, out
cml = np.array([0, 0, CM, 1.])
AX = [(posed(r)[1]['Loc_R_Weapon'], posed(c)[1]['Loc_R_Weapon'], r, c) for r, c in TOSS]
def flying(f): return next((t for t in AX if t[2] < f < t[3]), None)
def axe(f):   # world matrix of the axe in flight: centre of mass on a parabola, one spin about it
    M0, M1, r, c = flying(f); s = (f - r) / (c - r); c0, c1 = (M0 @ cml)[:3], (M1 @ cml)[:3]
    cm = c0 * (1 - s) + c1 * s + np.array([0, H * 4 * s * (1 - s), 0])
    Rm = rot(lat, SPIN * 2 * math.pi * s) @ slerp(M0[:3, :3], M1[:3, :3], s)
    M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = cm - Rm @ cml[:3]; return M
WRl = posed(REL)[1]; print('frames', n, '| spot', SPOT.round(2), '| hand at release', WRl['Jnt_R_Hand'][:3, 3].round(2), '| axe centre at release',
                          (WRl['Loc_R_Weapon'] @ cml)[:3].round(2), '| head (neck)', WRl['Jnt_C_Neck'][:3, 3].round(2))
S = {k: {t: [] for t in TGT} for k in BAKE}; prev = {}; pitch = []
for f in range(n + 1):
    C, W, out = posed(f); ap = ((axe(f) if flying(f) else W['Loc_R_Weapon']) @ cml)[:3]
    hp = W['Jnt_C_Neck'][:3, 3]; look = math.degrees(math.atan2(ap[1] - hp[1] - .10, max(np.hypot(ap[0] - hp[0], ap[2] - hp[2]), .25)))
    pitch.append(min(TILT, max(0., look)))
env = np.clip([spline([(28, 0), (40, 1), (92, 1), (102, 0)], f, 0) for f in range(n + 1)], 0, 1)
pitch = np.convolve(np.pad(np.array(pitch) * env, 4, mode='edge'), np.ones(9) / 9, 'valid')
for f in range(n + 1):
    C, W, out = posed(f)
    out['Loc_R_Weapon'] = np.linalg.inv(W['Jnt_R_Hand']) @ axe(f) if flying(f) else W['Loc_R_Weapon'] if False else np.linalg.inv(W['Jnt_R_Hand']) @ W['Loc_R_Weapon']
    Wn = W['Jnt_C_Neck'].copy(); Wn[:3, :3] = rot(lat, -UPS * math.radians(pitch[f])) @ Wn[:3, :3]; out['Jnt_C_Neck'] = np.linalg.inv(W['Jnt_C_Spine2']) @ Wn
    for k_ in BAKE:
        L = out[k_]; c = C[k_]; e = m2e(L[:3, :3], prev.get(k_, (c[0x20], c[0x24], c[0x28]))); prev[k_] = e
        assert abs(euler(*e) - L[:3, :3]).max() < 1e-4
        for t in TGT[:3]: S[k_][t].append(c[t])
        for t, v in zip(TGT[3:6], L[:3, 3]): S[k_][t].append(float(v))
        for t, v in zip(TGT[6:], e): S[k_][t].append(float(v))
for k_ in S:   # frames 0 and n are the base pose (rotation compared as matrices: a spin leaves angles 2 pi on)
    for f in (0, n):
        c = comps(d, bm[k_], f); assert all(abs(S[k_][t][f] - c[t]) < 1e-4 for t in TGT[:6]), (k_, f)
        assert abs(euler(*[S[k_][t][f] for t in TGT[6:]]) - euler(c[0x20], c[0x24], c[0x28])).max() < 1e-4, (k_, f)
bake = {}
for k_ in S: e = entry(S[k_], (bm[k_].flags >> 23) & 1); bake[k_] = dict(base=e['base'], flags=e['flags'], curves=[(t, [float(i) for i in range(n + 1)], v) for t, v in e['curves']])
os.makedirs(os.path.dirname(OUT), exist_ok=True); splice(SRC, SRC, OUT, NEW, bake=bake)
X = load(OUT); FX = fskas(X)[0]; bx = {b.name: b for b in FX.bones}
assert FX.name == NEW and u32(X, FX.o + 0x40) == n and [b.name for b in FX.bones] == [b.name for b in R.bones]
for f in (0, 20, 30, 40, 47, 56, 65, 75, 84, 93, 100, n):
    for b in R.bones:
        c, c2 = comps(d, b, f), comps(X, bx[b.name], f)
        if b.name in S: assert all(abs(c2[t] - S[b.name][t][f]) < 1e-4 for t in TGT), (b.name, f)
        else: assert all(abs(c2[t] - c[t]) < 1e-5 for t in TGT), (b.name, f)
print(NEW, 'written', os.path.getsize(OUT), '| max head pitch %.1f' % pitch.max(), '| spin', SPIN)
