"""Minimal BC7 decoder + Tegra block-linear deswizzle + PNG writer (stdlib only), to look at game icon textures."""
import struct, zlib
P2 = [0xcccc,0x8888,0xeeee,0xecc8,0xc880,0xfeec,0xfec8,0xec80,0xc800,0xffec,0xfe80,0xe800,0xffe8,0xff00,0xfff0,0xf000,
      0xf710,0x008e,0x7100,0x08ce,0x008c,0x7310,0x3100,0x8cce,0x088c,0x3110,0x6666,0x366c,0x17e8,0x0ff0,0x718e,0x399c,
      0xaaaa,0xf0f0,0x5a5a,0x33cc,0x3c3c,0x55aa,0x9696,0xa55a,0x73ce,0x13c8,0x324c,0x3bdc,0x6996,0xc33c,0x9966,0x0660,
      0x0272,0x04e4,0x4e40,0x2720,0xc936,0x936c,0x39c6,0x639c,0x9336,0x9cc6,0x817e,0xe718,0xccf0,0x0fcc,0x7744,0xee22]
P3 = ["aabbaabbaaccaacc"]  # placeholder replaced below
P3 = [0xaa685050,0x6a5a5040,0x5a5a4200,0x5450a0a8,0xa5a50000,0xa0a05050,0x5555a0a0,0x5a5a5050,0xaa550000,0xaa555500,
      0xaaaa5500,0x90909090,0x94949494,0xa4a4a4a4,0xa9a59450,0x2a0a4250,0xa5945040,0x0a425054,0xa5a5a500,0x55a0a0a0,
      0xa8a85454,0x6a6a4040,0xa4a45000,0x1a1a0500,0x0050a4a4,0xaaa59090,0x14696914,0x69691400,0xa08585a0,0xaa821414,
      0x50a4a450,0x6a5a0200,0xa9a58000,0x5090a0a8,0xa8a09050,0x24242424,0x00aa5500,0x24924924,0x24499224,0x50a50a50,
      0x500aa550,0xaaaa4444,0x66660000,0xa5a0a5a0,0x50a050a0,0x69286928,0x44aaaa44,0x66666600,0xaa444444,0x54a854a8,
      0x95809580,0x96969600,0xa85454a8,0x80959580,0xaa141414,0x96960000,0xaaaa1414,0xa05050a0,0xa0a5a5a0,0x96000000,
      0x40804080,0xa9a8a9a8,0xaaaaaa44,0x2a4a5254]
A2 = [15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,2,8,2,2,8,8,15,2,8,2,2,8,8,2,2,15,15,6,8,2,8,15,15,2,8,2,2,2,15,15,6,
      6,2,6,8,15,15,2,2,15,15,15,15,15,2,2,15]
A3a = [3,3,15,15,8,3,15,15,8,8,6,6,6,5,3,3,3,3,8,15,3,3,6,10,5,8,8,6,8,5,15,15,8,15,3,5,6,10,8,15,15,3,15,5,15,15,15,15,3,15,5,5,
       5,8,5,10,5,10,8,13,15,12,3,3]
A3b = [15,8,8,3,15,15,3,8,15,15,15,15,15,15,15,8,15,8,15,3,15,8,15,8,3,15,6,10,15,15,10,8,15,3,15,10,10,8,9,10,6,15,8,15,3,6,6,8,
       15,3,15,15,15,15,15,15,15,15,15,15,3,15,15,8]
W = {2: [0,21,43,64], 3: [0,9,18,27,37,46,55,64], 4: [0,4,9,13,17,21,26,30,34,38,43,47,51,55,60,64]}
MODES = [  # ns, pb, rb, isb, cb, ab, epb, spb, ib, ib2
    (3,4,0,0,4,0,1,0,3,0),(2,6,0,0,6,0,0,1,3,0),(3,6,0,0,5,0,0,0,2,0),(2,6,0,0,7,0,1,0,2,0),
    (1,0,2,1,5,6,0,0,2,3),(1,0,2,0,7,8,0,0,2,2),(1,0,0,0,7,7,1,0,4,0),(2,6,0,0,5,5,1,0,2,0)]
class Bits:
    def __init__(s, b): s.v = int.from_bytes(b, 'little'); s.p = 0
    def r(s, n): x = (s.v >> s.p) & ((1 << n) - 1); s.p += n; return x
def part(ns, p, i):
    if ns == 1: return 0
    if ns == 2: return (P2[p] >> i) & 1
    return (P3[p] >> (2 * i)) & 3
