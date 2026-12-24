"""Switch BFRES (v0.9.1, as in Fortune's Weave Character/W and Character/S models) helpers for weapon_handle_models.py.

- zst read/write (single frame, content size + checksum, like the game's files)
- BNTX reader + rebuilder (same layout as the game's files: header/NX/memory pool, info array, _STR + _DIC, BRTIs,
  BRTD on a 4 KB boundary, _RLT built with the same greedy run/stride packing the game's files use).
  rebuild(parse(x)) == x is checked by the caller on every input.
- Tegra X1 block-linear address map for 16-byte blocks (ASTC), per-mip block-height reduction
- ASTC 8x8 encode/decode through the astcenc CLI (/usr/bin/astcenc)
- bfres geometry (FVTX positions/UVs, FSHP LOD-0 index buffers) and replacement of the embedded BNTX
- .matb (the game's per-model material file) parse/build
Checked on the game's files; see weapon_handle_models.py for the checks run.
"""
import struct, os, subprocess, tempfile, numpy as np, zstandard
from PIL import Image

# ---------------------------------------------------------------- zst
def zread(p):
    return zstandard.ZstdDecompressor().decompressobj().decompress(open(p, 'rb').read())
def zwrite(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    c = zstandard.ZstdCompressor(level=19, write_checksum=True, write_content_size=True).compress(bytes(data))
    open(p, 'wb').write(c)
    assert zstandard.ZstdDecompressor().decompressobj().decompress(c) == bytes(data)

Q = lambda d, o: struct.unpack_from('<Q', d, o)[0]
I = lambda d, o: struct.unpack_from('<I', d, o)[0]
H = lambda d, o: struct.unpack_from('<H', d, o)[0]
def sstr(d, o):
    n = H(d, o); return bytes(d[o + 2:o + 2 + n])

# ---------------------------------------------------------------- relocation table packing
def rlt_entries(ptrs):
    """Greedy packing seen in the game's BNTX files: split the sorted pointer offsets into maximal runs of consecutive
    qwords; take the first unused run, chain it with the next unused run of the same length at a constant stride."""
    ptrs = sorted(ptrs); runs = []
    for p in ptrs:
        if runs and runs[-1][0] + 8 * runs[-1][1] == p and runs[-1][1] < 255: runs[-1][1] += 1
        else: runs.append([p, 1])
    used = [False] * len(runs); at = {r[0]: i for i, r in enumerate(runs)}; out = []
    for i, (p, n) in enumerate(runs):
        if used[i]: continue
        used[i] = True; cnt = 1; stride = None
        for j in range(i + 1, len(runs)):
            if not used[j] and runs[j][1] == n:
                stride = runs[j][0] - p; break
        if stride is not None and stride // 8 - n <= 255:
            while cnt < 0xffff:
                k = at.get(p + stride * cnt)
                if k is None or used[k] or runs[k][1] != n: break
                used[k] = True; cnt += 1
        pad = (stride // 8 - n) if cnt > 1 else 0
        out.append((p, cnt, n, pad))
    return out
def rlt_ptrset(ents):
    s = set()
    for o, sc, oc, pad in ents:
        for a in range(sc):
            for j in range(oc): s.add(o + a * (oc + pad) * 8 + j * 8)
    return s

# ---------------------------------------------------------------- BNTX
class Tex:
    pass
def bntx_parse(x):
    x = bytes(x); assert x[:4] == b'BNTX' and x[0x20:0x24] in (b'NX  ', b'Ounc')   # this game's files carry 'Ounc' here
    n = I(x, 0x24); ia = Q(x, 0x28); texs = []
    for i in range(n):
        b = Q(x, ia + 8 * i); assert x[b:b + 4] == b'BRTI'
        t = Tex(); t.name = sstr(x, Q(x, b + 0x60)); t.mips = H(x, b + 0x16)
        t.fmt = I(x, b + 0x1c); t.w = I(x, b + 0x24); t.h = I(x, b + 0x28); t.bhlog = I(x, b + 0x34)
        t.size, t.align = I(x, b + 0x50), I(x, b + 0x54)
        mp = Q(x, b + 0x70); offs = [Q(x, mp + 8 * k) for k in range(t.mips)]
        t.rel = [o - offs[0] for o in offs]; t.data = x[offs[0]:offs[0] + t.size]
        stride = 0x2a0 + 8 * t.mips
        t.brti = bytearray(x[b:b + stride]); assert not any(t.brti[0xa0:0x2a0]), 'runtime region not empty'
        texs.append(t)
    st = H(x, 0x16); cnt = I(x, st + 0x10); p = st + 0x14; order = []
    for k in range(cnt + 1):
        ln = H(x, p); order.append(x[p + 2:p + 2 + ln]); p += 2 + ln + 1; p += p % 2
    fname = sstr(x, I(x, 0x10) - 2)
    return dict(hdr=x[:0x198], texs=texs, order=order, fname=fname, brtd=x[Q(x, 0x30):Q(x, 0x30) + 0x10])

def bntx_build(bx):
    import sys; sys.path.insert(0, '/home/claude/capework'); import resdic
    texs, order, fname = bx['texs'], bx['order'], bx['fname']; N = len(texs)
    out = bytearray(bx['hdr']); out += bytes(8 * N); str_at = len(out)
    names = [t.name for t in texs]
    assert order[0] == b'' and set(order[1:]) == set(names) | {fname} and len(order) == N + 2, order
    blob = bytearray(); spos = {}
    for nm in order:
        spos[nm] = str_at + 0x14 + len(blob) + 2
        blob += struct.pack('<H', len(nm)) + nm + b'\0'
        if len(blob) % 2: blob += b'\0'
    body = struct.pack('<I', len(order) - 1) + bytes(blob)
    dict_at = str_at + 0x10 + len(body); pad = (-dict_at) % 8; body += bytes(pad); dict_at += pad
    nodes = resdic.build([nm.decode() for nm in names])
    dic = b'_DIC' + struct.pack('<I', N)
    keys = [b''] + names
    for k, (ref, l, r) in enumerate(nodes): dic += struct.pack('<IHHQ', ref, l, r, spos[keys[k]] - 2)
    body += dic
    brti_at = str_at + 0x10 + len(body); assert brti_at % 8 == 0
    out += b'_STR' + struct.pack('<III', len(body) + 0x10, len(body) + 0x10, 0) + body
    at = []; p = brti_at
    for t in texs: at.append(p); p += 0x2a0 + 8 * t.mips
    end_brti = p
    brtd_hdr = ((end_brti + 0x10 + 0xfff) // 0x1000) * 0x1000 - 0x10
    data = bytearray(); dpos = []
    for t in texs:
        a = max(t.align, 1); q = len(data); q += (-q) % a
        data += bytes(q - len(data)); dpos.append(brtd_hdr + 0x10 + q); data += t.data
    data += bytes((-(brtd_hdr + 0x10 + len(data))) % 0x1000)
    for i, t in enumerate(texs):
        b = bytearray(t.brti); a = at[i]
        nxt = (0x2a0 + 8 * t.mips) if i < N - 1 else brtd_hdr - a
        struct.pack_into('<III', b, 4, nxt, nxt, 0)
        struct.pack_into('<Q', b, 0x60, spos[t.name] - 2)
        struct.pack_into('<Q', b, 0x68, 0x20)
        struct.pack_into('<Q', b, 0x70, a + 0x2a0)
        struct.pack_into('<Q', b, 0x80, a + 0xa0)
        struct.pack_into('<Q', b, 0x88, a + 0x1a0)
        for k, r in enumerate(t.rel): struct.pack_into('<Q', b, 0x2a0 + 8 * k, dpos[i] + r)
        out += b
    out += bytes(brtd_hdr - len(out))
    brtd = bytearray(bx['brtd']); struct.pack_into('<I', brtd, 8, 0x10 + len(data))
    out += brtd + data
    rlt_at = len(out)
    struct.pack_into('<I', out, 0x24, N); struct.pack_into('<Q', out, 0x28, 0x198)
    struct.pack_into('<Q', out, 0x30, brtd_hdr); struct.pack_into('<Q', out, 0x38, dict_at); struct.pack_into('<Q', out, 0x40, 0x58)
    for i in range(N): struct.pack_into('<Q', out, 0x198 + 8 * i, at[i])
    p0 = {0x28, 0x38, 0x40} | {0x198 + 8 * i for i in range(N)} | {dict_at + 0x10 + 16 * k for k in range(N + 1)}
    for a in at: p0 |= {a + 0x60, a + 0x68, a + 0x70, a + 0x80, a + 0x88}
    p1 = {0x30} | {a + 0x2a0 + 8 * k for a, t in zip(at, texs) for k in range(t.mips)}
    e0, e1 = rlt_entries(p0), rlt_entries(p1)
    rlt = b'_RLT' + struct.pack('<III', rlt_at, 2, 0)
    rlt += struct.pack('<QIIII', 0, 0, end_brti, 0, len(e0))
    rlt += struct.pack('<QIIII', 0, brtd_hdr, 0x10 + len(data), len(e0), len(e1))
    for e in e0 + e1: rlt += struct.pack('<IHBB', *e)
    out += rlt
    struct.pack_into('<I', out, 0x10, spos[fname]); struct.pack_into('<H', out, 0x16, str_at)
    struct.pack_into('<I', out, 0x18, rlt_at); struct.pack_into('<I', out, 0x1c, len(out))
    return bytes(out)

# ---------------------------------------------------------------- block-linear (Tegra X1), 16-byte elements
def level_geom(t, lv, bw=8, bh_px=8):
    w = max(1, t.w >> lv); h = max(1, t.h >> lv)
    W = (w + bw - 1) // bw; Hh = (h + bh_px - 1) // bh_px
    bh = 1 << t.bhlog
    while bh > 1 and Hh <= (bh // 2) * 8: bh //= 2
    return w, h, W, Hh, bh
def addrs(W, Hh, bh, bpp=16):
    """byte offset of every element (row-major [Hh, W]) inside the level; returns array [Hh, W].
    GOB = 64 bytes x 8 rows; the bit order inside the GOB was fitted on the game's ASTC data (W1_000_BC decodes clean,
    lower mips match a box-downsampled level 0)."""
    x = (np.arange(W) * bpp)[None, :]; y = np.arange(Hh)[:, None]
    gx = (W * bpp + 63) // 64
    a = (y // (8 * bh)) * gx * bh * 512 + (x // 64) * bh * 512 + ((y % (8 * bh)) // 8) * 512 \
        + ((x % 64) // 32) * 256 + ((y % 8) // 4) * 128 + ((x % 32) // 16) * 64 + ((y % 4) // 2) * 32 + (y % 2) * 16 + (x % 16)
    return a
def level_blocks(t, lv):
    """linear [Hh, W, 16] ASTC blocks of mip lv"""
    w, h, W, Hh, bh = level_geom(t, lv); a = addrs(W, Hh, bh)
    r = np.frombuffer(t.data, dtype=np.uint8)[t.rel[lv]:]
    return np.stack([r[a + c] for c in range(16)], -1)
def put_level_blocks(data, t, lv, blocks):
    w, h, W, Hh, bh = level_geom(t, lv); a = addrs(W, Hh, bh)
    buf = np.frombuffer(bytes(data), dtype=np.uint8).copy()
    for c in range(16): buf[t.rel[lv] + a + c] = blocks[..., c]
    return buf.tobytes()

# ---------------------------------------------------------------- ASTC through astcenc
ASTCENC = '/usr/bin/astcenc'
def _hdr(W, Hh):
    return struct.pack('<I', 0x5CA1AB13) + bytes([8, 8, 1]) + (W * 8).to_bytes(3, 'little') + (Hh * 8).to_bytes(3, 'little') + (1).to_bytes(3, 'little')
def astc_decode(blocks, srgb=True):
    """blocks [Hh, W, 16] -> RGBA uint8 [Hh*8, W*8, 4]"""
    Hh, W = blocks.shape[:2]
    with tempfile.TemporaryDirectory() as td:
        a = os.path.join(td, 'i.astc'); o = os.path.join(td, 'o.png')
        open(a, 'wb').write(_hdr(W, Hh) + np.ascontiguousarray(blocks).tobytes())
        subprocess.run([ASTCENC, '-ds' if srgb else '-dl', a, o, '-silent'], check=True, stdout=subprocess.DEVNULL)
        return np.asarray(Image.open(o).convert('RGBA'))
def astc_encode(img, srgb=True, quality='-thorough'):
    """RGBA uint8 [Hh*8, W*8, 4] -> blocks [Hh, W, 16]"""
    h, w = img.shape[:2]; assert h % 8 == 0 and w % 8 == 0
    with tempfile.TemporaryDirectory() as td:
        i = os.path.join(td, 'i.png'); a = os.path.join(td, 'o.astc')
        Image.fromarray(np.ascontiguousarray(img), 'RGBA').save(i)
        subprocess.run([ASTCENC, '-cs' if srgb else '-cl', i, a, '8x8', quality, '-silent'], check=True, stdout=subprocess.DEVNULL)
        b = open(a, 'rb').read(); assert len(b) == 16 + (w // 8) * (h // 8) * 16
        return np.frombuffer(b[16:], dtype=np.uint8).reshape(h // 8, w // 8, 16)

# ---------------------------------------------------------------- bfres
def bfres_check(d):
    assert d[:8] == b'FRES    ' and I(d, 0x1c) == len(d)
    rlt = I(d, 0x18); assert d[rlt:rlt + 4] == b'_RLT' and I(d, rlt + 4) == rlt
    ns = I(d, rlt + 8); secs = [list(struct.unpack_from('<QIIII', d, rlt + 0x10 + 0x18 * i)) for i in range(ns)]
    return rlt, secs
def bfres_bntx(d):
    """(offset, size) of the single embedded external file (the BNTX); asserts the layout these files have:
    one external file, it is the whole last relocation section, and the relocation table follows it 4 KB-aligned."""
    rlt, secs = bfres_check(d)
    arr = Q(d, 0xb8); dic = Q(d, 0xc0); assert I(d, dic + 4) == 1, 'expected one external file'
    off, size = Q(d, arr), I(d, arr + 8)
    assert d[off:off + 4] == b'BNTX' and I(d, off + 0x1c) == size
    last = secs[-1]; assert last[1] == off and last[2] == ((size + 0xfff) & ~0xfff) and off + last[2] == rlt
    return arr, off, size
def bfres_replace_bntx(d, newx):
    d = bytearray(d); rlt, secs = bfres_check(d); arr, off, size = bfres_bntx(d)
    tail = bytes(d[rlt:]); ns = len(secs)
    body = bytes(newx) + bytes((-len(newx)) % 0x1000)
    nd = bytearray(d[:off]) + body; nrlt = len(nd)
    nd += tail
    struct.pack_into('<I', nd, arr + 8, len(newx))
    struct.pack_into('<I', nd, 0x18, nrlt); struct.pack_into('<I', nd, 0x1c, len(nd))
    struct.pack_into('<I', nd, nrlt + 4, nrlt)
    struct.pack_into('<I', nd, nrlt + 0x10 + 0x18 * (ns - 1) + 0x0c, len(body))
    return bytes(nd)

def half(b): return np.frombuffer(b, dtype='<f2').astype(float)
def bfres_shapes(d):
    """[(shape name, positions [n,3], uv0 [n,2] or None, triangles [m,3])] for every FSHP (LOD 0 mesh)."""
    rlt, secs = bfres_check(d); base = Q(d, Q(d, 0xb0) + 8)   # buffer memory pool info (+0xb0): data offset
    assert base == secs[1][1], (hex(base), secs)
    out = []
    md = Q(d, 0x28); assert d[md:md + 4] == b'FMDL' and H(d, 0xdc) == 1, 'expected one model'
    sa = Q(d, md + 0x28); ns = H(d, md + 0x6a)
    for si in range(ns):
        o = sa + 0x60 * si; assert d[o:o + 4] == b'FSHP'
        name = sstr(d, Q(d, o + 8)).decode(); v = Q(d, o + 0x10); m = Q(d, o + 0x18)
        assert d[v:v + 4] == b'FVTX'
        aa = Q(d, v + 8); stride_arr = Q(d, v + 0x38); bufoff = I(d, v + 0x48); na, nb = d[v + 0x4c], d[v + 0x4d]; nv = I(d, v + 0x50)
        size_arr = Q(d, v + 0x30)
        sizes = [I(d, size_arr + 0x10 * k) for k in range(nb)]; strides = [I(d, stride_arr + 0x10 * k) for k in range(nb)]
        starts = []; p = base + bufoff
        for k in range(nb): starts.append(p); p += sizes[k]; p = (p + 7) & ~7
        attrs = {}
        for k in range(na):
            a = aa + 0x10 * k; an = sstr(d, Q(d, a)).decode(); fmt = struct.unpack_from('>H', d, a + 8)[0]
            aoff = H(d, a + 0x0c); bi = d[a + 0x0e]
            raw = np.frombuffer(bytes(d[starts[bi]:starts[bi] + strides[bi] * nv]), dtype=np.uint8).reshape(nv, strides[bi])
            attrs[an] = (fmt, raw[:, aoff:])
        f, r = attrs['_p0']; assert f in (0x0518, 0x0515), hex(f)
        # Half4 class shields store XYZ in the first three components.
        dtype = np.dtype('<f4' if f == 0x0518 else '<f2')
        pos = np.frombuffer(np.ascontiguousarray(r[:, :3*dtype.itemsize]).tobytes(), dtype=dtype).reshape(nv, 3).astype(float)
        uv = None
        if '_u0' in attrs:
            f, r = attrs['_u0']; assert f in (0x0512, 0x0112, 0x0212, 0x0517), hex(f)   # half x2 / unorm16 x2 / snorm16 x2 / float x2 (CD_355b)
            rb = np.ascontiguousarray(r[:, :4]).tobytes()
            if f == 0x0517: uv = np.frombuffer(np.ascontiguousarray(r[:, :8]).tobytes(), dtype='<f4').astype(float).reshape(nv, 2)
            elif f == 0x0512: uv = half(rb).reshape(nv, 2)
            elif f == 0x0112: uv = (np.frombuffer(rb, dtype='<u2').astype(float) / 65535.0).reshape(nv, 2)
            else: uv = np.maximum(np.frombuffer(rb, dtype='<i2').astype(float) / 32767.0, -1.0).reshape(nv, 2)
        # mesh 0 = LOD 0
        prim, ifmt, icnt, first = I(d, m + 0x24), I(d, m + 0x28), I(d, m + 0x2c), I(d, m + 0x30)
        foff = I(d, m + 0x20); assert prim == 3 and ifmt == 1, (prim, ifmt)
        idx = np.frombuffer(bytes(d[base + foff:base + foff + 2 * icnt]), dtype='<u2').astype(int) + first
        out.append((name, pos, uv, idx.reshape(-1, 3), attrs))
    return out

# ---------------------------------------------------------------- matb
def _cs(b): return b.split(b'\0')[0]
def matb_parse(d):
    ver, u1, nm = struct.unpack_from('<HHI', d, 0); p = 8; mats = []
    for _ in range(nm):
        m = dict(name=d[p:p + 32], grp=d[p + 32:p + 48], shader=_cs(d[p + 48:p + 80]))
        npar, ntex = struct.unpack_from('<II', d, p + 80); p += 88
        m['extra'] = d[p:p + (8 if ver == 2 else 4)]; p += len(m['extra'])
        m['params'] = []
        for _k in range(npar):
            c = I(d, p + 32); m['params'].append((_cs(d[p:p + 32]), list(struct.unpack_from('<%df' % c, d, p + 36)), d[p:p + 32])); p += 36 + 4 * c
        m['texs'] = []
        for _k in range(ntex): m['texs'].append(d[p:p + 0x80]); p += 0x80
        mats.append(m)
    assert p == len(d)
    return dict(ver=ver, u1=u1, mats=mats)
def matb_build(mb):
    out = bytearray(struct.pack('<HHI', mb['ver'], mb['u1'], len(mb['mats'])))
    for m in mb['mats']:
        sh = m['shader']; assert len(sh) < 32
        out += m['name'] + m['grp'] + sh + bytes(32 - len(sh)) + struct.pack('<II', len(m['params']), len(m['texs'])) + m['extra']
        for nm, v, raw in m['params']:
            nb = raw if raw is not None else nm + bytes(32 - len(nm))
            out += nb + struct.pack('<I', len(v)) + struct.pack('<%df' % len(v), *v)
        for t in m['texs']: out += t
    return bytes(out)
def matb_tex_entry(slot_hash, name, file_hash8):
    e = bytearray(0x80); struct.pack_into('<I', e, 0, slot_hash); e[4:4 + len(name)] = name; e[0x2c:0x34] = file_hash8
    return bytes(e)
