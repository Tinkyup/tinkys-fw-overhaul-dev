"""Pegasus gun crit where the rider leaps off the saddle and performs the infantry gunner's full crit
(jump, back-flip, mid-air shot), then lands back on the saddle.

Rider bones are sampled every frame of the pegasus crit:
  seated pose  = the pegasus rider's own crit (base file)
  airborne pose = the infantry crit (donor), time-warped through Chant/Shoot/B_Cancel, its root lifted to
                  saddle height and its backward drift bent so the landing comes down on the saddle
and cross-faded (rotations via quaternion slerp) around the take-off and the landing."""
import sys, math, struct
sys.path.insert(0, '/home/claude/animtool')
import numpy as np
from bfres import load, fskas, u32
from fk import local as _local_unused
from splice import splice, anchors, warper, read_frames

KS = {0: ('f', 4), 1: ('h', 2), 2: ('b', 1)}
KEEP = ('Camera', 'Loc_C_Center', 'Loc_C_GradationTop')      # stay on the pegasus clip

def comps(d, b, frame):
    """all 9 components of a bone at a frame: scale xyz, translate xyz, rotate xyz (by curve target)"""
    v = {0x04: 1.0, 0x08: 1.0, 0x0c: 1.0, 0x10: 0.0, 0x14: 0.0, 0x18: 0.0, 0x20: 0.0, 0x24: 0.0, 0x28: 0.0}
    o = b.base_off; i = 0
    if b.flags & 8:
        for k in range(3): v[0x04 + 4 * k] = struct.unpack_from('<f', d, o + i)[0]; i += 4
    if b.flags & 0x10:
        for k in range(3): v[0x20 + 4 * k] = struct.unpack_from('<f', d, o + i + 4 * k)[0]
        i += 16
    if b.flags & 0x20:
        for k in range(3): v[0x10 + 4 * k] = struct.unpack_from('<f', d, o + i)[0]; i += 4
    for c in b.curves:
        fr = read_frames(d, c); ch, sz = KS[c.ktype]
        k = struct.unpack_from('<%d%s' % (c.nkeys * 4, ch), d, c.keys_off)
        if len(fr) == 1: j = 0; t = 0.0
        else:
            f = min(max(frame, fr[0]), fr[-1])
            j = max(q for q in range(len(fr) - 1) if fr[q] <= f) if f > fr[0] else 0
            t = (f - fr[j]) / (fr[j + 1] - fr[j])
        a = [k[4 * j + q] * c.scale + (c.offset if q == 0 else 0) for q in range(4)]
        v[c.target] = a[0] + a[1] * t + a[2] * t * t + a[3] * t ** 3
    return v

def e2q(x, y, z):   # R = Rz Ry Rx
    cx, sx, cy, sy, cz, sz = math.cos(x/2), math.sin(x/2), math.cos(y/2), math.sin(y/2), math.cos(z/2), math.sin(z/2)
    return np.array([cx*cy*cz + sx*sy*sz, sx*cy*cz - cx*sy*sz, cx*sy*cz + sx*cy*sz, cx*cy*sz - sx*sy*cz])
def q2m(q):
    w, x, y, z = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
def slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0: b = -b; d = -d
    if d > 0.9995: q = a + t * (b - a); return q / np.linalg.norm(q)
    th = math.acos(d); return (math.sin((1-t)*th) * a + math.sin(t*th) * b) / math.sin(th)
def m2e(R, prev):
    y = math.asin(max(-1, min(1, -R[2, 0]))); x = math.atan2(R[2, 1], R[2, 2]); z = math.atan2(R[1, 0], R[0, 0])
    cands = [(x, y, z), (x + math.pi, math.pi - y, z + math.pi)]
    best = None
    for c in cands:
        c = [ci + 2*math.pi*round((p - ci) / (2*math.pi)) for ci, p in zip(c, prev)]
        dist = sum((ci - p) ** 2 for ci, p in zip(c, prev))
        if best is None or dist < best[0]: best = (dist, c)
    return best[1]

