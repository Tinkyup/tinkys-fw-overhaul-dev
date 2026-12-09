"""CD_348a cape -> the cloth setup of Eshmel's cape (CD_IsmM05 'Mt' chains), written in place (size and offsets unchanged).
Eshmel: first chain root cloth_param [0.6, 0.15, 0.5], cloth_param2 [0, 0.3, 1], cloth_tag 2 (+ radius 0.02, capsule,
quiver); every other joint cloth_use_capsule + cloth_radius growing down the chain (0.02 / 0.04 at the top to 0.07 at the
hem); bend limits off.
348a has 4 user-data records on the first root and 3 on every other cape joint, and records / dictionary nodes must stay
where the file's relocation table expects pointers. So: first root = cloth_param, cloth_param2, cloth_tag,
cloth_use_capsule (no room for its radius and cloth_quiver); every other joint = cloth_use_capsule + cloth_radius.
Names: 'cloth_y_limited' -> 'cloth_radius', 'cloth_y_angle' -> 'cloth_param' (only the cape used them); 'cloth_tag' is
written into the unused tail of a record the cape no longer needs. Dictionaries rebuilt with resdic.build."""
import sys, struct, zstandard, os
sys.path.insert(0, '/home/claude/capework')
import skl, ud, resdic
src, dst = sys.argv[1], sys.argv[2]
d = skl.load(src); B, _, _ = skl.bones(d)
def rename(old, new):
    pat = struct.pack('<H', len(old)) + old + b'\0'; o = d.find(pat); assert o >= 0 and d.find(pat, o + 1) < 0 and len(new) <= len(old)
    d[o:o + len(pat)] = struct.pack('<H', len(new)) + new + bytes(len(old) + 1 - len(new)); return o
users = {}
for b in B:
    for name, ty, v, dp in ud.userdata(d, b['off']): users.setdefault(name, set()).add(b['name'])
for nm in ('cloth_y_limited', 'cloth_y_angle', 'cloth_use_capsule', 'cloth_param2'): assert all('ClothCD__M_' in x for x in users[nm]), (nm, users[nm])
cape = [b for b in B if 'ClothCD__M_' in b['name']]
def recs(b):
    o = b['off']; udp, dic = struct.unpack_from('<QQ', d, o + 8); n = struct.unpack_from('<H', d, o + 0x32)[0]
    return udp, dic, {skl.sstr(d, struct.unpack_from('<Q', d, udp + 0x40 * k)[0]): k for k in range(n)}
RAD = {'M_01': 0.02, 'M_02': 0.09, 'M_03': 0.10, 'M_04': 0.10}   # 2026-12-09 owner "castor on great knight also just needs a teeny higher": depth 2+ (the part on the horse) +0.03; model: cape behind the saddle 1.5-2.5 cm higher
def radius(name):
    return RAD.get(name[-4:], {'0': 0.04, '1': 0.05, '2': 0.09, '3': 0.10, '4': 0.10}[name[-1]])
info = {b['name']: recs(b) for b in cape}
s_rad = rename(b'cloth_y_limited', b'cloth_radius'); s_par = rename(b'cloth_y_angle', b'cloth_param')
# 'cloth_tag' string: in the record of M_01 that falls out of use (its two pointer fields are zeroed, the text goes after them)
udp1, _, idx1 = info['Jnt_R_ClothCD__M_01']; free = udp1 + 0x40 * 2
d[free:free + 0x40] = bytes(0x40); s_tag = free + 0x10; d[s_tag:s_tag + 12] = struct.pack('<H', 9) + b'cloth_tag\0'
def set_rec(e, name_ptr, data_ptr, count, ty):
    struct.pack_into('<QQI', d, e, name_ptr, data_ptr, count); d[e + 0x14] = ty
def write_dict(dic, name_ptrs):
    keys = [skl.sstr(d, p) for p in name_ptrs]; tree = resdic.build(keys); root_name = struct.unpack_from('<Q', d, dic + 16)[0]
    struct.pack_into('<i', d, dic + 4, len(keys))
    for k, (ref, l, r) in enumerate(tree): struct.pack_into('<IHHQ', d, dic + 8 + 16 * k, ref, l, r, root_name if k == 0 else name_ptrs[k - 1])
for b in cape:
    udp, dic, idx = info[b['name']]; o = b['off']
    old = {n: bytes(d[udp + 0x40 * k:udp + 0x40 * (k + 1)]) for n, k in idx.items()}
    nm = lambda r: struct.unpack_from('<Q', r, 0)[0]
    dp = lambda r: struct.unpack_from('<Q', r, 8)[0]
    if b['name'].endswith('M_00'):
        assert len(idx) == 4
        base = min(dp(r) for r in old.values()); assert max(dp(r) for r in old.values()) + 8 <= base + 0x28
        out = [(nm(old['cloth_y_angle']), base + 0x10, 3, 1, struct.pack('<3f', 0.6, 0.15, 0.5)),      # cloth_param
               (nm(old['cloth_param2']), base, 3, 1, struct.pack('<3f', 0.0, 0.3, 1.0)),
               (s_tag, base + 0x0c, 1, 0, struct.pack('<i', 2)),
               (nm(old['cloth_use_capsule']), base + 0x1c, 1, 0, struct.pack('<i', 1))]
    else:
        assert len(idx) == 3
        out = [(nm(old['cloth_use_capsule']), dp(old['cloth_use_capsule']), 1, 0, struct.pack('<i', 1)),
               (nm(old['cloth_y_limited']), dp(old['cloth_y_limited']), 1, 1, struct.pack('<f', radius(b['name'])))]   # cloth_radius
        if b['name'] != 'Jnt_R_ClothCD__M_01': d[udp + 0x80:udp + 0xc0] = bytes(0x40)
    for k, (np_, dptr, cnt, ty, raw) in enumerate(out):
        e = udp + 0x40 * k; d[e:e + 0x40] = bytes(0x40); set_rec(e, np_, dptr, cnt, ty); d[dptr:dptr + len(raw)] = raw
    struct.pack_into('<H', d, o + 0x32, len(out)); write_dict(dic, [x[0] for x in out])
B2, _, _ = skl.bones(d)
for b in B2:
    if 'ClothCD__M_' in b['name']:
        ents = ud.userdata(d, b['off']); dic = struct.unpack_from('<Q', d, b['off'] + 0x10)[0]; nodes = resdic.read(d, dic)
        assert [n[3] for n in nodes[1:]] == [e[0] for e in ents] and [(n[0], n[1], n[2]) for n in nodes] == resdic.build([e[0] for e in ents])
        print(b['name'], [(e[0], e[2]) for e in ents])
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d))); print('size', len(d))
