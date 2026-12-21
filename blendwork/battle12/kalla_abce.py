"""Preview of four ideas for Kalla's battle outfit. Reads the exported model, changes nothing in it.

A  thin dark cords crossed over the bare midriff, ends tucked under the bandeau and the belt
B  thin gold edge along the bottom of the back ruffle
C  the long skirt darkens towards its top, into the deep teal above it
E  fine leaf veins, slightly lighter teal, on the sides and back of the corset

python3 kalla_abce.py export/CD_x07 kmotion2.npz out_dir
Writes, per variant (abce, a, b, c, e), Kalla_BC.png and Kalla_Base.png, plus laces.npz.
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from kalla_silhouette import shells

RUFFLE, TRAIN, CORSET = 1942, 3307, 1110   # face counts of these pieces in part 1 (dress); each count is unique there
GOLD = np.array([214, 171, 98.])
FADE = [.2, .8]                            # depth of the skirt fade in metres, and its strength
DEEP = np.array([52, 109, 112.])


def load(src, motion):
    m = np.load(motion); bones = list(m['bones']); parts = json.loads((src/'parts.json').read_text()); out = []
    for j, pt in enumerate(parts):
        z = dict(np.load(src/f'{j}.0.npz')); ix = np.array([bones.index(b) if b in bones else -1 for b in pt['groups']])[z['i']]
        W = np.zeros((len(z['p']), len(bones))); np.add.at(W, (np.arange(len(ix))[:, None], ix), z['w']); z['W'] = W; z['layer'] = int('Personal' in pt['material']); z['skin'] = 'base' in pt['material']; out.append(z)
    return m, out


def texel_faces(p, f, uv, faces, fn, img, other):
    """Rasterise faces in texture space; fn(points, colours) -> (new colours, mask)."""
    H = img.shape[0]; done = 0
    for t in faces:
        a = uv[f[t]] % 1 * H; lo = np.floor(a.min(0)).astype(int); hi = np.ceil(a.max(0)).astype(int)+1
        if (hi-lo).prod() > 250000: continue
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0])+.5, np.arange(lo[1], hi[1])+.5); A = np.array([[a[1, 0]-a[0, 0], a[2, 0]-a[0, 0]], [a[1, 1]-a[0, 1], a[2, 1]-a[0, 1]]])
        if abs(np.linalg.det(A)) < 1e-9: continue
        b = np.linalg.solve(A, np.stack([xs.ravel()-a[0, 0], ys.ravel()-a[0, 1]])); w = np.c_[1-b.sum(0), b[0], b[1]]; ok = (w > -1e-4).all(1)
        X = (xs.ravel()[ok]).astype(int) % H; Y = (ys.ravel()[ok]).astype(int) % H; keep = ~other[Y, X]; X, Y = X[keep], Y[keep]
        if not len(X): continue
        P = w[ok][keep] @ p[f[t]]; col, msk = fn(P, img[Y, X]); img[Y[msk], X[msk]] = col[msk]; done += msk.sum()
    return done


def owners(p, f, uv, faces, H):
    m = np.zeros((H, H), bool)
    for t in faces:
        a = uv[f[t]] % 1 * H; lo = np.floor(a.min(0)).astype(int); hi = np.ceil(a.max(0)).astype(int)+1
        if (hi-lo).prod() > 250000: continue
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0])+.5, np.arange(lo[1], hi[1])+.5); A = np.array([[a[1, 0]-a[0, 0], a[2, 0]-a[0, 0]], [a[1, 1]-a[0, 1], a[2, 1]-a[0, 1]]])
        if abs(np.linalg.det(A)) < 1e-9: continue
        b = np.linalg.solve(A, np.stack([xs.ravel()-a[0, 0], ys.ravel()-a[0, 1]])); ok = (b.min(0) > -1e-4) & (b.sum(0) < 1+1e-4)
        m[(ys.ravel()[ok]).astype(int) % H, (xs.ravel()[ok]).astype(int) % H] = True
    return m


def paint(parts, src, which):
    dress = parts[1]; p, f, uv = dress['p'].astype(float), dress['f'], dress['uv']
    g = shells(p, f)[f[:, 0]]; cnt = np.bincount(g)
    sh = {}
    for k in (RUFFLE, TRAIN, CORSET):
        ids = np.flatnonzero(cnt == k); assert len(ids) == 1, (k, ids); sh[k] = np.flatnonzero(g == ids[0])
    img = np.asarray(Image.open(src/'Kalla_BC.png').convert('RGB')).astype(float); H = img.shape[0]; log = {}
    rest = np.setdiff1d(np.arange(len(f)), np.concatenate(list(sh.values())))
    # Texels that any other face of the same texture uses stay as they are.
    other = owners(p, f, uv, rest, H)
    for j, z in enumerate(parts):
        if j != 1 and z["layer"] == 0 and not z["skin"]:   # skin parts use the separate skin texture
            other |= owners(z['p'].astype(float), z['f'], z['uv'], range(len(z['f'])), H)
    if 'b' in which:
        # The visible lower edge is partly a fold, so trace it as seen: the lowest ruffle point in each view column.
        F = f[sh[RUFFLE]]; S = []
        for yaw in range(120, 241, 15):
            a_ = np.radians(yaw); c = p[:, 0]*np.cos(a_)-p[:, 2]*np.sin(a_); dep = p[:, 0]*np.sin(a_)+p[:, 2]*np.cos(a_)
            # every front-facing ruffle triangle, sampled densely
            w = np.random.default_rng(0).dirichlet((1, 1, 1), 24); Q = np.einsum('sk,tkd->tsd', w, p[F]).reshape(-1, 3)
            qc = Q[:, 0]*np.cos(a_)-Q[:, 2]*np.sin(a_); qd = Q[:, 0]*np.sin(a_)+Q[:, 2]*np.cos(a_)
            col = np.round(qc/.002).astype(int); order = np.lexsort((Q[:, 1], col)); first = np.r_[True, col[order][1:] != col[order][:-1]]
            low = order[first]; keep = (qd[low] > np.quantile(qd, .35)) & (Q[low, 1] > .83) & (Q[low, 1] < 1.0)
            S.append(Q[low[keep]])
        S = np.concatenate(S); S = S[S[:, 2] < -.02]; T = cKDTree(S); bottom = S
        def gold(P, C):
            d = T.query(P)[0]; m = d < .0042; lum = C.mean(1)/95; return np.clip(GOLD*np.clip(lum, .75, 1.25)[:, None], 0, 255), m
        log['B gold texels'] = texel_faces(p, f, uv, sh[RUFFLE], gold, img, other); log['B outline points'] = len(bottom)
    if 'c' in which:
        q = p[np.unique(f[sh[TRAIN]])]; th = np.round(np.degrees(np.arctan2(q[:, 0], q[:, 2]))/4).astype(int)
        raw = np.full(91, np.nan); [raw.__setitem__(k+45, q[th == k, 1].max()) for k in np.unique(th)]
        sm = np.array([np.nanmedian(np.take(raw, range(i-3, i+4), mode='wrap')) for i in range(91)]); top = {k-45: sm[k] for k in range(91)}
        def fade(P, C):
            b = np.round(np.degrees(np.arctan2(P[:, 0], P[:, 2]))/4); y0 = np.array([top.get(k, P[i, 1]) for i, k in enumerate(b)])
            w = np.clip((P[:, 1]-(y0-FADE[0]))/FADE[0], 0, 1)**1.8*FADE[1]; teal = ~((C[:, 0] > C[:, 2]+25) & (C[:, 0] > 120))          # everything but the gold stripes
            ratio = DEEP/np.array([163, 209, 197.]); return C*(1-w[:, None])+C*ratio*w[:, None], teal & (w > 0)
        log['C fade texels'] = texel_faces(p, f, uv, sh[TRAIN], fade, img, other)
    if 'e' in which:
        def veins(P, C):
            th = np.arctan2(P[:, 0], -P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); s = abs(th)*r; y = P[:, 1]
            side = abs(np.degrees(th)) < 115                       # back and sides, not the front panel
            Pd = .052; k = np.round((s-.026)/Pd); u = s-.026-k*Pd     # midribs every 5.2 cm of girth, symmetric about the spine
            d1 = abs(u); d2 = abs(((y-abs(u)*.9)/.014) % 1-.5)*.014/1.35
            line = (d1 < .0007) | ((d2 < .0006) & (abs(u) < .019) & (abs(u) > .002))
            teal = (C[:, 1] > C[:, 0]+20) & (C.mean(1) < 150)
            return np.clip(C*1.22+14, 0, 255), line & side & teal & (y > 1.0) & (y < 1.24)
        log['E vein texels'] = texel_faces(p, f, uv, sh[CORSET], veins, img, other)
    return img.round().clip(0, 255).astype('u1'), log


SRC = None


def laces(parts, m):
    body = parts[0]; p = body['p'].astype(float); n = body['n'].astype(float); T = cKDTree(p); fb = body['f']
    tie = parts[4]; img = np.asarray(Image.open(SRC/'Kalla_Base.png').convert('RGB')).astype(int); tu = (tie['uv'] % 1*img.shape[0]).astype(int); col = img[tu[:, 1], tu[:, 0]]
    cord = (abs(col-[48, 40, 64]).sum(1) < 30) & (tie['p'][:, 2] < -.05); assert cord.sum() > 50, cord.sum(); U = tie['uv'][cord][0]
    A_, B_, C_ = p[fb[:, 0]], p[fb[:, 1]], p[fb[:, 2]]
    def hit(x, y):
        """Front-most point of the skin under (x, y), with its face normal."""
        o = np.array([x, y, 1.]); dvec = np.array([0, 0, -1.]); e1, e2 = B_-A_, C_-A_; h = np.cross(dvec, e2); a = (e1*h).sum(1); ok = abs(a) > 1e-12
        fq = np.where(ok, 1/np.where(ok, a, 1), 0); sv = o-A_; u = fq*(sv*h).sum(1); q = np.cross(sv, e1); v = fq*(q@dvec); t = fq*(e2*q).sum(1)
        good = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0)
        if not good.any(): return hit(x*.97, y)
        i = np.flatnonzero(good)[np.argmin(t[good])]; nn = np.cross(e1[i], e2[i]); nn /= np.linalg.norm(nn)
        return o+dvec*t[i], nn*np.sign(nn[2])
    def path(a, b):
        out = []
        for x, y in a+(b-a)*np.linspace(0, 1, 48)[:, None]:
            q, nn = hit(x, y); out.append(q+nn*.0034)
        return np.array(out)
    paths = [path(np.array([.098, 1.142]), np.array([-.08, 1.03])), path(np.array([-.098, 1.142]), np.array([.08, 1.03]))]
    P, F, UVs, W = [], [], [], []; R = .0018; mids = []; k = 6
    for c in paths:
        tang = np.gradient(c, axis=0); tang /= np.linalg.norm(tang, axis=1)[:, None]; ref = np.cross(tang, [0, 0, 1.]); ref /= np.linalg.norm(ref, axis=1)[:, None]; ref2 = np.cross(tang, ref)
        base = len(np.concatenate(P)) if P else 0; mids += [x for x in c for _ in range(k)]
        for i in range(len(c)):
            for j in range(k):
                a = 2*np.pi*j/k; P.append([c[i]+R*(np.cos(a)*ref[i]+np.sin(a)*ref2[i])])
        for i in range(len(c)-1):
            for j in range(k):
                a0, a1, b0, b1 = base+i*k+j, base+i*k+(j+1) % k, base+(i+1)*k+j, base+(i+1)*k+(j+1) % k; F += [[a0, b0, a1], [a1, b0, b1]]
    P = np.concatenate(P); F = np.array(F)
    d, i = T.query(np.array(mids), 6); w = 1/(d+1e-4); w /= w.sum(1)[:, None]; Wv = np.einsum('nk,nkb->nb', w, body['W'][i])   # one set of weights per ring keeps the cord round
    posed = np.einsum('ekij,nk,nj->eni', m['M'], Wv, np.c_[P, np.ones(len(P))], optimize=True)[:, :, :3]
    return dict(p=posed.astype('f4'), f=F, uv=np.tile(U, (len(P), 1)), keys=np.array([str(x) for x in m['keys']])), len(F)


def main(src, motion, to):
    global SRC; SRC = src
    m, parts = load(src, motion); to.mkdir(exist_ok=True, parents=True)
    L, n = laces(parts, m); np.savez(to/'laces.npz', **L); print('A laces triangles', n, 'vertices', L['p'].shape[1])
    for v in ('abce', 'b', 'c', 'e'):
        img, log = paint(parts, src, v); d = to/v; d.mkdir(exist_ok=True); Image.fromarray(img).save(d/'Kalla_BC.png'); print(v, log)


if __name__ == '__main__': main(*(Path(a) for a in sys.argv[1:4]))
