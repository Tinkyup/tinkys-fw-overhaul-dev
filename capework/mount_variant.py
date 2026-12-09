"""Owner 2026-12-09: "fix lysandre clipping in great knight" and "fix fianna ribbons in Badhbh Cath (make it closer to each other to avoid
clipping with flapping wings of the pegasus, make it sit floating a bit on the hip of the pegasus like cai on caladrius)".
Changing the outfit files themselves would change the cloth on foot too (checked in the cloth model: Fianna's ribbons would stand out
behind her), so each gets a copy used only on that mount (AssetTable rows: mount_variant_rows.py):
  CD_037q = Fianna's Part 3 outfit CD_037y, ribbon chains Rl_ / Rr_: root turned so the ribbons point straight back, level (they hung
            down and out into the wing roots), stiffness (cloth_param[1]) 0.07 -> 0.4. Cloth model, Badhbh Cath idle: ribbon tips 4-14 cm
            apart at the centre behind her, about 3-18 cm above the pegasus hip collider; ribbon vertices near the wings 3 % -> 0.
  CD_045q = Lysander's Part 3 outfit CD_045y, cape chains Ml_ / Mt_ / Mr_: root turned back to 50 degrees from vertical, heading x 0.3
            of the game's, stiffness 0.05 -> 0.1. Cloth model, Great Knight (unicorn armour) idle: cape vertices inside horse + armour
            10 % -> 3-5 %.
Only bone rotations (3 floats per root), one stiffness float per chain and the model's name string (+ its dictionary) change; the
stored inverse bind matrices stay, so the cloth mesh turns with its root bone. Source: the update's romfs (read-only)."""
import sys, os, struct, zstandard, shutil, numpy as np
sys.path[:0] = ['/home/claude/capework', '/mnt/c/Users/cheng/AppData/Local/Temp']
import skl, ud, resdic, re
re_escape = lambda b: re.escape(b)
SRC = '/mnt/user-data/uploads/131072/romfs/Character/CD/'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/'
def eul(R):
    y = np.arcsin(-np.clip(R[2, 0], -1, 1)); return [float(np.arctan2(R[2, 1], R[2, 2])), float(y), float(np.arctan2(R[1, 0], R[0, 0]))]
def mat(r):
    cx, cy, cz = np.cos(r[:3]); sx, sy, sz = np.sin(r[:3])
    return np.array([[cz*cy, cz*sy*sx - sz*cx, cz*sy*cx + sz*sx], [sz*cy, sz*sy*sx + cz*cx, sz*sy*cx - cz*sx], [-sy, cy*sx, cy*cx]])
def make(src, new, Q, stiff):
    d = skl.load(SRC + src[3:] + '/' + src + '.bfres.zst'); d0 = bytes(d); B, _, _ = skl.bones(d); bn = {b['name']: b for b in B}
    for r, q in Q.items():
        b = bn[r]; R = mat(np.array(b['r'])) @ q; e = eul(R); assert np.allclose(mat(np.array(e)), R, atol=1e-5)
        struct.pack_into('<3f', d, b['srt_off'] + 12, *e); print(new, r, [round(x, 4) for x in b['r'][:3]], '->', [round(x, 4) for x in e])
        n = 0
        for name, ty, v, dp in ud.userdata(d, b['off']):
            if name == 'cloth_param': struct.pack_into('<f', d, dp + 4, stiff); n += 1; print('  cloth_param', [round(x, 3) for x in v], '-> stiffness', stiff)
        assert n == 1, (r, n)
    key = src.encode(); hits = [m.start() for m in re.finditer(re.escape(struct.pack('<H', len(key)) + key + b'\0'), d)]
    bx = d.find(b'BNTX'); hits = [h for h in hits if h < bx]   # the copy inside the embedded texture file stays (texture names unchanged)
    assert len(hits) == 1, hits; so = hits[0]; d[so + 2:so + 2 + len(key)] = new.encode()
    nd = 0; refs = [i for i in range(0, bx - 8, 8) if struct.unpack_from('<Q', d, i)[0] == so]
    for rp in refs:
        for k in range(1, 64):
            p = rp - 16 - 16 * k
            if p < 0: break
            try: nodes = resdic.read(d, p)
            except Exception: continue
            if len(nodes) > k and nodes[k][4] == so:
                keys = [x[3] for x in nodes[1:]]; t = resdic.build(keys)
                for j, (ref, l, rr) in enumerate(t): struct.pack_into('<IHH', d, p + 8 + 16 * j, ref, l, rr)
                nd += 1; print('  dictionary at', hex(p), keys); break
    assert nd >= 1
    diff = sum(1 for i in range(len(d)) if d[i] != d0[i]); print(new, 'bytes changed', diff)
    os.makedirs(OUT + new[3:], exist_ok=True); open(OUT + new[3:] + '/' + new + '.bfres.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    shutil.copy(SRC + src[3:] + '/' + src + '.matb.zst', OUT + new[3:] + '/' + new + '.matb.zst')
if __name__ == '__main__':
    import pickle
    Q = pickle.load(open('/mnt/c/Users/cheng/AppData/Local/Temp/mvQ.pkl', 'rb'))
    make('CD_037y', 'CD_037q', Q['CD_037y'], 0.4)
    make('CD_045y', 'CD_045q', Q['CD_045y'], 0.1)
