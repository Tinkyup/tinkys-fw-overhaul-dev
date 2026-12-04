"""CD_287 (Caladrius armour): the blue tail fan stands 0.3-0.4 above the bird's own cloth colliders, so capes go through
it. The three fan chain roots become colliders that follow the fan itself (capsule along the joint): centre
Jnt_C_ClothCD1__St_20 [radius 0.17, length 0.33], sides Jnt_L_ClothCD1__Sf_10 / Jnt_R_ClothCD1__Sr_40 [0.16, 0.40].
Sizes from the mesh: collider top = fan top + 0.05..0.12 at the centre, sides about 0.1 above the side feathers.
In place: each root's single user-data record (cloth_param, 2 floats) is renamed to the file's existing 'col' name and
its two floats rewritten; its one-entry dictionary is rebuilt."""
import sys, struct, zstandard, os
sys.path.insert(0, '/home/claude/capework')
import skl, ud, resdic
src, dst = sys.argv[1], sys.argv[2]
d = skl.load(src); B, _, _ = skl.bones(d)
col_name = None
for b in B:
    o = b['off']; udp = struct.unpack_from('<Q', d, o + 8)[0]
    for k in range(struct.unpack_from('<H', d, o + 0x32)[0]):
        p = struct.unpack_from('<Q', d, udp + 0x40 * k)[0]
        if skl.sstr(d, p) == 'col': col_name = p
assert col_name
NEW = {'Jnt_C_ClothCD1__St_20': (0.20, 0.36), 'Jnt_L_ClothCD1__Sf_10': (0.20, 0.48), 'Jnt_R_ClothCD1__Sr_40': (0.20, 0.48)}   # +0.03..0.04 margin after the first in-game test (slight contact in motion)
n = 0
for b in B:
    if b['name'] in NEW:
        o = b['off']; udp, dic = struct.unpack_from('<QQ', d, o + 8); assert struct.unpack_from('<H', d, o + 0x32)[0] == 1
        name, dp, cnt = struct.unpack_from('<QQI', d, udp); assert skl.sstr(d, name) == 'cloth_param' and cnt == 2 and d[udp + 0x14] == 1
        struct.pack_into('<Q', d, udp, col_name); struct.pack_into('<2f', d, dp, *NEW[b['name']])
        (ref, l, r), (ref1, l1, r1) = resdic.build(['col'])
        root_name = struct.unpack_from('<Q', d, dic + 16)[0]
        struct.pack_into('<IHHQ', d, dic + 8, ref, l, r, root_name); struct.pack_into('<IHHQ', d, dic + 24, ref1, l1, r1, col_name); n += 1
assert n == 3
B2, _, _ = skl.bones(d)
for b in B2:
    if b['name'] in NEW:
        ents = ud.userdata(d, b['off']); nodes = resdic.read(d, struct.unpack_from('<Q', d, b['off'] + 0x10)[0])
        assert [x[3] for x in nodes[1:]] == ['col'] and [(x[0], x[1], x[2]) for x in nodes] == resdic.build(['col']); print(b['name'], [(e[0], e[2]) for e in ents])
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
