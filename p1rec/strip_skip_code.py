"""Owner 2026-12-02 (approved 'Skip the strip'): at the end of Part 2 the timeline (Timeline_Com 2部終了, also the skip
blocks 2部開始スキップ / 2部中断スキップ) runs command type 68 = UnitSupplyPart23::End (0x1331080) before type 46 writes
the clear data. For every unit of the army list it calls 0x6DC780, which hands the 6 item slots to the store object
(0x715640 -> 0x8A25C0) and gives one Growth.bin 自動成長付与アイテム weapon (Da Mina +1 at rank S/A/B). So the clear data
held that weapon instead of the unit's gear. Patch (base IPS, 2 new records): the two 'bl 0x6DC780' in that routine
(0x1331360 in the list walk, 0x13313C8 for the last unit) -> nop. Units keep their gear; the rest of the routine (its
first part over 300 entries of [[0x216AFC0]+8]+0x30) is unchanged. Records listed in bak_stripskip/written.json."""
import os, struct, json, capstone, glob
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; WR = '/home/claude/p1rec/bak_stripskip/written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
mem = open('/home/claude/exefs/main.mem', 'rb').read(); md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
SITES = [0x1331360, 0x13313c8]
# no other IPS in the pack (option folders) may touch these words
for f in glob.glob(R + '**/*.ips', recursive=True):
    if f == BP: continue
    d = open(f, 'rb').read(); q = 5
    while d[q:q + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', d, q); q += 6
        for s in SITES: assert not (a <= s + 0x100 < a + n), (f, hex(s))
        q += n
new = []
for a in SITES:
    i = next(md.disasm(mem[a:a + 4], a)); assert (i.mnemonic, i.op_str) == ('bl', '#0x6dc780'), (hex(a), i.mnemonic, i.op_str)
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), hex(a)
    RECS[o] = bytearray(struct.pack('<I', 0xD503201F)); new.append(o)
out = bytearray(b'IPS32')
for a in sorted(RECS): out += struct.pack('>IH', a, len(RECS[a])) + bytes(RECS[a])
open(BP, 'wb').write(bytes(out + b'EEOF')); json.dump(sorted(new), open(WR, 'w'))
print('records', len(RECS), 'new', [hex(x - 0x100) for x in new])
