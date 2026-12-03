"""Owner 2026-12-02 (screenshots: the Abilities list scrolls, the section bookends Personal / Class / Mounted stay put):
the label setup 0x15EC580 (vtable 0x208DAC8) has two branches. Mode 2 (menu +0x438 == 2) walks section table 0x22995C8,
places each label with 0x15ED2B0 and keeps (label pane, section index) in the vector at menu +0x440; the update
0x15EC860 (vtable 0x208DAF0) re-places every kept label on its section's first row (0x15ED4E0) - labels follow the list.
The other branch (the Abilities menu, table 0x22995B0) only places the labels once and keeps nothing, so they stay where
the unscrolled list had its rows; the game's list never scrolled before the mod added rows.
Patch (base IPS, 3 words): after that branch's own 0x15B0F30 call, 0x15EC78C / 90 / 94 'adrp x21 / add x21 / ldp' ->
'adrp x24, 0x2299000 / add x24, x24, #0x5B0 / b 0x15EC618': the mode-2 loop runs on table 0x22995B0, so the labels are
kept and re-placed too (the first label, Equipped, is placed but not kept, as in mode 2). Records: bak_sublabel/written.json."""
import os, sys, struct, json
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; WR = '/home/claude/p1rec/bak_sublabel/written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x15ec788, 'bl #0x15b0f30'); chk(0x15ec78c, 'adrp x21, #0x2299000'); chk(0x15ec790, 'add x21, x21, #0x5b0')
chk(0x15ec794, 'ldp x8, x9, [x21]'); chk(0x15ec610, 'adrp x24, #0x2299000'); chk(0x15ec614, 'add x24, x24, #0x5c8')
chk(0x15ec618, 'ldp x8, x9, [x24]'); chk(0x15ec694, 'ldp x1, x2, [x8, #0x28]'); chk(0x15ec7b4, 'ldp x1, x2, [x8, #8]')
assert struct.unpack_from('<Q', mem, 0x208daf0)[0] == 0x15ec860 and struct.unpack_from('<Q', mem, 0x208dac8)[0] == 0x15ec580
words = {0x15ec78c: adrp(0x15ec78c, 0x2299000, 24), 0x15ec790: asm('add x24,x24,#0x5b0'), 0x15ec794: b(0x15ec794, 0x15ec618, False)}
new = []
for a, w in words.items():
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), hex(a)
    RECS[o] = bytearray(struct.pack('<I', w)); new.append(o)
out = bytearray(b'IPS32')
for a in sorted(RECS): out += struct.pack('>IH', a, len(RECS[a])) + bytes(RECS[a])
open(BP, 'wb').write(bytes(out + b'EEOF')); json.dump(sorted(new), open(WR, 'w'))
for a in words: print(hex(a), next(md.disasm(struct.pack('<I', words[a]), a)).op_str)
