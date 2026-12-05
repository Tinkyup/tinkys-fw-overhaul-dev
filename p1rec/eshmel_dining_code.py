"""Owner 2026-12-05: Eshmel (guest, not yet recruited, Part 1) shows "Absent" in the dining unit menu and can't be
invited, though he was standing in Dagsion; "only fix it for eshmel".
Game code (checked): the facility unit flags (halfword entry +0x30) are built in 0x148E480. The menu cell (0x15A7B00, via
0x161B204 / 0x161B84C) shows MID_Menu_Cause_NotPerson_Absence ("Absent") when bit 0 is set. Bit 0 has two sources:
  - 0x148E5E4: the unit's squad (entry +0x38) is not the current one (squad count 部隊編成_部隊数, 0x1357D00 / 0x13577E0);
  - 0x148E77C: force 8 (guest flag 2 / 0x40 from 0x8534F0) and the person is not in the list at [[0x2286EB8]+0x38]
    (compared by [person+0x18]+0x688). What that list holds is not established.
Which of the two set it for Eshmel is not known, so the patch clears bit 0 after both.
Patch (base IPS): 0x148E7E8 (adrp x8, 0x207D000; every path of 0x148E480 reaches it after all flag bits are set) -> b ES:
  unit [x21], person [unit+0x188]; if the person roster byte +0x30 == 39 (only PID_イシュマール) and Part ([0x220AB10]+0x3C)
  != 3 -> clear bit 0 of [x21+0x30]; then the replaced adrp and back to 0x148E7EC. x9 / x10 are free there (x9 written at
  0x148E820 before use, x10 not read again).
Base IPS, in place; records p1rec/bak_eshdining/written.json; first-run backup bak_eshdining/base.ips."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_eshdining/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
SITE, BACK = 0x148e7e8, 0x148e7ec
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x148e5e4, 'orr w8, w8, #1'); chk(0x148e77c, 'orr w8, w8, #1'); chk(0x148e7bc, 'strh w8, [x21, #0x30]')
chk(0x148e7c4, 'tbz w8, #2, #0x148e7e8'); chk(0x148e7e4, 'strh w8, [x21, #0x30]')
chk(SITE, 'adrp x8, #0x207d000'); chk(BACK, 'add x8, x8, #0x1f8'); chk(0x148e820, 'ldr x9, [x0]')
assert cover(SITE) is None, 'site already patched'
items = ['ldr x9,[x21]', 'cbz x9,{go}', 'ldr x9,[x9,#0x188]', 'cbz x9,{go}', 'ldrb w10,[x9,#0x30]', 'cmp w10,#0x27', 'b.ne {go}',
         'adrp x9,0x220a000', 'ldr x9,[x9,#0xb10]', 'cbz x9,{go}', 'ldr w10,[x9,#0x3c]', 'cmp w10,#3', 'b.eq {go}',
         'ldrh w10,[x21,#0x30]', 'and w10,w10,#0xfffe', 'strh w10,[x21,#0x30]',
         ('L', 'go'), 'adrp x8,0x207d000', 'b @%#x' % BACK]
WIN = (0x600000, 0x1a00000)
G = Gaps(*WIN)
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + q) in U for a in code if a != SITE for q in range(4)), 'overlap'
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
for a in sorted(code): print(hex(a), *(lambda t: (t.mnemonic, t.op_str))(next(md.disasm(bytes(m[a:a + 4]), a))))
print('Eshmel dining Absent cleared: stub', hex(START), 'words', len(new))
