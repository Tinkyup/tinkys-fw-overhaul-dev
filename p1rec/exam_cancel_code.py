"""Owner 2026-12-02: NG+ chapter 5 certification-exam tutorial soft-locks when every class is already obtained (no class
can be picked). Same mechanism as the chapter-4 art tutorial (tutorial_cancel_code.py): while the variable
拠点_施設_機能強制 (hash at 0x2289538) is set, the class menu ClassChangeJobMenu (vtable 0x20C98A0) slot +0x330 =
0x16EA6E0 returns 1 instead of 3. The base menu's default for +0x330 (0x9BB290) passes the press to the child's +0xD8;
this menu returns 3 normally and 1 only in the forced state, so in the tutorial that input is swallowed and the menu can
only be left by taking an exam. Patch: 0x16EA71C 'csinc w0, w0, wzr, eq' -> nop, so it returns 3 as outside the
tutorial. Base IPS, 1 record (bak_examcancel/written.json)."""
import os, struct, json, capstone
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; WR = '/home/claude/p1rec/bak_examcancel/written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
mem = open('/home/claude/exefs/main.mem', 'rb').read(); md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
def ins(a): i = next(md.disasm(mem[a:a + 4], a)); return i.mnemonic + ' ' + i.op_str
assert struct.unpack_from('<Q', mem, 0x20c98a0 + 0x330)[0] == 0x16ea6e0
assert ins(0x16ea6fc) == 'adrp x1, #0x2289000' and ins(0x16ea700) == 'add x1, x1, #0x538'
assert ins(0x16ea70c) == 'mov w0, #3' and ins(0x16ea71c) == 'csinc w0, w0, wzr, eq' and ins(0x16ea720) == 'ldp x29, x30, [sp], #0x10'
o = 0x16ea71c + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), 'taken'
RECS[o] = bytearray(struct.pack('<I', 0xD503201F))
out = bytearray(b'IPS32')
for a in sorted(RECS): out += struct.pack('>IH', a, len(RECS[a])) + bytes(RECS[a])
open(BP, 'wb').write(bytes(out + b'EEOF')); json.dump([o], open(WR, 'w'))
print('records', len(RECS), 'patched', hex(o - 0x100))
