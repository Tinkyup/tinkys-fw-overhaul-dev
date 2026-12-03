"""Owner 2026-12-02: Stats page layout: L_Person01 / L_Person02 under L_Person00 (copies of it with its usd1), and every
later row of the right column (L_Info_JobSkill .. L_Ride00) moved down 2 pitches (96). Works on the mod's current
Common.arc (which already has L_Job03 from mklayout.py); backup bak_pslots/Common.arc.zst. Idempotent."""
import struct, sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude/exefs'); import sarc, bflyt
Z = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Common.arc.zst'; BK = '/home/claude/p1rec/bak_pslots/Common.arc.zst'
if not os.path.exists(BK): shutil.copy(Z, BK)
NAME = 'blyt/Common_UnitInfoFull_Page00.bflyt'
def nm(b, p): return b[p + 0xc:p + 0x24].split(b'\0')[0].decode()
def patch(b):
    b = bytearray(b); secs = bflyt.sections(b)
    i = next(k for k, (m, p, sz) in enumerate(secs) if m == 'prt1' and nm(b, p) == 'L_Person00')
    m, p, sz = secs[i]
    assert secs[i + 1][0] == 'usd1' and secs[i + 2][0] == 'prt1' and nm(b, secs[i + 2][1]) == 'L_Info_JobSkill'
    sz = sz + secs[i + 1][2]
    y0 = struct.unpack_from('<f', b, p + 0x30)[0]; y1 = struct.unpack_from('<f', b, secs[i + 2][1] + 0x30)[0]
    pitch = y0 - y1; assert pitch == 48, pitch
    moved = []
    for m2, p2, s2 in secs[i + 1:]:
        if m2 in ('pae1', 'pas1'): break
        if m2 == 'prt1':
            y = struct.unpack_from('<f', b, p2 + 0x30)[0]; struct.pack_into('<f', b, p2 + 0x30, y - 2 * pitch); moved.append((nm(b, p2), y - 2 * pitch))
    print(moved)
    add = b''
    for k in (1, 2):
        new = bytearray(b[p:p + sz]); new[0xc:0x24] = ('L_Person%02d' % k).encode().ljust(24, b'\0')
        struct.pack_into('<f', new, 0x30, y0 - k * pitch); add += new
    out = b[:p + sz] + add + b[p + sz:]
    struct.pack_into('<I', out, 0xc, len(out)); struct.pack_into('<H', out, 0x10, struct.unpack_from('<H', out, 0x10)[0] + 4)
    return bytes(out)
D = zstandard.ZstdDecompressor()
d = bytearray(D.decompress(open(BK, 'rb').read(), max_output_size=500_000_000)); orig = bytes(d)
ents, doff, mult = sarc.parse(d)
idx = next(k for k, e in enumerate(ents) if e[0] == NAME); n, h, s, e = ents[idx]
assert b'L_Person01' not in bytes(d[s:e])
nb = patch(bytes(d[s:e]))
while len(d) % 0x100: d.append(0)
ns = len(d); d += nb
while len(d) % 0x10: d.append(0)
hl = struct.unpack_from('<H', d, 4)[0]; ent = hl + 12 + 16 * idx
assert struct.unpack_from('<I', d, ent)[0] == h
struct.pack_into('<II', d, ent + 8, ns - doff, ns - doff + len(nb)); struct.pack_into('<I', d, 8, len(d))
e2, _, _ = sarc.parse(bytes(d)); x = [q for q in e2 if q[0] == NAME][0]; assert bytes(d[x[2]:x[3]]) == nb
assert all(bytes(d[a[2]:a[3]]) == orig[a[2]:a[3]] for a in ents if a[0] != NAME)
open(Z, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
sec = bflyt.sections(nb)
print([(nm(nb, p), struct.unpack_from('<f', nb, p + 0x30)[0]) for m, p, sz in sec if m == 'prt1' and ('Person' in nm(nb, p) or 'Ride' in nm(nb, p))])
