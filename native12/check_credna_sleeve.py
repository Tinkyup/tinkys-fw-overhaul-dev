"""Check Credna's battle sleeve coverage against the original personal model."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

from divine import armour, decode, path, read, work


def body_triangles(data, level):
    m = armour.Q(data, armour.sh(data, 0) + 24) + 56 * level
    n = armour.I(data, m + 44)
    assert armour.I(data, armour.Q(data, m) + 4) == n
    assert armour.I(data, armour.Q(data, m + 24)) == n * 2
    start = armour.pool(data) + armour.I(data, m + 32)
    indices = np.frombuffer(data, '<u2', n, start).reshape(-1, 3)
    return indices.astype(int) + armour.I(data, m + 48)


def check_ring(points, triangles):
    _, idx = np.unique(np.rint(points * 100000), axis=0, return_inverse=True)
    faces = idx.ravel()[triangles]
    edges = Counter(tuple(sorted((a, b))) for face in faces
                    for a, b in zip(face, np.roll(face, 1)))
    assert max(edges.values()) == 2
    border = [(a, b) for (a, b), count in edges.items() if count == 1]
    links = {}
    for a, b in border:
        links.setdefault(a, set()).add(b)
        links.setdefault(b, set()).add(a)
    assert links and all(len(neighbours) == 2 for neighbours in links.values())
    seen = set()
    todo = [next(iter(links))]
    while todo:
        vertex = todo.pop()
        seen.add(vertex)
        todo.extend(links[vertex] - seen)
    assert len(seen) == len(links), 'Multiple openings on the same arm'
    return len(links)


def check(candidate):
    mods = work / (work / 'latest.txt').read_text().strip() / 'Mods'
    original = read(mods, path('006', 'bfres'))
    outfit = decode(candidate.read_bytes())
    raw, packed = [armour.vert(blob, 0) for blob in (original, outfit)]
    pos = armour.coords(raw)
    arm = (abs(pos[:, 0]) > .34) & (pos[:, 1] > .85)
    assert np.array_equal(packed[arm], raw[arm])
    for level in range(5):
        before = body_triangles(original, level)
        after = body_triangles(outfit, level)
        concealed = arm & (abs(pos[:, 0]) - pos[:, 1] < -.60)
        assert np.array_equal(after, before[~concealed[before].all(1)])
        rings = []
        for sign in (-1, 1):
            selected = arm & (pos[:, 0] * sign > 0)
            rings.append(check_ring(pos, after[selected[after].all(1)]))
        print('LOD', level, 'concealed faces', len(before) - len(after), 'sleeve rings', rings)


if __name__ == '__main__':
    check(Path(sys.argv[1]))
