"""Blender pass (owner 2026-12-09: "blender a model so its cape and cloth do not clip with anything", then all units in their current class and
paired classes). Each fixed outfit gets a renamed copy (as capework/mount_variant.py: same-length name, .matb keys recomputed), worn only
in the unit's class-ability classes through AssetTable rows (p1rec/clothfix_rows.py), so cutscenes and every other look keep the
original file. Per copy only these change: cloth root bone rest rotations (3 floats each), stiffness (cloth_param[1]) on the bones that
carry cloth_param, body collider radius / length ('col'), and the name strings. The fixes come from blendwork/fixer.py (cloth model:
posed in the unit's own clips, settled, scored on cloth inside the body / mount and weapon crossings) and are listed in
blendwork/fixes.json with what the model showed. Source: the update's romfs (read-only)."""
import sys, os, json, struct, zstandard, numpy as np
sys.path[:0] = ['/home/claude/capework']
import mount_variant as mv, skl, ud
FX = '/home/claude/blendwork/fixes.json'
def srcp(src, ext):   # the file as packed: the mod's own edit of it first, else the game's
    p = mv.OUT + src[3:] + '/' + src + ext
    return p if os.path.exists(p) else mv.SRC + src[3:] + '/' + src + ext
def make(src, new, Q, stiff, bcol):
    mv.learn(src); mv.SRCNAME[new] = src
    d = skl.load(srcp(src, '.bfres.zst')); d0 = bytes(d); B, _, _ = skl.bones(d); bn = {b['name']: b for b in B}
    for r, q in Q.items():
        b = bn[r]; R = mv.mat(np.array(b['r'])) @ np.array(q); e = mv.eul(R); assert np.allclose(mv.mat(np.array(e)), R, atol=1e-5)
        struct.pack_into('<3f', d, b['srt_off'] + 12, *e); print(new, r, [round(x, 4) for x in b['r'][:3]], '->', [round(x, 4) for x in e])
    for r, s in stiff.items():
        k = 0
        for name, ty, v, dp in ud.userdata(d, bn[r]['off']):
            if name == 'cloth_param': print('  cloth_param', r, [round(x, 3) for x in v], '-> stiffness', s); struct.pack_into('<f', d, dp + 4, s); k += 1
        assert k == 1, (r, k)
    mv.rename(d, src.encode(), new.encode())
    for r, rl in bcol.items():
        k = 0
        for name, ty, v, dp in ud.userdata(d, bn[r]['off']):
            if name == 'col': print('  col', r, [round(x, 3) for x in v[:2]], '->', rl); struct.pack_into('<2f', d, dp, *rl); k += 1
        assert k == 1, (r, k)
    print(new, 'bytes changed', sum(1 for i in range(len(d)) if d[i] != d0[i]))
    os.makedirs(mv.OUT + new[3:], exist_ok=True); open(mv.OUT + new[3:] + '/' + new + '.bfres.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    import zlib
    m = bytearray(zstandard.ZstdDecompressor().decompress(open(srcp(src, '.matb.zst'), 'rb').read(), max_output_size=1 << 20)); m0 = bytes(m)
    ho, hn = mv.texkey(src), mv.texkey(new); nlo = m.count(ho[:4]); nhi = m.count(ho)
    m[:] = m.replace(ho[:4], hn[:4]).replace(struct.pack('<I', zlib.crc32(src.encode())), hn[4:])
    m[:] = m.replace(src.encode() + b'_', new.encode() + b'_')
    assert nlo >= nhi >= 1 and m.count(hn[:4]) == nlo and m.count(hn) == nhi and len(m) == len(m0)
    open(mv.OUT + new[3:] + '/' + new + '.matb.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(m)))
if __name__ == '__main__':
    for f in json.load(open(FX)): make(f['src'], f['new'], f['Q'], f['stiff'], f['bcol'])
