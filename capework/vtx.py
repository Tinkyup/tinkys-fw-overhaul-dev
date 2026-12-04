"""Read vertex positions (_p0) of every FVTX in a Switch BFRES (v0.9): model-space bind positions for skinned meshes."""
import struct, sys
sys.path.insert(0, '/home/claude/capework'); import skl
import numpy as np
def positions(d):
    out = []; o = 0
    # buffer memory pool: data offset from the file header's relocation table section 1
    rlt = struct.unpack_from('<I', d, 0x18)[0]; assert d[rlt:rlt + 4] == b'_RLT'
    sec1_off = struct.unpack_from('<I', d, rlt + 0x10 + 0x18 * 1 + 8)[0]
    while True:
        o = d.find(b'FVTX', o)
        if o < 0: break
        attr_arr, attr_dic, mempool, a3, a4, vbuf_arr, vbsize_arr, vbstride_arr, a8, bufoff = struct.unpack_from('<10Q', d, o + 8)[:10] if False else (None,) * 10
        # v9 layout: 0x08 attrib array, 0x10 attrib dict, 0x18 mempool, 0x20 unk, 0x28 unk, 0x30 vbuffer info, 0x38 buffer size array, 0x40 stride array, 0x48 unk, 0x50 buffer offset(u32), then counts
        attr_arr = struct.unpack_from('<Q', d, o + 0x08)[0]; size_arr = struct.unpack_from('<Q', d, o + 0x30)[0]; stride_arr = struct.unpack_from('<Q', d, o + 0x38)[0]
        bufoff = struct.unpack_from('<I', d, o + 0x48)[0]; nattr, nbuf = d[o + 0x4c], d[o + 0x4d]; nvtx = struct.unpack_from('<I', d, o + 0x50)[0]
        sizes = [struct.unpack_from('<I', d, size_arr + 0x10 * k)[0] for k in range(nbuf)]; strides = [struct.unpack_from('<I', d, stride_arr + 0x10 * k)[0] for k in range(nbuf)]
        starts = []; p = sec1_off + bufoff
        for k in range(nbuf):
            starts.append(p); p += sizes[k]; p = (p + 7) & ~7
        for k in range(nattr):
            a = attr_arr + 0x10 * k; name = skl.sstr(d, struct.unpack_from('<Q', d, a)[0]); fmt, _, off, bi = struct.unpack_from('>H', d, a + 8)[0], 0, struct.unpack_from('<H', d, a + 0x0c)[0], d[a + 0x0e]
            if name == '_p0':
                base = starts[bi] + off; st = strides[bi]
                if fmt in (0x0518, 0x0519):   # float32 x3 / x4
                    v = np.array([struct.unpack_from('<3f', d, base + st * i) for i in range(nvtx)])
                elif fmt in (0x0515, 0x0516, 0x0517):   # float16 x4 / half
                    v = np.array([np.frombuffer(bytes(d[base + st * i:base + st * i + 6]), dtype='<f2') for i in range(nvtx)], dtype=float)
                else: v = None
                out.append((o, nvtx, hex(fmt), v))
        o += 4
    return out
if __name__ == '__main__':
    d = skl.load(sys.argv[1])
    for o, n, fmt, v in positions(d):
        print(hex(o), n, fmt, None if v is None else (v.min(0).round(2), v.max(0).round(2)))
