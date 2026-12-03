"""Code patch 'Recruit Without Story Switch': the per-person switch 勧誘_<name> (turned on once per route by the timeline
step メインスカウト許可) is no longer required. 0x911ef4: scout check, switch value 0 -> 'cannot scout' (mask 0x10);
0xeb0358: hub-side 'has anyone here the switch on' test. Both 'cbz w8' become nop. A person with no such flag at all
(not a registered character) was still refused; owner 2026-12-02 (a user's older save never created 勧誘_ソレル /
勧誘_ライラー, so both stayed Not Recruitable with this folder on): a switch that does not exist in the save now counts
as on too. 0x911eec 'cbz x0, 0x911fa8' (variable missing -> 0x10) -> 'cbz x0, 0x911ef8' (go on with the scout checks);
0xeb0350 'cbz x0, 0xeb0240' (missing -> try the next person) -> 'cbz x0, 0xeb035c' (return 1)."""
import struct, os, capstone
mem = bytearray(open('/home/claude/exefs/main.mem', 'rb').read())
d = open('/home/claude/exefs/in/main', 'rb').read(); bid = d[0x40:0x60].hex().upper()
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
P = [(0x911ef4, 'scout check: switch off -> not recruitable'), (0xeb0358, 'hub: switch off -> no recruit prompt')]
ips = bytearray(b'IPS32')
for a, what in P:
    ins = next(md.disasm(bytes(mem[a:a + 4]), a)); assert ins.mnemonic == 'cbz' and ins.op_str.startswith('w8,'), (hex(a), ins.mnemonic, ins.op_str)
    prev = next(md.disasm(bytes(mem[a - 4:a]), a - 4)); assert prev.mnemonic == 'ldr' and prev.op_str == 'w8, [x0, #0x20]', prev.op_str
    print('%08x %s %s -> nop   (%s)' % (a, ins.mnemonic, ins.op_str, what))
    ips += struct.pack('>IH', a + 0x100, 4) + struct.pack('<I', 0xD503201F)
def cbz_x0(a, t): return 0xB4000000 | ((((t - a) >> 2) & 0x7FFFF) << 5)
for a, old, new, what in ((0x911eec, 0x911fa8, 0x911ef8, 'scout check: switch missing -> go on'),):   # 0xEB0350 dropped 2026-12-02: that function only tests four fixed characters (PID_ピーテル, PID_エスメラルダ, PID_グザラン, PID_ザーコネ), not the recruit prompt
    ins = next(md.disasm(bytes(mem[a:a + 4]), a)); assert ins.mnemonic == 'cbz' and ins.op_str == 'x0, #%#x' % old, (hex(a), ins.op_str)
    nxt = next(md.disasm(bytes(mem[a + 4:a + 8]), a + 4)); assert nxt.op_str == 'w8, [x0, #0x20]', nxt.op_str
    w = cbz_x0(a, new); chk = next(md.disasm(struct.pack('<I', w), a)); assert chk.op_str == 'x0, #%#x' % new, chk.op_str
    print('%08x cbz x0 %#x -> %#x   (%s)' % (a, old, new, what))
    ips += struct.pack('>IH', a + 0x100, 4) + struct.pack('<I', w)
ips += b'EEOF'
out = '/home/claude/out143/04007EF01F8AE000/Recruit Without Story Switch/exefs'; os.makedirs(out, exist_ok=True)
open(out + '/' + bid + '.ips', 'wb').write(ips); print(out, bid[:12], len(ips))
ref = open('/home/claude/out143/04007EF01F8AE000/Cheaper Merges/exefs/' + os.listdir('/home/claude/out143/04007EF01F8AE000/Cheaper Merges/exefs')[0], 'rb').read()
print('reference patch header', ref[:5], 'same name', os.listdir('/home/claude/out143/04007EF01F8AE000/Cheaper Merges/exefs')[0] == bid + '.ips', ref[5:15].hex())
