"""Owner 2026-12-08: "Dyan face clips into his neck piece of his outfit". His own outfit CD_133 has a high stiff collar (no hideable
parts, weighted to the chest), made for his story animations. With the shared male battle / hub animations his chin and jaw go
into the front panel and the two front wires (checked by posing the game's models with the game's clips).
Change: the front of the collar is lowered by up to 3.5 cm and moved out from the neck by up to 1.5 cm: full effect above y 1.595
and z > 0.03, nothing below y 1.49, behind z -0.09 or beyond |x| 0.24. Positions, normals and tangents of CD_133_Dress and
ShadowModel only; the skin, weights, textures and every other byte are the game's. All LODs share these vertices.
The same model is used in his story scenes. Built from the game dump each time (idempotent)."""
import sys, struct, numpy as np
sys.path.insert(0, '/home/claude/p1rec')
from bfresw import zread, zwrite, bfres_shapes, sstr, Q, I, H
SRC = '/mnt/user-data/uploads/131072/romfs/Character/CD/133/CD_133.bfres.zst'
DST = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/133/CD_133.bfres.zst'
DOWN, OUT, Y0, Y1, AX = .035, .015, 1.49, 1.595, -.0128
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def weight(p): x, y, z = p.T; return smooth(y, Y0, Y1) * smooth(z, -.09, .03) * (1 - smooth(np.abs(x), .17, .24))
def field(p):
    x, y, z = p.T; w = weight(p); r = np.hypot(x, z - AX) + 1e-9; q = p.copy()
    q[:, 1] -= DOWN * w; q[:, 0] += OUT * w * x / r; q[:, 2] += OUT * w * (z - AX) / r; return q
def jac(p, h=1e-4): return np.stack([(field(p + h * e) - field(p - h * e)) / (2 * h) for e in np.eye(3)], -1)
def unpack(u):
    v = np.stack([(u >> s) & 0x3ff for s in (0, 10, 20)], -1).astype(int); v[v > 511] -= 1024; return np.maximum(v / 511., -1)
def pack(v, u):
    v = np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 511).astype(int) & 0x3ff
    return (v[:, 0] | v[:, 1] << 10 | v[:, 2] << 20).astype(np.uint32) | (u & 0xc0000000)
d0 = zread(SRC); d = bytearray(d0); base = Q(d, Q(d, 0xb0) + 8); md = Q(d, 0x28); done = []; touched = set()
for si in range(H(d, md + 0x6a)):
    o = Q(d, md + 0x28) + 0x60 * si; name = sstr(d, Q(d, o + 8)).decode()
    if name not in ('CD_133_Dress__Mat_Dress', 'ShadowModel__Mat_Dress'): continue
    v = Q(d, o + 0x10); nb = d[v + 0x4d]; nv = I(d, v + 0x50); starts = []; p = base + I(d, v + 0x48)
    st = [I(d, Q(d, v + 0x38) + 0x10 * k) for k in range(nb)]
    for k in range(nb): starts.append(p); p = (p + I(d, Q(d, v + 0x30) + 0x10 * k) + 7) & ~7
    at = {}
    for k in range(d[v + 0x4c]):
        a = Q(d, v + 8) + 0x10 * k; at[sstr(d, Q(d, a)).decode()] = (struct.unpack_from('>H', d, a + 8)[0], starts[d[a + 0xe]] + H(d, a + 0xc), st[d[a + 0xe]])
    assert at['_p0'][0] == 0x518 and at['_n0'][0] == at['_t0'][0] == 0x20e
    get = lambda n, c, t: np.array([np.frombuffer(d0, t, c, at[n][1] + at[n][2] * i) for i in range(nv)])
    P = get('_p0', 3, '<f4').astype(float); hit = np.nonzero(weight(P) > 1e-4)[0]; J = jac(P[hit]); assert np.linalg.det(J).min() > .2, np.linalg.det(J).min()
    nN, nT = get('_n0', 1, '<u4')[hit, 0], get('_t0', 1, '<u4')[hit, 0]
    N = pack(np.einsum('nji,nj->ni', np.linalg.inv(J), unpack(nN)), nN); T = pack(np.einsum('nij,nj->ni', J, unpack(nT)), nT); W = field(P[hit])
    for j, i in enumerate(hit):
        for n, b in (('_p0', struct.pack('<3f', *W[j])), ('_n0', struct.pack('<I', N[j])), ('_t0', struct.pack('<I', T[j]))):
            a = at[n][1] + at[n][2] * int(i); d[a:a + len(b)] = b; touched.update(range(a, a + len(b)))
    done.append((name, len(hit), 'of', nv, 'max move %.4f' % np.linalg.norm(W - P[hit], axis=1).max(), 'unit normals', np.linalg.norm(unpack(nN), axis=1).min().round(3)))
assert len(done) == 2 and len(d) == len(d0)
df = np.nonzero(np.frombuffer(bytes(d), np.uint8) != np.frombuffer(d0, np.uint8))[0]; assert set(df.tolist()) <= touched
for (a, b) in zip(bfres_shapes(d0), bfres_shapes(bytes(d))):
    assert a[0] == b[0] and (a[3] == b[3]).all() and (a[0] in [x[0] for x in done] or (a[1] == b[1]).all())
zwrite(DST, d); print(done, 'bytes changed', len(df))
