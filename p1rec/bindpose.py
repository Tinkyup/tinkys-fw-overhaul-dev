"""Bind-pose world matrices of a model's bones (name -> 4x4), from the parent-relative transforms in the skeleton."""
import sys, numpy as np
sys.path.insert(0, '/home/claude/capework')
import skl
def world(d):
    bs, _, _ = skl.bones(bytearray(d)); W = []
    for b in bs:
        assert b['flags'] & 0x1000, b['name']          # Euler rotation
        cx, cy, cz = np.cos(b['r'][:3]); sx, sy, sz = np.sin(b['r'][:3]); T = np.eye(4)
        T[:3, :3] = np.array([[cz*cy, cz*sy*sx - sz*cx, cz*sy*cx + sz*sx], [sz*cy, sz*sy*sx + cz*cx, sz*sy*cx - cz*sx], [-sy, cy*sx, cy*cx]]) * np.array(b['s']); T[:3, 3] = b['t']
        W.append(T if b['parent'] == 0xffff else W[b['parent']] @ T)
    return {b['name']: w for b, w in zip(bs, W)}
