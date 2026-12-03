import struct, zstandard, sys
sys.path.insert(0, '/home/claude')
import resdic

def unsarc(path):
    d = zstandard.ZstdDecompressor().decompressobj().decompress(open(path, 'rb').read())
    assert d[:4] == b'SARC'
    doff = struct.unpack_from('<I', d, 0xC)[0]
    sf = 0x14; n = struct.unpack_from('<H', d, sf + 6)[0]; assert n == 1
    h, attr, s, e = struct.unpack_from('<IIII', d, sf + 12)
    return d, doff, s, e

class Tex:
    def __init__(s, x, brti):
        s.brti = bytearray(x[brti:brti + 0x2a8])
        no = struct.unpack_from('<Q', x, brti + 0x60)[0]
        ln = struct.unpack_from('<H', x, no)[0]; s.name = x[no + 2:no + 2 + ln]
        s.mips = struct.unpack_from('<H', x, brti + 0x16)[0]
        s.size, s.align = struct.unpack_from('<II', x, brti + 0x50)
        mp = struct.unpack_from('<Q', x, brti + 0x70)[0]
        offs = [struct.unpack_from('<Q', x, mp + 8 * k)[0] for k in range(s.mips)]
        s.rel = [o - offs[0] for o in offs]
        s.data = x[offs[0]:offs[0] + s.size]
        # runtime regions must be empty
        assert not any(s.brti[0xa0:0x2a0]), 'non-empty runtime region'

def textures(x):
    cnt = struct.unpack_from('<I', x, 0x24)[0]; ia = struct.unpack_from('<Q', x, 0x28)[0]
    return [Tex(x, struct.unpack_from('<Q', x, ia + 8 * i)[0]) for i in range(cnt)]

def build(texs, template):
    N = len(texs)
    out = bytearray(template[:0x198]); out += bytes(8 * N)          # header+NX+mempool, info array
    str_at = len(out)
    names = [b''] + [t.name for t in texs] + [b'__Combined']
    blob = bytearray(); spos = {}
    for nm in names:
        spos.setdefault(nm, str_at + 0x14 + len(blob) + 2)
        blob += struct.pack('<H', len(nm)) + nm + b'\0'
        if len(blob) % 2: blob += b'\0'
    body = struct.pack('<I', len(names) - 1) + bytes(blob)
    dict_at = str_at + 0x10 + len(body); pad = (-dict_at) % 8; body += bytes(pad); dict_at += pad
    nodes = resdic.build([t.name for t in texs])
    dic = b'_DIC' + struct.pack('<I', N)
    for ref, l, r, key in nodes:
        dic += struct.pack('<iHHQ', ref, l, r, spos[key] - 2)
    body += dic
    brti_at = str_at + 0x10 + len(body); assert brti_at % 8 == 0
    out += b'_STR' + struct.pack('<III', len(body) + 0x10, len(body) + 0x10, 0) + body
    assert len(out) == brti_at
    # BRTD placement
    end_brti = brti_at + 0x2a8 * N
    brtd_hdr = ((end_brti + 0x10 + 0xfff) // 0x1000) * 0x1000 - 0x10
    data = bytearray(); dpos = []
    for t in texs:
        a = max(t.align, 1); p = len(data); p += (-p) % a
        data += bytes(p - len(data)); dpos.append(brtd_hdr + 0x10 + p); data += t.data
    brtis = bytearray()
    for i, t in enumerate(texs):
        b = bytearray(t.brti); at = brti_at + 0x2a8 * i
        nxt = 0x2a8 if i < N - 1 else brtd_hdr - at
        struct.pack_into('<III', b, 4, nxt, nxt, 0)
        struct.pack_into('<Q', b, 0x60, spos[t.name] - 2)
        struct.pack_into('<Q', b, 0x68, 0x20)
        struct.pack_into('<Q', b, 0x70, at + 0x2a0)
        struct.pack_into('<Q', b, 0x80, at + 0xa0)
        struct.pack_into('<Q', b, 0x88, at + 0x1a0)
        for k, r in enumerate(t.rel): struct.pack_into('<Q', b, 0x2a0 + 8 * k, dpos[i] + r)
        brtis += b
    out += brtis
    out += bytes(brtd_hdr - len(out))
    out += b'BRTD' + struct.pack('<III', 0, 0x10 + len(data), 0) + data
    rlt_at = len(out)
    # NX
    struct.pack_into('<I', out, 0x24, N)
    struct.pack_into('<Q', out, 0x28, 0x198)
    struct.pack_into('<Q', out, 0x30, brtd_hdr)
    struct.pack_into('<Q', out, 0x38, dict_at)
    struct.pack_into('<Q', out, 0x40, 0x58)
    for i in range(N): struct.pack_into('<Q', out, 0x198 + 8 * i, brti_at + 0x2a8 * i)
    # relocation table
    e1 = [(0x28, 1, 1, 0), (0x38, 1, 2, 0)]
    left = N; o = 0x198
    while left:
        c = min(255, left); e1.append((o, 1, c, 0)); o += 8 * c; left -= c
    e1.append((dict_at + 0x10, N + 1, 1, 1))
    e1.append((brti_at + 0x60, N, 3, 0x2a8 // 8 - 3))
    e1.append((brti_at + 0x80, N, 2, 0x2a8 // 8 - 2))
    e2 = [(0x30, 1, 1, 0), (brti_at + 0x2a0, N, 1, 0x2a8 // 8 - 1)]
    rlt = b'_RLT' + struct.pack('<III', rlt_at, 2, 0)
    rlt += struct.pack('<QIIII', 0, 0, end_brti, 0, len(e1))
    rlt += struct.pack('<QIIII', 0, brtd_hdr, 0x10 + len(data), len(e1), len(e2))
    for e in e1 + e2: rlt += struct.pack('<IHBB', *e)
    out += rlt
    # header
    struct.pack_into('<I', out, 0x10, spos[b'__Combined'])
    struct.pack_into('<H', out, 0x16, str_at)
    struct.pack_into('<I', out, 0x18, rlt_at)
    struct.pack_into('<I', out, 0x1c, len(out))
    return bytes(out)

def resarc(sarc, doff, s, e, newfile):
    d = bytearray(sarc[:doff + s]) + newfile
    struct.pack_into('<I', d, 0x14 + 12 + 12, s + len(newfile))   # node end
    struct.pack_into('<I', d, 8, len(d))
    return bytes(d)
