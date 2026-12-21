"""Second preview of Kalla's A B C E ideas. Reads the exported model, changes nothing in it.

A  (dropped by the owner; kept here only as the record of the second try) narrower, thinner crossed cords in the teal of her arm coils; the ends tuck under the
   chest flower and the belt, clear of the gold stem on her right side
B  a real gold trim cord along the hem of the back ruffle, skinned to the ruffle's cloth
C  the skirt fade from kalla_abce, a little deeper and stronger
E  the bodice veins from kalla_abce, unchanged

python3 kalla_abce2.py export/CD_x07 kmotion2.npz out_dir
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import kalla_abce as A
from kalla_silhouette import shells


def tube(paths, R, k, src_p, src_W, M, near=12, sigma=.012, faces=None):
    """Round cords along the paths. Every ring shares one set of skin weights, blended
    over the nearby source vertices, so a cord stays round and stretches smoothly."""
    T = cKDTree(src_p); P, F, mids = [], [], []
    for c in paths:
        tang = np.gradient(c, axis=0); tang /= np.linalg.norm(tang, axis=1)[:, None]
        up = np.where(abs(tang[:, 2:3]) > .9, [[1, 0, 0.]], [[0, 0, 1.]]); ref = np.cross(tang, up); ref /= np.linalg.norm(ref, axis=1)[:, None]; ref2 = np.cross(tang, ref)
        base = sum(len(x) for x in P)
        a = 2*np.pi*np.arange(k)/k; ring = c[:, None]+R*(np.cos(a)[None, :, None]*ref[:, None]+np.sin(a)[None, :, None]*ref2[:, None])
        P.append(ring.reshape(-1, 3)); mids.append(np.repeat(c, k, 0))
        for i in range(len(c)-1):
            for j in range(k):
                a0, a1, b0, b1 = base+i*k+j, base+i*k+(j+1) % k, base+(i+1)*k+j, base+(i+1)*k+(j+1) % k; F += [[a0, b0, a1], [a1, b0, b1]]
    P = np.concatenate(P); F = np.array(F); mids = np.concatenate(mids)
    if faces is None:
        d, i = T.query(mids, near); w = np.exp(-(d/sigma)**2); w /= w.sum(1)[:, None]; W = np.einsum('nk,nkb->nb', w, src_W[i])
    else:
        # Pin each ring to the closest point of the cloth surface: the weights of that point, by barycentric blend.
        bw = np.random.default_rng(1).dirichlet((1, 1, 1), 40); S = np.einsum('sk,tkd->tsd', bw, src_p[faces]).reshape(-1, 3)
        _, i = cKDTree(S).query(mids); t, sidx = np.divmod(i, len(bw)); W = np.einsum('nk,nkb->nb', bw[sidx], src_W[faces[t]])
    posed = np.einsum('ekij,nk,nj->eni', M, W, np.c_[P, np.ones(len(P))], optimize=True)[:, :, :3]
    tube.rest = P, W
    return posed.astype('f4'), F


def uv_of(part, rgb, img, where):
    tu = (part['uv'] % 1*img.shape[0]).astype(int); col = img[tu[:, 1], tu[:, 0]].astype(int)
    s = np.flatnonzero((abs(col-rgb).sum(1) < 24) & where(part['p'])); assert len(s) > 20, (rgb, len(s))
    return part['uv'][s[np.argmin(abs(col[s]-rgb).sum(1))]]


def laces(parts, m, src):
    body = parts[0]; p = body['p'].astype(float); fb = body['f']; base = np.asarray(Image.open(src/'Kalla_Base.png').convert('RGB'))
    U = uv_of(parts[4], [37, 125, 118], base, lambda q: abs(q[:, 0]) > .19)          # the teal of her arm coils
    A_, B_, C_ = p[fb[:, 0]], p[fb[:, 1]], p[fb[:, 2]]; e1, e2 = B_-A_, C_-A_
    def hit(x, y):
        o = np.array([x, y, 1.]); dv = np.array([0, 0, -1.]); h = np.cross(dv, e2); a = (e1*h).sum(1); ok = abs(a) > 1e-12
        fq = np.where(ok, 1/np.where(ok, a, 1), 0); sv = o-A_; u = fq*(sv*h).sum(1); q = np.cross(sv, e1); v = fq*(q@dv); t = fq*(e2*q).sum(1)
        good = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0); i = np.flatnonzero(good)[np.argmin(t[good])]
        nn = np.cross(e1[i], e2[i]); nn /= np.linalg.norm(nn); return o+dv*t[i], nn*np.sign(nn[2])
    def path(a, b):
        return np.array([q+nn*.0026 for q, nn in (hit(x, y) for x, y in a+(b-a)*np.linspace(0, 1, 36)[:, None])])
    # Tops tuck under the chest flower, bottoms under the belt; her right top end stays left of the gold stem.
    paths = [path(np.array([.052, 1.122]), np.array([-.046, 1.028])), path(np.array([-.049, 1.122]), np.array([.05, 1.028]))]
    posed, F = tube(paths, .0013, 6, p, body['W'], m['M'], near=16, sigma=.02)
    return dict(p=posed, f=F, uv=np.tile(U, (posed.shape[1], 1)), layer=1, keys=np.array([str(x) for x in m['keys']]))


def trim(parts, m, src):
    d = parts[1]; p = d['p'].astype(float); f = d['f']; g = shells(p, f)[f[:, 0]]; cnt = np.bincount(g)
    rmask = g == np.flatnonzero(cnt == A.RUFFLE)[0]; rf = np.unique(f[rmask])
    # Trace the hem as it is seen from behind: in each column, the lowest visible ruffle pixel.
    sys.path.insert(0, str(Path('/home/claude/deliver195/native12/kalla-tier'))); from ras import raster
    P_, F_, own = [], [], []; n = 0
    for j, z in enumerate(parts):
        P_.append(z['p'].astype(float)); F_.append(z['f']+n); own += [j]*len(z['f']); n += len(z['p'])
    allp = np.concatenate(P_); allf = np.vstack(F_); isr = np.zeros(len(allf), bool); off = sum(len(z['p']) for z in parts[:1])
    first = sum(len(z['f']) for z in parts[:1]); isr[first:first+len(f)] = rmask
    box = (-.2, .2, .8, 1.06); ppm = 1500
    Z, ID, _ = raster(dict(p=allp[None], f=allf, uv=np.zeros((len(allp), 2))), 0, 180, box, ppm)
    pts = []
    for col in range(0, ID.shape[1], 6):
        rows = np.flatnonzero((ID[:, col] >= 0) & isr[np.maximum(ID[:, col], 0)])
        if not len(rows): continue
        r_ = rows.max()
        below = ID[r_+1:r_+5, col]; below = below[below >= 0]
        if len(below) and (np.array(own)[below] == 6).any(): continue     # a hip plate hides the edge here
        cx = box[0]+(col+.5)/ppm; y = box[3]-(r_+.5)/ppm; dep = Z[r_, col]
        pts.append([-cx, y+.0008, -dep])            # yaw 180: x = -c, z = -depth
    c = np.array(pts); c[:, 1] = np.array([np.median(c[max(0, i-2):i+3, 1]) for i in range(len(c))]); c[:, 2] = np.array([np.median(c[max(0, i-2):i+3, 2]) for i in range(len(c))])
    c[:, 2] -= .0014                                 # sit just outside the cloth
    img = np.asarray(Image.open(src/'Kalla_Base.png').convert('RGB'))
    U = uv_of(parts[4], [171, 134, 88], img, lambda q_: q_[:, 2] > 0)               # the gold of her belt fittings
    posed, F = tube([c], .0015, 6, p, d['W'], m['M'], faces=f[rmask])
    return dict(p=posed, f=F, uv=np.tile(U, (posed.shape[1], 1)), layer=1, keys=np.array([str(x) for x in m['keys']])), len(c)


def main(src, motion, to):
    A.SRC = src; m, parts = A.load(src, motion); to.mkdir(exist_ok=True, parents=True)
    L = laces(parts, m, src); np.savez(to/'laces.npz', **L); print('A laces triangles', len(L['f']))
    T, n = trim(parts, m, src); np.savez(to/'trim.npz', **T); print('B trim triangles', len(T['f']), 'hem points', n)
    A.FADE[:] = [.24, .9]
    for v in ('ce', 'c', 'e'):
        img, log = A.paint(parts, src, v); dd = to/v; dd.mkdir(exist_ok=True); Image.fromarray(img).save(dd/'Kalla_BC.png'); print(v, log)


if __name__ == '__main__': main(*(Path(a) for a in sys.argv[1:4]))
