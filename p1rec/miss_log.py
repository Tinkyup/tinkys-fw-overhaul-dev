"""MEASURING build only, never shipped: value logging (svcOutputDebugString, as warcry_taunt_log.py) on top of the current IPS,
to find why War Cry shows MISS on foes. No behaviour change: every hook keeps all registers and flags.
Records bak_misslog/written.json. Use: run this LAST (after skill_limit_code.py), copy the IPS out, then `git checkout` the IPS.
Lines "FW<tag> v1 v2 v3 v4":
  R  battle run 0x794A80 entered (hook at 0x794A88): battle, return address, [battle+0x2c0c], [battle+0x2bf8]
  H  hit computed in the fight simulation (0x797248): attacker +0x1EC, defender +0x1EC, hit, [battle+0x2c0c]
  M  MISS popup branch of the map display (0x7B493C): display object, entry word 0, entry +8, entry +0xC
  D  map display, every entry that reaches 0x7B4880: entry word 0, entry +8, entry +0xC, side index byte
"""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_misslog/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
SITES = ((0x794a88, 'stp x29, x30, [sp, #0xa0]'), (0x797248, 'ldr x8, [x27, #0x38]'), (0x7b493c, 'adrp x23, #0x222e000'), (0x7b4880, 'ldr w9, [x20, #0xc]'))
for a, t in SITES: chk(a, t); assert cover(a) is None, hex(a)
PRE = ['stp x29,x30,[sp,#-0x40]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x30]']
POST = ['ldp x9,x10,[sp,#0x10]', 'ldp x11,x12,[sp,#0x20]', 'ldr x13,[sp,#0x30]', 'ldp x29,x30,[sp],#0x40']
C = [
 ('L', 'HKR')] + PRE + ['mov x10,x0', 'ldr x11,[sp,#8]', 'mov w12,#0x2c0c', 'ldr w12,[x0,x12]', 'mov w13,#0x2bf8', 'ldr w13,[x0,x13]', 'mov w9,#0x52', 'bl {LOG}'] + POST + ['stp x29,x30,[sp,#0xa0]', 'b @0x794a8c',
 ('L', 'HKH')] + PRE + ['mov x10,#0', 'mov x11,#0', 'ldr x12,[x27,#0x18]', 'cbz x12,{H1}', 'ldr w10,[x12,#0x1ec]', ('L', 'H1'), 'ldr x12,[x25,#0x18]', 'cbz x12,{H2}', 'ldr w11,[x12,#0x1ec]', ('L', 'H2'),
   'mov x12,x22', 'mov w13,#0x2c0c', 'ldr w13,[x19,x13]', 'mov w9,#0x48', 'bl {LOG}'] + POST + ['ldr x8,[x27,#0x38]', 'b @0x79724c',
 ('L', 'HKM')] + PRE + ['mov x10,x19', 'ldr w11,[x20]', 'ldr w12,[x20,#8]', 'ldr w13,[x20,#0xc]', 'mov w9,#0x4d', 'bl {LOG}'] + POST + ['adrp x23,0x222e000', 'b @0x7b4940',
 ('L', 'HKD')] + PRE + ['ldr w10,[x20]', 'ldr w11,[x20,#8]', 'ldr w12,[x20,#0xc]', 'ldrb w13,[x22,#0x10]', 'mov w9,#0x44', 'bl {LOG}'] + POST + ['ldr w9,[x20,#0xc]', 'b @0x7b4884',
 ('L', 'LOG'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x4,x5,[sp,#0x30]',
 'stp x6,x7,[sp,#0x40]', 'stp x8,x14,[sp,#0x50]', 'stp x15,x16,[sp,#0x60]', 'str x17,[sp,#0x70]', 'mrs x14,nzcv', 'str x14,[sp,#0x78]',
 'add x1,sp,#0x80', 'mov w16,#0x46', 'strb w16,[x1],#1', 'mov w16,#0x57', 'strb w16,[x1],#1', 'strb w9,[x1],#1',
 'bl {HEX}', 'mov x10,x11', 'bl {HEX}', 'mov x10,x12', 'bl {HEX}', 'mov x10,x13', 'bl {HEX}',
 'add x0,sp,#0x80', 'mov x1,#39', 'svc #0x27',
 'ldr x14,[sp,#0x78]', 'msr nzcv,x14', 'ldr x17,[sp,#0x70]', 'ldp x15,x16,[sp,#0x60]', 'ldp x8,x14,[sp,#0x50]', 'ldp x6,x7,[sp,#0x40]',
 'ldp x4,x5,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0xb0', 'ret',
 ('L', 'HEX'), 'mov w16,#0x20', 'strb w16,[x1],#1', 'mov w14,#28',
 ('L', 'HXl'), 'lsr w15,w10,w14', 'and w15,w15,#0xf', 'add w16,w15,#0x30', 'add w17,w15,#0x57', 'cmp w15,#10', 'csel w16,w16,w17,lo',
 'strb w16,[x1],#1', 'subs w14,w14,#4', 'b.ge {HXl}', 'ret']
G = fwsw.make_gaps2(gapasm)(0x1600000, 0x1900000); labels, code = G.assemble(C)
for (a, _), l in zip(SITES, ('HKR', 'HKH', 'HKM', 'HKD')): code[a] = b(a, labels[l], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(v) for k, v in labels.items() if k.startswith('HK')}, 'words', len(code))
