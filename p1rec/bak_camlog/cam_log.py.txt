"""MEASURING build only, never shipped: logs every combat camera preset change 0x10B51C0(cam, preset, flag) (hook at 0x10B51DC,
after the prologue). Records bak_camlog/written.json. Run LAST, copy the IPS out, then `git checkout` the IPS.
  C  lr of 0x10B51C0, preset index ((x1 - [[0x216CEA8]]+8) / 0x68, or ffffffff for none), preset +0x18, w2 | marker<<8
     (marker = bit 31 of scene info [[0x222C860]+8]+0x74, Shield Ally's guard scene)
  F  preset words +0x1C.. +0x64 in 5 lines (F0..F4 tag in the 4th field's top byte)
"""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_camlog/'; os.makedirs(BK, exist_ok=True)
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
SITES = ((0x10b51dc, 'cbz x1, #0x10b5388'),)
for a, t in SITES: chk(a, t); assert cover(a) is None, hex(a)
PRE = ['stp x29,x30,[sp,#-0x40]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x30]']
POST = ['ldp x9,x10,[sp,#0x10]', 'ldp x11,x12,[sp,#0x20]', 'ldr x13,[sp,#0x30]', 'ldp x29,x30,[sp],#0x40']
FL = []
for k in range(5):
    o = 0x1c + 0x10 * k
    FL += ['ldr w10,[x1,#%#x]' % o, 'ldr w11,[x1,#%#x]' % (o + 4), 'ldr w12,[x1,#%#x]' % (o + 8), 'ldr w13,[x1,#%#x]' % (o + 12) if o + 12 < 0x68 else 'mov w13,#0',
           'and w13,w13,#0xffffff', 'orr w13,w13,#%#x' % (k << 24) if k else 'nop', 'mov w9,#0x46', 'bl {LOG}']
C = [('L', 'HKC')] + PRE + ['ldr x10,[x29,#8]',
     'mov w11,#-1', 'cbz x1,{C1}', 'adrp x12,0x216c000', 'ldr x12,[x12,#0xea8]', 'ldr x12,[x12]', 'ldr x12,[x12,#8]', 'sub x11,x1,x12',
     'mov x12,#0x68', 'sdiv x11,x11,x12', ('L', 'C1'),
     'mov w12,#0', 'cbz x1,{C2}', 'ldr w12,[x1,#0x18]', ('L', 'C2'),
     'and w13,w2,#0xff', 'adrp x9,0x222c000', 'ldr x9,[x9,#0x860]', 'cbz x9,{C3}', 'ldr x9,[x9,#8]', 'cbz x9,{C3}', 'ldr w9,[x9,#0x74]',
     'lsr w9,w9,#31', 'orr w13,w13,w9,lsl #8', ('L', 'C3'), 'mov w9,#0x43', 'bl {LOG}', 'cbz x1,{C4}'] + FL + [('L', 'C4')] + POST + \
    ['cbz x1,{C5}', 'b @0x10b51e0', ('L', 'C5'), 'b @0x10b5388']
C += [('L', 'LOG'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x4,x5,[sp,#0x30]',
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
code[0x10b51dc] = b(0x10b51dc, labels['HKC'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(v) for k, v in labels.items() if k.startswith('HK')}, 'words', len(code))
