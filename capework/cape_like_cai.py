"""CD_348a cape -> the cloth setup of Cai's cape (CD_017y 'Mt' chains), written in place (file size and every offset
unchanged). Cai's cape: no bend limits; chain roots carry cloth_param [0.5, 0.13]; the first root also cloth_param2
[0, 0.25, 1] and cloth_tag 2; every joint cloth_use_capsule. 348a's cape ('M' chains): bend limits (cloth_y_limited /
cloth_y_angle) and no cloth_tag.
Method: the two limit names are only used by the cape chains, so their strings become 'cloth_tag' and 'cloth_param';
each cape joint's user-data records are re-ordered / dropped, values rewritten, and its dictionary rebuilt
(resdic.build, checked against all 737 dictionaries of the sample models).
Not carried over (no free record for them): cloth_radius 0.01 and cloth_quiver."""
import sys, struct, zstandard, os
sys.path.insert(0, '/home/claude/capework')
import skl, ud, resdic
src, dst = sys.argv[1], sys.argv[2]
d = skl.load(src); B, _, _ = skl.bones(d)
def rename(old, new):
    o = d.find(struct.pack('<H', len(old)) + old + b'\0'); assert o >= 0 and d.find(struct.pack('<H', len(old)) + old + b'\0', o + 1) < 0, old
    assert len(new) <= len(old); d[o:o + 2 + len(old) + 1] = struct.pack('<H', len(new)) + new + bytes(len(old) + 1 - len(new)); return o
users = {}
for b in B:
    for name, ty, v, dp in ud.userdata(d, b['off']): users.setdefault(name, set()).add(b['name'])
for nm in ('cloth_y_limited', 'cloth_y_angle'): assert all('ClothCD__M_' in x for x in users[nm]), users[nm]
cape = [b for b in B if 'ClothCD__M_' in b['name']]
plans = {}
for b in cape:
    ents = ud.userdata(d, b['off']); names = [e[0] for e in ents]
    root = b['name'][-1] == '0'; first = b['name'].endswith('M_00')
    want = ['cloth_y_angle', 'cloth_use_capsule'] if root else ['cloth_use_capsule']
    if first: want += ['cloth_param2', 'cloth_y_limited']
    assert all(w in names for w in want), (b['name'], names)
    plans[b['name']] = (b, [names.index(w) for w in want])
rename(b'cloth_y_limited', b'cloth_tag'); rename(b'cloth_y_angle', b'cloth_param')
for bn, (b, idxs) in plans.items():
    o = b['off']; udp, dic = struct.unpack_from('<QQ', d, o + 8)
    recs = [bytes(d[udp + 0x40 * k:udp + 0x40 * (k + 1)]) for k in idxs]
    for k, r in enumerate(recs): d[udp + 0x40 * k:udp + 0x40 * (k + 1)] = r
    struct.pack_into('<H', d, o + 0x32, len(recs))
    keys = []
    for k in range(len(recs)):
        e = udp + 0x40 * k; name = struct.unpack_from('<Q', d, e)[0]; key = skl.sstr(d, name); dp = struct.unpack_from('<Q', d, e + 8)[0]
        if key == 'cloth_param': assert struct.unpack_from('<I', d, e + 0x10)[0] == 2 and d[e + 0x14] == 1; struct.pack_into('<2f', d, dp, 0.5, 0.13)
        if key == 'cloth_tag': assert struct.unpack_from('<I', d, e + 0x10)[0] == 1 and d[e + 0x14] == 0; struct.pack_into('<i', d, dp, 2)
        if key == 'cloth_param2': assert struct.unpack_from('<I', d, e + 0x10)[0] == 3; struct.pack_into('<3f', d, dp, 0.0, 0.25, 1.0)
        keys.append((key, name))
    old = resdic.read_raw(d, dic) if hasattr(resdic, 'read_raw') else None
    tree = resdic.build([k for k, _ in keys])
    root_name = struct.unpack_from('<Q', d, dic + 8 + 8)[0]
    struct.pack_into('<i', d, dic + 4, len(keys))
    for k, (ref, l, r) in enumerate(tree):
        struct.pack_into('<IHHQ', d, dic + 8 + 16 * k, ref, l, r, root_name if k == 0 else keys[k - 1][1])
B2, _, _ = skl.bones(d)
for b in B2:
    if 'ClothCD__M_' in b['name']:
        ents = ud.userdata(d, b['off']); dic = struct.unpack_from('<Q', d, b['off'] + 0x10)[0]; nodes = resdic.read(d, dic)
        assert [n[3] for n in nodes[1:]] == [e[0] for e in ents] and [(n[0], n[1], n[2]) for n in nodes] == resdic.build([e[0] for e in ents])
        print(b['name'], [(e[0], e[2]) for e in ents])
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d))); print('size', len(d))
