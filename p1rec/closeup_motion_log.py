"""MEASURING build only, never shipped: logs every start-motion call 0x1097FC0 (ctrl, hash, LR, ctrl+0x70 / +0x78 / +0x7c / +0x58)
and the close-up switch (0xFCE3DC, viewer on) through svc 0x27 (Eden: Debug.Emulated lines 'FW<tag> v1 v2 v3 v4', 32-bit hex),
and applies the zoom_guard idea (close-up of a unit whose idle chooser answers GuardLoop: +0x70 = GuardLoop and start GuardLoop).
Use: run it, run skill_limit_code.py, copy the IPS out, then git checkout the IPS and the bak folders. Tags: M / N = start motion, S / T = 8 return addresses up the frame chain (only for IdleLoop on a fresh controller),
U = viewer update each frame (viewer, its unit model's ctrl, ctrl+0x78, ctrl+0x70), G = diagnostic fired, H / I = the detailed model's motion start 0xD31BD0, P = clip start on a player 0xCFADC0, R = 0x1097CF8(ctrl, mode), Z = close-up on (viewer, ctrl, chooser answer, address of label z3 for the load base)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_closeuplog/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0xfce3a0, 'cbz x8, #0xfce3cc'); chk(0xfce3a8, 'add x0, x8, #0x6d0')
chk(0xfce3cc, 'ldr w8, [x19, #0x70]'); chk(0xfce3d0, 'str w8, [x20, #0x118]'); chk(0xfce3d8, 'strb w8, [x20, #0x11c]')
chk(0xfce3dc, 'ldr w8, [x19, #0x70]'); chk(0xfce3e0, 'cbz w8, #0xfce3e8'); chk(0xfce3e4, 'str wzr, [x19, #0x70]')
chk(0xfce3e8, 'ldrb w8, [x19, #0x9e]')
chk(0xfcc780, 'mov x0, x19'); chk(0xfcc79c, 'bl #0xfce280'); chk(0xfcc7ac, 'mov w1, w22'); chk(0xfcc7bc, 'ldr x0, [x8, #0x48]')
chk(0xfcc7c0, 'bl #0x1097fc0')
C = [('L', 'ZG'), 'mov w0,#0', 'ldr x8,[x20,#0xf0]', 'cbz x8,{z}', 'ldr x0,[x8,#0xa8]', 'cbz x0,{z}', 'bl @0x81f560',
     ('L', 'z'), 'mov x10,x20', 'mov x11,x19', 'mov x12,x0', 'bl {z3}', ('L', 'z3'), 'mov x13,x30', 'mov w9,#0x5a', 'bl {LOG}',
     'movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16', 'cmp w0,w9', 'b.ne {z2}', 'str w9,[x19,#0x70]', 'b @0xfce3e8',
     ('L', 'z2'), 'str wzr,[x19,#0x70]', 'b @0xfce3e8',
     ('L', 'HZ'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp s0,s1,[sp,#0x20]', 'str s2,[sp,#0x28]',
      'ldr x8,[x19,#0xf0]', 'cbz x8,{h}', 'ldr x0,[x8,#0xa8]', 'cbz x0,{h}', 'bl @0x81f560',
      'movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16', 'cmp w0,w9', 'b.ne {h}', 'str x9,[sp,#0x18]',
      ('L', 'h'), 'ldp x0,x1,[sp,#0x10]', 'ldp s0,s1,[sp,#0x20]', 'ldr s2,[sp,#0x28]', 'ldp x29,x30,[sp],#0x30', 'b @0x1097fc0',
     ('L', 'LM'), 'cbz x0,{lm}', 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,x1', 'mov x12,x30', 'ldr w13,[x0,#0x70]', 'mov w9,#0x4d', 'bl {LOG}',
      'mov x10,x0', 'ldr w11,[x0,#0x78]', 'ldr w12,[x0,#0x7c]', 'ldrb w13,[x0,#0x58]', 'mov w9,#0x4e', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10',
      'movz w9,#0xd4b8', 'movk w9,#0x723,lsl #16', 'cmp w1,w9', 'b.ne {lm}', 'ldr w9,[x0,#0x78]', 'cbnz w9,{lm}',
 'mov x8,x29', 'mov x10,#0', 'mov x11,#0', 'mov x12,#0', 'mov x13,#0', 'cbz x8,{wS}', 'ldr x10,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wS}', 'ldr x11,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wS}', 'ldr x12,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wS}', 'ldr x13,[x8,#8]', 'ldr x8,[x8]', ('L', 'wS'), 'mov w9,#83', 'stp x29,x30,[sp,#-0x20]!', 'str x8,[sp,#0x10]', 'bl {LOG}', 'ldr x8,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20',
 'mov x10,#0', 'mov x11,#0', 'mov x12,#0', 'mov x13,#0', 'cbz x8,{wT}', 'ldr x10,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wT}', 'ldr x11,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wT}', 'ldr x12,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{wT}', 'ldr x13,[x8,#8]', 'ldr x8,[x8]', ('L', 'wT'), 'mov w9,#84', 'stp x29,x30,[sp,#-0x20]!', 'str x8,[sp,#0x10]', 'bl {LOG}', 'ldr x8,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20',

     ('L', 'lm')] + ([
      # DIAGNOSTIC (CLOSEUP_GUARD_ALL=1): a fresh controller made by the zoom viewer's start 0xFCBB80 (third return address
      # = 0xFCBFF0) starts GuardLoop instead of IdleLoop and keeps it as its idle (+0x70). Every unit, no status check.
      'cbz x0,{lq}', 'movz w9,#0xd4b8', 'movk w9,#0x723,lsl #16', 'cmp w1,w9', 'b.ne {lq}', 'ldr w9,[x0,#0x78]', 'cbnz w9,{lq}',
      'cbz x29,{lq}', 'ldr x8,[x29]', 'cbz x8,{lq}', 'ldr x8,[x8]', 'cbz x8,{lq}', 'ldr x10,[x8,#8]',
      'adrp x9,0xfcb000', 'add x9,x9,#0xff0', 'cmp w10,w9', 'b.ne {lq}',
      'movz w1,#0x9ec9', 'movk w1,#0x6c4e,lsl #16', 'str w1,[x0,#0x70]',
      'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,x1', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x47', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', ('L', 'lq')] if os.environ.get('CLOSEUP_GUARD_ALL') else []) + [
     'pacibsp', 'b @0x1097fc4',
     # P: clip start on a player 0xCFADC0 (player, clip, return address, the caller's return address)
     ('L', 'LP'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,x1', 'mov x12,x30', 'mov x13,#0', 'cbz x29,{lp}', 'ldr x13,[x29,#8]',
      ('L', 'lp'), 'mov w9,#0x50', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', 'pacibsp', 'b @0xcfadc4',
     # R: 0x1097CF8(ctrl, mode) (ctrl, mode, return address, the caller's return address)
     ('L', 'LR'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,x1', 'mov x12,x30', 'mov x13,#0', 'cbz x29,{lr}', 'ldr x13,[x29,#8]',
      ('L', 'lr'), 'mov w9,#0x52', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', 'pacibsp', 'b @0x1097cfc',
     # H / I: the detailed model's motion start 0xD31BD0(H, id): H, id, return address, ctrl = [[[H+8]+0xE8]+0x48];
     # then H+0x168 (motion before), two more return addresses, H+0x16C
     ('L', 'LH'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,x1', 'mov x12,x30', 'mov x13,#0',
      'ldr x8,[x0,#8]', 'cbz x8,{lh}', 'ldr x8,[x8,#0xe8]', 'cbz x8,{lh}', 'ldr x13,[x8,#0x48]',
      ('L', 'lh'), 'mov w9,#0x48', 'bl {LOG}', 'ldr w10,[x0,#0x168]', 'mov x11,#0', 'mov x12,#0', 'ldr w13,[x0,#0x16c]',
      'ldr x8,[sp]', 'cbz x8,{lh2}', 'ldr x11,[x8,#8]', 'ldr x8,[x8]', 'cbz x8,{lh2}', 'ldr x12,[x8,#8]',
      ('L', 'lh2'), 'mov w9,#0x49', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', 'pacibsp', 'b @0xd31bd4',
     # U: the zoom viewer's per-frame update 0xFCD060 (x0 = viewer): viewer, ctrl of its unit model, ctrl+0x78, ctrl+0x70
     ('L', 'LU'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x0', 'mov x11,#0', 'mov x12,#0', 'mov x13,#0',
      'ldr x8,[x0,#0xf0]', 'cbz x8,{lu}', 'ldr x8,[x8,#8]', 'cbz x8,{lu}', 'ldr x8,[x8,#0xe8]', 'cbz x8,{lu}', 'ldr x8,[x8,#0x48]', 'cbz x8,{lu}',
      'mov x11,x8', 'ldr w12,[x8,#0x78]', 'ldr w13,[x8,#0x70]',
      ('L', 'lu'), 'mov w9,#0x55', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', 'pacibsp', 'b @0xfcd064',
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
chk(0x1097fc0, 'pacibsp ')
G = fwsw.make_gaps2(gapasm)(0x700000, 0x7ff000); labels, code = G.assemble(C)
assert cover(0xfce3dc) is None; code[0xfce3dc] = b(0xfce3dc, labels['ZG'], False)
assert cover(0xfcc7c0) is None; code[0xfcc7c0] = b(0xfcc7c0, labels['HZ'], True)
assert cover(0x1097fc0) is None; code[0x1097fc0] = b(0x1097fc0, labels['LM'], False)
chk(0xcfadc0, 'pacibsp '); assert cover(0xcfadc0) is None; code[0xcfadc0] = b(0xcfadc0, labels['LP'], False)
chk(0x1097cf8, 'pacibsp '); assert cover(0x1097cf8) is None; code[0x1097cf8] = b(0x1097cf8, labels['LR'], False)
chk(0xd31bd0, 'pacibsp '); assert cover(0xd31bd0) is None; code[0xd31bd0] = b(0xd31bd0, labels['LH'], False)
chk(0xfcd060, 'pacibsp '); assert cover(0xfcd060) is None; code[0xfcd060] = b(0xfcd060, labels['LU'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('ZG', 'HZ', 'LM', 'LOG', 'z3')}, 'words', len(code))