def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def build(base_path, donor_path, out_path, new_name, particle_donor, takeoff, land, blend_in, blend_out, lift, extra=0.0, stand_hip=0.94):
    d = load(base_path); g = load(donor_path)
    P = fskas(d)[0]; G = fskas(g)[0]
    asrc, adst = anchors(g, d)
    W = warper(asrc, adst); Winv = warper(adst, asrc)
    dur = u32(d, P.o + 0x40)
    gb = {b.name: b for b in G.bones}
    # donor root drift between take-off and landing (Loc_C_Trans translation), to bend back onto the saddle
    root = gb['Loc_C_Trans']
    r0 = comps(g, root, takeoff); r1 = comps(g, root, land)
    drift = np.array([r1[0x10] - r0[0x10], 0.0, r1[0x18] - r0[0x18]])
    t_in0, t_in1 = W(blend_in[0]), W(blend_in[1]); t_out0, t_out1 = W(blend_out[0]), W(blend_out[1])
    frames = [float(f) for f in range(0, dur + 1)]
    # the saddle moves (the pegasus rises during its crit): follow the seated rider's hip height
    from fk import local as _loc
    pbm = {b.name: b for b in P.bones}
    def seat_y(f):
        Rm = np.eye(3); T = np.zeros(3)
        for nm in ('Loc_C_Trans', 'Jnt_C_Hip'):
            r, t = _loc(d, pbm[nm], f); T = T + Rm @ t; Rm = Rm @ r
        return T[1]
    SY = {f: seat_y(f) for f in frames}
    wa, wb = W(takeoff), W(land)
    def bump(f):
        if f <= wa or f >= wb: return 0.0
        u = (f - wa) / (wb - wa); return smooth(u / 0.2) * smooth((1 - u) / 0.2)
    bake = {}
    for b in P.bones:
        if any(k in b.name for k in KEEP) or b.name not in gb: continue
        s = gb[b.name]
        S = {t: [] for t in (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18, 0x20, 0x24, 0x28)}
        prev = None
        for f in frames:
            w = smooth((f - t_in0) / (t_in1 - t_in0)) * (1 - smooth((f - t_out0) / (t_out1 - t_out0)))
            a = comps(d, b, f)
            gf = Winv(f); c = comps(g, s, gf)
            if b.name in ('Loc_C_Trans', 'Jnt_C_Hip'):
                # the game may ignore root (Loc_C_Trans) translation (root motion): carry the donor root's
                # translation, the drift correction and the lift in the hip instead, expressed in the root's frame
                rc = comps(g, root, gf)
                u = min(1, max(0, (gf - takeoff) / (land - takeoff)))
                off = np.array([rc[0x10] - u * drift[0],
                                rc[0x14] + ((SY[f] - stand_hip) if lift is None else lift) + extra * bump(f),
                                rc[0x18] - u * drift[2]])
                if b.name == 'Loc_C_Trans':
                    c[0x10] = c[0x14] = c[0x18] = 0.0
                else:
                    from fk import euler as _eu
                    Rr = _eu(rc[0x20], rc[0x24], rc[0x28])
                    loc = Rr.T @ off
                    c[0x10] += loc[0]; c[0x14] += loc[1]; c[0x18] += loc[2]
            for t in (0x04, 0x08, 0x0c, 0x10, 0x14, 0x18): S[t].append(a[t] * (1 - w) + c[t] * w)
            qa = e2q(a[0x20], a[0x24], a[0x28]); qc = e2q(c[0x20], c[0x24], c[0x28])
            e = m2e(q2m(slerp(qa, qc, w)), prev if prev else (a[0x20], a[0x24], a[0x28]))
            prev = e
            for t, v in zip((0x20, 0x24, 0x28), e): S[t].append(v)
        curves = []; base = []
        for t in (0x04, 0x08, 0x0c): base.append(S[t][0])
        for t in (0x20, 0x24, 0x28): base.append(S[t][0])
        base.append(1.0)
        for t in (0x10, 0x14, 0x18): base.append(S[t][0])
        flags = 0x38
        bit = {0x04: 6, 0x08: 7, 0x0c: 8, 0x20: 9, 0x24: 10, 0x28: 11, 0x10: 13, 0x14: 14, 0x18: 15}
        for t in (0x04, 0x08, 0x0c, 0x20, 0x24, 0x28, 0x10, 0x14, 0x18):     # curve order = flag bit order
            if max(S[t]) - min(S[t]) > 1e-5:
                flags |= 1 << bit[t]; curves.append((t, frames, S[t]))
        scale_one = all(abs(v - 1) < 1e-5 for t in (0x04, 0x08, 0x0c) for v in S[t])
        rot_zero = all(abs(v) < 1e-6 for t in (0x20, 0x24, 0x28) for v in S[t])
        tr_zero = all(abs(v) < 1e-6 for t in (0x10, 0x14, 0x18) for v in S[t])
        upper = ((b.flags >> 23) & 1) | (6 if scale_one else 0) | (8 if rot_zero else 0) | (16 if tr_zero else 0)
        bake[b.name] = dict(flags=flags | (upper << 23), base=base, curves=curves)
    info = splice(base_path, donor_path, out_path, new_name, carry_particles=True, particle_donor=particle_donor, bake=bake)
    info.update(windows=((t_in0, t_in1), (t_out0, t_out1)), drift=drift.tolist(), baked=len(bake))
    return info
