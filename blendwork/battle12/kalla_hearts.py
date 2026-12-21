"""Preview of the CD_007 heart leaves on Kalla's battle outfit. Reads the export and changes nothing in it.

python3 kalla_hearts.py export/CD_x07 kmotion2.npz out_dir
Writes hearts.npz (bind and posed points, faces, uv, part) and prints the triangle count and seating.
"""
import sys, json
from pathlib import Path
import numpy as np
R = Path('/home/claude')
sys.path[:0] = [str(R/'native12'), str(R/'blendwork/battle12'), str(R/'deliver195/native12/kalla-tier')]

# option, center x and y, leaf length in mm, view the leaf faces (yaw), roll of the tip, source piece, clearance
HEART, LEAF, BUD = (-.016, .543, .103), (.075, .697, .101), (-.009, .637, .116)      # centers of the pieces on CD_007
FRONT = [(1, -64, 1104, 50, -30, -24, HEART, 2.5), (1, -87, 1064, 42, -40, -10, HEART, 3.5), (1, -78, 1026, 34, -30, 14, HEART, 3),
         (1, -84, 1088, 22, -40, -62, LEAF, 1), (1, -66, 1076, 22, -35, 58, BUD, 1),
         (1, -98, 1042, 19, -45, -58, BUD, 1), (1, -64, 1046, 20, -30, 62, LEAF, 1)]
BACK = [(2, s*x, y, 64, 180-s*t, s*r, HEART, 2.5) for s in (-1, 1) for x, y, t, r in ((43, 973, 8, 10), (104, 988, 25, 22))]


def source():
    from battle_fit12 import archive, B
    from kalla_silhouette import shells
    p, u, f = next((p, u, f) for n, p, u, f, a in B.bfres_shapes(archive('007')) if n.startswith('CD_007_Dress'))
    g = shells(p.astype(float), f)
    out = {}
    for k in (HEART, LEAF, BUD):
        ids = np.unique(g[f[:, 0]]); mid = np.array([p[np.unique(f[g[f[:, 0]] == i])].mean(0) for i in ids]) if k == HEART else mid
        far = np.linalg.norm(mid-k, axis=1); assert far.min() < .002, (k, far.min()); t = f[g[f[:, 0]] == ids[far.argmin()]]
        v, r = np.unique(t, return_inverse=True); q, w, t = p[v].astype(float), u[v]*2048, r.reshape(-1, 3)
        # The backs share a small flat island at the lower right, so take the axes from the painted face.
        a = q[t]; b = w[t]; e1 = b[:, 1]-b[:, 0]; e2 = b[:, 2]-b[:, 0]
        area = abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]); c2 = b.mean(1)
        front = ~np.any([(c2[:, 0] > x0) & (c2[:, 1] > y0) & (c2[:, 1] < y1) for x0, y0, y1 in ((1186, 133, 192), (1167, 266, 334), (1183, 374, 432))], axis=0)
        s = np.unique(t[front & (area > 1)])
        A = np.c_[w[s]-w[s].mean(0), np.ones(len(s))]; M = np.linalg.lstsq(A, q[s], rcond=None)[0]
        right = M[0]/np.linalg.norm(M[0]); down = M[1]-right*(M[1]@right); down /= np.linalg.norm(down)
        n = np.cross(right, -down); c = q[s].mean(0); l = np.c_[(q-c)@right, (q-c)@-down, (q-c)@n]
        fn = np.cross(l[t][:, 1]-l[t][:, 0], l[t][:, 2]-l[t][:, 0])[front, 2].sum()
        if fn < 0: l[:, [0, 2]] *= -1       # mirrored island: turn the painted side outwards
        l[:, :2] -= (l[s, :2].max(0)+l[s, :2].min(0))/2; l /= np.ptp(l[s, 1])
        out[k] = l, t, u[v]; print('source', k, len(t), 'triangles, width/length', np.ptp(l[s, 0]).round(2), 'relief', np.ptp(l[:, 2]).round(2), 'facing', round(float(fn), 6))
    return out


