"""Owner 2026-12-02: master / divine classes still missing in NG+ Part 1. The game's highest-allowed-rank function
0x96C4D0 reads 兵種_許可_下級 .. 神将 (variable registry 0x9B0840 indexes 0x1E-0x22) but checks 最上 and 神将 only when
Part ([[0x220AB10]+0x3C]) == 3 (0x96C580 / 0x96C5C0 'b.ne'). Both -> nop, so the switches the NG+ stub writes
(orpheus_roam_code.py) count in Parts 1-2 too. Outside NG+ the two switches are 0 in Parts 1-2, so nothing changes there.
Caller: 0x1641824 (in 0x163EC40). Base IPS, 3 records (bak_classperm/written.json).
Owner 2026-12-03 (Part 1 master exam showed 'Salvation Arc' in red, exams still gated, no model preview): the class status
function 0x96A7C0 (callers: exam / reclass menus 0x16E98B0, 0x16ED440, ... ; about 30 calls) sets status bit 4 (locked) for
rank 4 / 5 classes (Job +0x31 & 0xFE == 4) whenever Part != 3 (0x96A954 'cmp w9, #3' / 0x96A958 'b.eq 0x96A964'); only in
Part 3 does it read the permission variable (table 0x1B70CD4 -> registry 0x21 / 0x22 = 兵種_許可_最上 / 神将) and set bit 4
when it is 0. 0x96A958 -> 'b 0x96A964': the variable decides in every Part. Outside NG+ both are 0 in Parts 1-2 (locked)."""
import os, struct, json, capstone
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_classperm/'; os.makedirs(BK, exist_ok=True); WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
mem = open('/home/claude/exefs/main.mem', 'rb').read(); md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
def ins(a): i = next(md.disasm(mem[a:a + 4], a)); return i.mnemonic + ' ' + i.op_str
assert ins(0x96c578) == 'ldr w8, [x8, #0x3c]' and ins(0x96c57c) == 'cmp w8, #3' and ins(0x96c580) == 'b.ne #0x96c5b0' and ins(0x96c584) == 'mov w0, #0x21'
assert ins(0x96c5b8) == 'ldr w8, [x8, #0x3c]' and ins(0x96c5bc) == 'cmp w8, #3' and ins(0x96c5c0) == 'b.ne #0x96c5f0' and ins(0x96c5c4) == 'mov w0, #0x22'
assert ins(0x96a940) == 'cmp w9, #4' and ins(0x96a950) == 'ldr w9, [x9, #0x3c]' and ins(0x96a954) == 'cmp w9, #3'
assert ins(0x96a958) == 'b.eq #0x96a964' and ins(0x96a95c) == 'b #0x96a9ac' and ins(0x96a9ac) == 'orr w25, w25, #4'
assert ins(0x96a964) == 'adrp x9, #0x1b70000' and ins(0x96a968) == 'add x9, x9, #0xcd4'
assert struct.unpack_from('<5I', mem, 0x1b70cd4) == (0x1e, 0x1f, 0x20, 0x21, 0x22)
W958 = 0x14000003
assert next(md.disasm(struct.pack('<I', W958), 0x96a958)).op_str == '#0x96a964'
new = []
for a in (0x96c580, 0x96c5c0):
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), 'taken %x' % a
    RECS[o] = bytearray(struct.pack('<I', 0xD503201F)); new.append(o)
o = 0x96a958 + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), 'taken 96a958'
RECS[o] = bytearray(struct.pack('<I', W958)); new.append(o)
out = bytearray(b'IPS32')
for a in sorted(RECS): out += struct.pack('>IH', a, len(RECS[a])) + bytes(RECS[a])
open(BP, 'wb').write(bytes(out + b'EEOF')); json.dump(new, open(WR, 'w'))
print('records', len(RECS), 'patched', [hex(o - 0x100) for o in new])
