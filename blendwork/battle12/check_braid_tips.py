"""Check battle braid tips against the posed chest in Spine2 space."""
import json
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

hair, dress, samples = map(Path, sys.argv[sys.argv.index('--') + 1:])
h = np.load(hair)
p, f = h['p'], h['f']
tip = (p[:, 1] < 1.26) & (p[:, 2] > .119)
tri = f[tip[f].all(1)]
assert len(tri) == 632 and (h['_i0'][np.unique(tri), 0] == 0).all()
tree = BVHTree.FromPolygons(p.tolist(), tri.tolist(), all_triangles=True)
a = np.load(dress/'1.0.npz')
m = np.load(samples)
bones = list(m['bones'])
groups = json.loads((dress/'parts.json').read_text())[1]['groups']
p, f = a['p'], a['f']
area = (p[:, 1] > 1.15) & (p[:, 1] < 1.30) & (p[:, 2] > .07)
idx, faces = np.unique(f[area[f].any(1)], return_inverse=True)
faces = faces.reshape(-1, 3).tolist()
weights = a['w'][idx]
j = np.array([bones.index(n) if n in bones else -1 for n in groups])[a['i'][idx]]
assert (j[weights > 0] >= 0).all()
spine = bones.index('Jnt_C_Spine2')
fail = []
for key, pose in zip(m['keys'], m['M']):
    q = np.einsum('nkij,nk,nj->ni', (np.linalg.inv(pose[spine]) @ pose)[j],
                  weights, np.c_[p[idx], np.ones(len(idx))])
    hits = tree.overlap(BVHTree.FromPolygons(q[:, :3].tolist(), faces, all_triangles=True))
    if hits:
        fail.append((key, len(hits)))
print(len(tri), 'tip triangles,', len(m['keys']), 'poses,', len(fail), 'contacts', fail[:5])
assert not fail