def build(src, motion):
    m = np.load(motion); bones = list(m['bones']); parts = json.loads((src/'parts.json').read_text()); P, F, O, W = [], [], [], []; n = 0
    for j, pt in enumerate(parts):
        z = np.load(src/f'{j}.0.npz'); ix = np.array([bones.index(b) if b in bones else -1 for b in pt['groups']])[z['i']]
        w = np.zeros((len(z['p']), len(bones))); np.add.at(w, (np.arange(len(ix))[:, None], ix), z['w'])
        P.append(z['p'].astype(float)); F.append(z['f']+n); O += [j]*len(z['f']); W.append(w); n += len(z['p'])
    p, f, o, W = np.concatenate(P), np.vstack(F), np.array(O), np.vstack(W)
    from ras import raster
    maps = {}; lib = source(); out = []
    z = dict(p=p[None], f=f, uv=np.zeros((len(p), 2)))
    for opt, x, y, size, yaw, roll, kind, gap in FRONT+BACK:
        a = np.radians(yaw); box = (-.25, .25, .85, 1.25); ppm = 1500
        if yaw not in maps: maps[yaw] = raster(z, 0, yaw, box, ppm, only=~np.isin(o, [3]))
        Z, ID, _ = maps[yaw]
        l, t, uv = lib[kind]; q = l*size/1000
        r = np.radians(roll); q = np.c_[q[:, 0]*np.cos(r)-q[:, 1]*np.sin(r), q[:, 0]*np.sin(r)+q[:, 1]*np.cos(r), q[:, 2]]
        # x, y are the seen position; find the surface there along the view the leaf faces.
        yy = y/1000; row = Z[int((box[3]-yy)*ppm)]; cs = box[0]+(np.arange(len(row))+.5)/ppm; X = cs*np.cos(a)+row*np.sin(a); X[(row < -1) | ((row*np.cos(a)-cs*np.sin(a) > 0) != (opt == 1))] = 9
        c = cs[abs(X-x/1000).argmin()]; assert abs(X-x/1000).min() < .010, (x, y, abs(X-x/1000).min())
        px = ((c+q[:, 0]-box[0])*ppm).astype(int); py = ((box[3]-yy-q[:, 1])*ppm).astype(int)
        gy, gx = np.mgrid[py.min():py.max()+1:2, px.min():px.max()+1:2]; h = Z[gy, gx]; mid = Z[int((box[3]-yy)*ppm), int((c-box[0])*ppm)]
        ok = abs(h-mid) < .03; u = np.c_[gx[ok], gy[ok]].astype(float); hh = h[ok]
        s0, s1 = box[0]+(u[:, 0]+.5)/ppm-c, box[3]-(u[:, 1]+.5)/ppm-yy
        B_ = lambda a_, b_: np.c_[np.ones(len(a_)), a_, b_, a_*a_]
        co = np.linalg.lstsq(B_(s0, s1), hh, rcond=None)[0]
        if abs(co[3]) > 4: co[3] = 4*np.sign(co[3]); co[:3] = np.linalg.lstsq(B_(s0, s1)[:, :3], hh-co[3]*s0**2, rcond=None)[0]
        base = B_(q[:, 0], q[:, 1])@co
        from scipy.spatial import ConvexHull
        eq = ConvexHull(q[:, :2]).equations; inside = (np.c_[s0, s1]@eq[:, :2].T+eq[:, 2] <= 0).all(1)
        lift = np.quantile((hh-B_(s0, s1)@co)[inside], .97)+gap/1000
        dep = base+q[:, 2]-l[:, 2].min()*size/1000*.5+lift; cc = c+q[:, 0]
        pts = np.c_[cc*np.cos(a)+dep*np.sin(a), yy+q[:, 1], -cc*np.sin(a)+dep*np.cos(a)]
        # One set of weights for the whole leaf keeps it rigid in motion.
        near = np.isin(o, [1]); vs = np.unique(f[near]); d = np.linalg.norm(p[vs]-pts.mean(0), axis=1); k = np.argsort(d)[:12]
        w = W[vs[k]].mean(0); top = np.argsort(-w)[:4]; ww = np.zeros(len(w)); ww[top] = w[top]/w[top].sum()
        out.append((opt, kind, pts, t, uv, ww)); print('option', opt, {HEART: 'heart', LEAF: 'dark', BUD: 'dark'}[kind], 'at', pts.mean(0).round(3), 'lift mm', round(lift*1000, 1), 'bones', [(bones[b], round(float(ww[b]), 2)) for b in top if ww[b] > .02])
    return p, f, o, W, m, out


def main(src, motion, to):
    p, f, o, W, m, out = build(src, motion); n = 0; P, F, U, A, G = [], [], [], [], []
    M = m['M']; keys = [str(k) for k in m['keys']]
    for i, (opt, kind, q, t, uv, w) in enumerate(out):
        T = np.einsum('ekij,k->eij', M, w); P.append(np.einsum('eij,nj->eni', T, np.c_[q, np.ones(len(q))])[:, :, :3]); F.append(t+n); U.append(uv); A += [opt]*len(t); G += [i]*len(t); n += len(q)
    A = np.array(A); np.savez(to/'hearts.npz', p=np.concatenate(P, 1).astype('f4'), f=np.vstack(F), uv=np.vstack(U), opt=A, leaf=np.array(G), keys=keys)
    print('triangles option 1:', (A == 1).sum(), 'option 2:', (A == 2).sum(), 'total', len(A), 'on', len(f))


if __name__ == '__main__': main(*(Path(a) for a in sys.argv[1:4]))
