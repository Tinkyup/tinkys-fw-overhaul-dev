"""Pegasi (BD_273a pegasus, BD_273b dark pegasus, BD_273x Bucephalus; same skeleton and mesh): owner 2026-12-05,
Fianna's Part 3 outfit cape (CD_037y) on the pegasus "sinks into the hip of the horse a bit, make it flow a bit higher".
Measured (game files, bind pose; +z = forward, y = up):
  - Jnt_C_Hip at (0, 1.317, -0.256), x axis (0, -0.084, 0.996). Its 'col' record [radius 0.26, length -0.2] is a
    capsule from the hip 0.2 backwards (R-side bones carry the mirrored sign). It covers the rump to about z = -0.7.
  - The rump behind that has no collider: back top on the centre line is 1.43 at z -0.6..-0.7, 1.385 at -0.7..-0.8,
    1.30 at -0.8..-0.9. Jnt_C_Tail has no 'col'.
New Jnt_C_Hip [radius 0.28, length -0.42]: capsule end at z -0.674 (y 1.352). Collider top over the back is now about
0.12-0.20 above the mesh down to z -0.85 (was 0.09 at the hip, and nothing behind z -0.7). Two floats per file, in
place; nothing else changes. Source: the update's romfs (read-only)."""
import sys, struct, zstandard, os
sys.path.insert(0, '/home/claude/capework')
import skl, ud
SRC = '/mnt/user-data/uploads/131072/romfs/Character/BD/'
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/BD/'
OLD, NEW = (0.26, -0.2), (0.28, -0.42)
for k in 'abx':
    fn = 'BD_273%s.bfres.zst' % k; d = skl.load(SRC + '273%s/' % k + fn); d0 = bytes(d); B, _, _ = skl.bones(d); n = 0
    for b in B:
        if b['name'] != 'Jnt_C_Hip': continue
        for name, ty, v, dp in ud.userdata(d, b['off']):
            if name == 'col':
                assert ty == 1 and len(v) == 2 and all(abs(a - c) < 1e-5 for a, c in zip(v, OLD)), v
                struct.pack_into('<2f', d, dp, *NEW); n += 1
    assert n == 1, (fn, n)
    diff = [i for i in range(len(d)) if d[i] != d0[i]]; assert len(d) == len(d0) and len(diff) <= 8, len(diff)
    dst = OUT + '273%s/' % k + fn; os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    chk = skl.load(dst); B2, _, _ = skl.bones(chk)
    got = [v for b in B2 if b['name'] == 'Jnt_C_Hip' for name, ty, v, dp in ud.userdata(chk, b['off']) if name == 'col']
    print(fn, 'Jnt_C_Hip col', OLD, '->', [round(x, 3) for x in got[0]], '| bytes changed', len(diff))
