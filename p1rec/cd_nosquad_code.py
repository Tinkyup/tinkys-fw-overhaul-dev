"""Owner 2026-12-06: "remove ALL Squad number references on my units in all my clear data - make the game not write squad
number to clear data". Code half (save half: cd_nosquad_save.py).
Traced (research 2026-12-06, disassembly re-checked below):
  unit+0x1A0 bits 0x100000 = in a squad, 0x80000 = squad leader (leader set in the lambda at 0x97F810); unit+0x1F5 = squad
  number, 0-based, 0xFF = none (the game's own remove-from-squad 0x97FB34 / 0x1767C30 writes 0xFF and clears the bits);
  readers do 'flags & 0x100000 ? [0x1F5] : -1' (0x97F43C, 0x12347BC).
  Store-all 0x8F1D50 -> 0x8F9640 per army unit; the record is the full unit copy 0x6C5460 (copies 0x1A0 at 0x6C56CC and
  0x1F5 at 0x6C5560), then 'bl 0x6D1200' with x0 = record on both paths that make a record: 0x8F978C (Part 3 slot-9
  overwrite) and 0x8F97B4 (new record). Records merged into slots 1-8 (0x6E47A0) never touch either field.
Patch (base IPS, records in bak_cdnosquad/written.json): both 'bl 0x6D1200' -> 'bl STUB'; STUB clears bits 0x180000 of
[x0+0x1A0], stores 0xFF at [x0+0x1F5], then tail-calls 0x6D1200 (sp / x30 unchanged, w8 scratch).
Not verified: 0x8F1F20 (from 0x9CC22C) also runs 0x6C5460 into game state +0xA8; whether that is clear data is not known.
In place: removes its own records first; run again after any script that rebuilds the IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_cdnosquad/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
H1, H2, TGT = 0x8f978c, 0x8f97b4, 0x6d1200
chk(H1, 'bl #0x6d1200'); chk(H2, 'bl #0x6d1200')
assert '0x1a0' in next(md.disasm(bytes(mem[0x6c56cc:0x6c56d0]), 0x6c56cc)).op_str, 'unit copy of +0x1A0 not at 0x6C56CC'
assert '0x1f5' in next(md.disasm(bytes(mem[0x6c5560:0x6c5564]), 0x6c5560)).op_str, 'unit copy of +0x1F5 not at 0x6C5560'
for h in (H1, H2): assert cover(h) is None, hex(h)
G = Gaps(0x1500000, 0x1600000)
labels, code = G.assemble([('L', 'ST'), 'ldr w8,[x0,#0x1a0]', 'and w8,w8,#0xffe7ffff', 'str w8,[x0,#0x1a0]',
                           'mov w8,#0xff', 'strb w8,[x0,#0x1f5]', 'b @0x6d1200'])
code[H1] = b(H1, labels['ST'], True); code[H2] = b(H2, labels['ST'], True)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x) if isinstance(x, int) else x)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
# read back: hooks call the stub, the stub's words as intended
cur = open(BP, 'rb').read(); RB = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RB[a] = cur[p:p + n]; p += n
def word(a): return RB[a + 0x100]
for h in (H1, H2):
    i = next(md.disasm(word(h), h)); assert i.mnemonic == 'bl' and int(i.op_str.lstrip('#'), 16) == labels['ST'], (hex(h), i.op_str)
out = []; a = labels['ST']
for _ in range(6):
    i = next(md.disasm(word(a), a)); out.append(i.mnemonic + ' ' + i.op_str)
    if i.mnemonic == 'b': a = int(i.op_str.lstrip('#'), 16) if int(i.op_str.lstrip('#'), 16) != TGT else a + 4
    else: a += 4
print('stub at', hex(labels['ST']), out, 'records', len(new))