def anchor(ns, p, sub):
    if sub == 0: return 0
    if ns == 2: return A2[p]
    return A3a[p] if sub == 1 else A3b[p]
def block(b):
    if len(b) < 16 or b[0] == 0: return [(0, 0, 0, 0)] * 16
    m = 0
    while not (b[0] >> m) & 1: m += 1
    ns, pb, rb, isb, cb, ab, epb, spb, ib, ib2 = MODES[m]
    B = Bits(b); B.r(m + 1)
    p = B.r(pb); rot = B.r(rb); isel = B.r(isb)
    n = ns * 2
    c = [[B.r(cb) for _ in range(n)] for _ in range(3)]
    a = [B.r(ab) for _ in range(n)] if ab else [255] * n
    if epb: pbit = [B.r(1) for _ in range(n)]
    elif spb: sp = [B.r(1) for _ in range(ns)]; pbit = [sp[k // 2] for k in range(n)]
    else: pbit = None
    def ex(v, bits, pb_):
        if pb_ is not None: v = (v << 1) | pb_; bits += 1
        v <<= (8 - bits); return v | (v >> bits)
    E = []
    for k in range(n):
        q = pbit[k] if pbit else None
        rgb = [ex(c[ch][k], cb, q) for ch in range(3)]
        al = ex(a[k], ab, q) if ab else 255
        E.append(rgb + [al])
    idx = []
    for i in range(16):
        s = part(ns, p, i); an = anchor(ns, p, s) == i
        idx.append(B.r(ib - (1 if an else 0)))
    idx2 = []
    if ib2:
        for i in range(16): idx2.append(B.r(ib2 - (1 if i == 0 else 0)))
    out = []
    for i in range(16):
        s = part(ns, p, i); e0, e1 = E[2 * s], E[2 * s + 1]
        if ib2:
            ci, ai = (idx[i], idx2[i]) if not isel else (idx2[i], idx[i])
            cbits, abits = (ib, ib2) if not isel else (ib2, ib)
            wc, wa = W[cbits][ci], W[abits][ai]
        else:
            wc = wa = W[ib][idx[i]]
        px = [((64 - wc) * e0[ch] + wc * e1[ch] + 32) >> 6 for ch in range(3)] + [((64 - wa) * e0[3] + wa * e1[3] + 32) >> 6]
        if rot: px[3], px[rot - 1] = px[rot - 1], px[3]
        out.append(tuple(px))
    return out
def gob_addr(xb, y, bpr, bh):
    gobs_x = (bpr + 63) // 64
    return ((y // (8 * bh)) * gobs_x * bh * 512 + (xb // 64) * bh * 512 + ((y % (8 * bh)) // 8) * 512 +
            ((xb % 64) // 32) * 256 + ((y % 8) // 4) * 128 + ((xb % 32) // 16) * 64 + ((y % 4) // 2) * 32 + (y % 2) * 16 + (xb % 16))
def decode(data, w, h, bh):
    bw, bhgt = (w + 3) // 4, (h + 3) // 4; img = [[(0, 0, 0, 0)] * w for _ in range(h)]
    for by in range(bhgt):
        for bx in range(bw):
            a = gob_addr(bx * 16, by, bw * 16, bh); px = block(data[a:a + 16])
            for i in range(16):
                x, y = bx * 4 + i % 4, by * 4 + i // 4
                if x < w and y < h: img[y][x] = px[i]
    return img
def png(path, img, scale=1):
    h, w = len(img), len(img[0]); raw = b''
    for y in range(h * scale):
        row = img[y // scale]; raw += b'\0' + b''.join(bytes(row[x // scale]) for x in range(w * scale))
    def ch(t, d): c = t + d; return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w * scale, h * scale, 8, 6, 0, 0, 0)) +
                           ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
def decode_rgba(data, w, h, bh):
    img = [[(0, 0, 0, 0)] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            a = gob_addr(x * 4, y, w * 4, bh); img[y][x] = tuple(data[a:a + 4])
    return img
def decode_any(t):
    b = t.brti; w, h = struct.unpack_from('<II', b, 0x24); fmt = struct.unpack_from('<I', b, 0x1c)[0]
    bh = 1 << struct.unpack_from('<I', b, 0x34)[0]
    if fmt >> 8 == 0x0b: return decode_rgba(t.data, w, h, bh)
    if fmt >> 8 == 0x20: return decode(t.data, w, h, bh)
    raise ValueError(hex(fmt))
