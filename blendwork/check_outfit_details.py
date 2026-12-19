"""Check Mars's hair and Credna's skirt from the two reported offline close-ups."""
import sys
from pathlib import Path
from math import cos, sin, pi, sqrt

import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, '/home/claude/blendwork')
import survey as s


def surface(p, f):
    return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)


def inspect(folder):
    def outfit(key):
        name = 'CD_x' + key
        return s.Body(name, str(folder / (name + '.bfres.zst')))

    # The armour comes after the original dress and before the two cloth panels.
    _, p, f, *_ = outfit('04').sh[1]
    original = len(s.Body('CD_004').sh[1][2])
    armour = f[original:-3200]
    shoulder = armour[p[armour, 1].max(axis=1) > 1.4]
    assert len(shoulder)
    plate = surface(p, shoulder)
    hair = s.Body('HR_004')
    assert hair.sh
    contacts = sum(len(plate.overlap(surface(v, t))) for _, v, t, *_ in hair.sh)
    print('Mars hair/upper armour at rest', contacts)
    sash = surface(p, f[-1600:])
    crossing = sum(len(sash.overlap(surface(v, t))) for _, v, t, *_ in hair.sh)
    print('Mars hair/sash at rest', crossing)

    # Recreate the 800 x 560 hip view. Check the original plum skirt directly
    # so a foreground prop cannot mask an opening to the body or lining.
    _, p, f, *_ = outfit('06').sh[1]
    original = len(s.Body('CD_006').sh[1][2])
    skirt = surface(p, f[:original])
    gaps = 0
    tilt = .067
    e = sqrt(1 - tilt * tilt)
    for angle, center in [(0, 299), (pi / 4, 403)]:
        c, a = cos(angle), sin(angle)
        misses = []
        for row in range(480, 511):
            h = (280 - row) / 896 - .005
            for col in range(center - 7, center + 8):
                x = (col - 400) / 896
                origin = (c*x - a*(e-tilt*h), .9+e*h+tilt, a*x + c*(e-tilt*h))
                hit = skirt.ray_cast(origin, (a*e, -tilt, -c*e), .93)
                if hit[0] is None:
                    misses.append((col, row))
        gaps += len(misses)
        print('Credna skirt', round(angle * 180 / pi), 'degrees, uncovered rays', len(misses), misses[:1])
    return contacts, crossing, gaps


if __name__ == '__main__':
    results = [inspect(Path(arg)) for arg in sys.argv[sys.argv.index('--')+1:]]
    assert results and all(not any(counts) for counts in results), results
