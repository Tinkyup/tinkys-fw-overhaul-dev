"""Owner 2026-12-02: NG+ Dietrich ch4, Smyrnos's combat-art upgrade tutorial (hub facility DitSkillReinforce) soft-locks
when every art is already upgraded. Found: while the variable 拠点_施設_機能強制 is set (forced facility), the art list
(ProcReinforceSkillMenu, vtable 0x20D7D48) blocks B (cancel, vtable +0x328 = 0x170B370) and L / R (unit switch, +0x330
0x170B3F0 / +0x338 0x170B620) unless its +0x468 returns true, and for this menu +0x468 (0x170BE40) always returns 0,
so the only way out is an upgrade. Patch (base IPS, 3 new records): the 'tbz w0, #0, <blocked>' after that call becomes
nop in all three: B and L / R work as outside the tutorial. Records listed in bak_tutocancel/written.json."""
import os, struct, json, capstone
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; WR = '/home/claude/p1rec/bak_tutocancel/written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
mem = open('/home/claude/exefs/main.mem', 'rb').read(); md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
SITES = {0x170b3bc: 0x170b3e0, 0x170b43c: 0x170b460, 0x170b66c: 0x170b690}
new = []
for a, t in SITES.items():
    i = next(md.disasm(mem[a:a + 4], a)); assert (i.mnemonic, i.op_str) == ('tbz', 'w0, #0, #%#x' % t), (hex(a), i.op_str)
    j = next(md.disasm(mem[a - 4:a], a - 4)); assert j.mnemonic == 'blr', j.mnemonic
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), hex(a)
    RECS[o] = bytearray(struct.pack('<I', 0xD503201F)); new.append(o)
out = bytearray(b'IPS32')
for a in sorted(RECS): out += struct.pack('>IH', a, len(RECS[a])) + bytes(RECS[a])
open(BP, 'wb').write(bytes(out + b'EEOF')); json.dump(sorted(new), open(WR, 'w'))
print('records', len(RECS), 'new', [hex(x - 0x100) for x in new])
