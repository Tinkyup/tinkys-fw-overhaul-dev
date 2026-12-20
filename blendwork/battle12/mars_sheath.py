"""Fit the personal sheath to the flared battle trousers. Game axes, metres."""
import numpy as np


def hang(p, f, shadow=False):
    # Keep the blade straight from pommel to tip. Swing the tip away from
    # the thigh about the upper frog, and shift the hilt behind the forearm.
    p = np.asarray(p, dtype=np.float64)
    a = .078
    c, s = np.cos(a), np.sin(a)
    pivot = np.array([.21, 1., .02])
    out = (p - pivot) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    out += pivot + [.020, 0, -.012]
    tilt = -.075
    c, s = np.cos(tilt), np.sin(tilt)
    frog = np.array([.23, 1., .008])
    out = (out - frog) @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    out += frog + [0, 0, .004]
    if not shadow:
        # Only the small leather suspension loop follows the waist plate.
        # Locate its connected component separately for each original LOD.
        _, weld = np.unique(np.round(p, 5), axis=0, return_inverse=True)
        weld = weld.ravel()
        faces = weld[f]
        hit = np.zeros(len(p), bool)
        seed = np.argmin(np.linalg.norm(p - [.186, 1.04, .015], axis=1))
        hit[weld[seed]] = True
        while True:
            old = hit.sum()
            hit[faces[hit[faces].any(1)]] = True
            if hit.sum() == old:
                break
        loop = hit[weld]
        assert 3 <= loop.sum() <= 80 and p[loop,1].min() > .94, loop.sum()
        t = np.clip((p[loop,1] - .985) / .053, 0, 1)
        out[loop] += t[:,None] * [-.034, .054, 0]
    return out.astype('f4')
