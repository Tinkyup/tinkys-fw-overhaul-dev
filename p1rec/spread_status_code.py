"""Owner 2026-12-04 (prestige rows 42 Fortuna "dance also affects allies adjacent to the target" and 89 Lyrah "Confusion
also spreads to foes adjacent to the target"). New mechanism: a "spreader" status.
Traced:
- 0x6CC220(unit, &skill) adds a skill / status to a map unit (x0 = unit: it walks the unit's skill list +0x6F0).
  Combat results reach map units through it: the combat-log loop 0x79A6C0 (entries 0x40 bytes from battle +0xC00,
  count +0x2BF8, type byte at -4) calls 0x6CC220 for type 0x0E (status granted) and 0x6CCB40 for 0x0F (removed).
- In combat, 0x79A4DC..0x79A628 walks a row's resolved grant list ([skill+0x18]+0x1C0..+0x1C8, u32 skill numbers) and
  calls 0x799CC0, which logs 0x0E only when the granted skill has a 周期 (count halfword +0x120), else 0x10 (ignored by
  the log loop). So a spreader row carries 周期 08 寿命 1.
- Square -> unit, as the script native GetIndexByPos (0x1196FE0): map [0x220A340] (origin +0x10/+0x11, size +0x12/+0x13,
  grid +0x60), cell x + z*32 (< 0x400), slot byte at cell +8 (1..0xFA), unit = [[0x220A350]+0x38] + (slot-1)*0x8B0,
  valid when +0x188 (person) is set. Unit X = s8 +0x248 (native GetX 0x119BF60), Z = s8 +0x249 (GetZ, read at 0x119C240).
  Army byte = [unit+0x1B8]+0x10.
Patch: 0x6CC220 'pacibsp' -> b HK. HK reads the skill with x16/x17 only (scratch at a call boundary). A skill whose
配置確率 (+0x27A) is not 0xF0 (every skill but the spreaders; 0xED display rows, 0xEF Close Call any-HP) -> pacibsp,
b 0x6CC224: the game's function, unchanged. A spreader -> SP (own frame, plain ret): for each skill in the spreader's
resolved grant list: 0x6CC220(u, skill) for every unit u on the 4 squares adjacent to the unit with the same army byte
(not the unit itself: the base rows keep granting it to the target, so if some grant path ever bypassed 0x6CC220 only
the spread would be lost). Returns 1. The spreader itself is never added to a map unit.
Not traced: which code runs the timing-12 dance grant (the trigger runners 0x7962C0 / 0x7998D4 are reached only
through a vtable). The dev log's trace says dances run like a combat, which goes through 0x799CC0 -> log -> 0x6CC220.
Base IPS, in place, records in p1rec/bak_spread/written.json (first-run IPS backup base.ips). In-place script: run it
again after any script that rebuilds the IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_spread/'; os.makedirs(BK, exist_ok=True)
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
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == txt, (hex(a), i.mnemonic, i.op_str)
HK = 0x6cc220
for a, t in ((HK, 'pacibsp'), (0x6cc224, 'stp x29, x30, [sp, #-0x30]!'), (0x6cc234, 'ldrh w8, [x1]'), (0x6cc238, 'tst w8, #0xfff'),
             (0x6cc240, 'ldr x9, [x0, #0x6f8]'), (0x6cc244, 'ldr x8, [x0, #0x6f0]'),
             # log loop: type 0x0E -> 0x6CC220
             (0x79a89c, 'cmp w9, #0xe'), (0x79a914, 'bl #0x6cc220'),
             # in-combat grant: resolved list [skill+0x18]+0x1C0
             (0x79a628, 'ldr x8, [x22, #0x18]'), (0x79a62c, 'ldp x21, x22, [x8, #0x1c0]'),
             # 0x799CC0: 周期 count +0x120 decides 0x0E / 0x10
             (0x799ea8, 'ldr x8, [x9, x8, lsl #3]'), (0x799eac, 'ldrh w8, [x8, #0x120]'),
             # GetIndexByPos
             (0x1196fe0, 'adrp x9, #0x220a000'), (0x1196fe4, 'add x9, x9, #0x340'), (0x1196ff0, 'ldrb w10, [x9, #0x10]'),
             (0x1196ff4, 'ldrb w11, [x9, #0x12]'), (0x1197004, 'cmp w11, w10, uxtb'), (0x119700c, 'ldrb w10, [x9, #0x11]'),
             (0x1197010, 'ldrb w11, [x9, #0x13]'), (0x1197020, 'ldr x9, [x9, #0x60]'), (0x1197024, 'add w8, w8, w1, lsl #5'),
             (0x1197028, 'cmp w8, #0x400'), (0x1197034, 'ldrb w8, [x8, #8]'), (0x1197044, 'cmp w8, #0xfa'),
             (0x1197048, 'ldr x9, [x9, #0x350]'), (0x119704c, 'ldr x9, [x9, #0x38]'), (0x1197050, 'umaddl x9, w8, w10, x9'),
             (0x1197060, 'sub x8, x9, #0x728'),
             # GetX / GetZ fields
             (0x119c080, 'ldrsb w0, [x8, #0x248]'), (0x119c240, 'ldrsb w0, [x8, #0x249]')):
    chk(a, t)
assert cover(HK) is None
it = [('L', 'HK'), 'ldrh w16,[x1]', 'and w16,w16,#0xfff', 'cbz w16,{orig}',
      'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f0]', 'ldr x17,[x17,#0x40]', 'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{orig}',
      'ldrb w16,[x17,#0x27a]', 'cmp w16,#0xf0', 'b.eq {sp}',
      ('L', 'orig'), 'pacibsp', 'b @0x6cc224',
      ('L', 'sp'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
      'stp x23,x24,[sp,#0x30]', 'stp x25,x26,[sp,#0x40]', 'mov x19,x0', 'mov x20,x17',
      'ldr x8,[x20,#0x18]', 'cbz x8,{done}', 'ldp x21,x22,[x8,#0x1c0]',
      'ldrsb w23,[x19,#0x248]', 'ldrsb w24,[x19,#0x249]', 'mov w25,#0xff', 'ldr x9,[x19,#0x1b8]', 'cbz x9,{loop}', 'ldrb w25,[x9,#0x10]',
      ('L', 'loop'), 'cmp x21,x22', 'b.hs {done}']
for k, (op, dx, dz) in enumerate((('add', 1, 0), ('sub', 1, 0), ('add', 0, 1), ('sub', 0, 1))):
    it += ['%s w0,w23,#%d' % (op, dx) if dx else 'mov w0,w23', '%s w1,w24,#%d' % (op, dz) if dz else 'mov w1,w24',
           'bl {nb}', 'cbz x0,{s%d}' % k, 'cmp x0,x19', 'b.eq {s%d}' % k, 'ldr x9,[x0,#0x1b8]', 'cbz x9,{s%d}' % k,
           'ldrb w9,[x9,#0x10]', 'cmp w9,w25', 'b.ne {s%d}' % k, 'mov x1,x21', 'bl @0x6cc220', ('L', 's%d' % k)]
it += ['add x21,x21,#4', 'b {loop}',
       ('L', 'done'), 'mov w0,#1', 'ldp x25,x26,[sp,#0x40]', 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]',
       'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'ret',
       # nb(w0 = X, w1 = Z) -> x0 = unit on that square or 0 (GetIndexByPos's lookup); leaf, uses x9-x11 only
       ('L', 'nb'), 'adrp x9,0x220a000', 'ldr x9,[x9,#0x340]', 'cbz x9,{nb0}',
       'ldrb w10,[x9,#0x10]', 'ldrb w11,[x9,#0x12]', 'sub w10,w0,w10', 'cmp w11,w10,uxtb', 'b.ls {nb0}',
       'ldrb w10,[x9,#0x11]', 'ldrb w11,[x9,#0x13]', 'sub w10,w1,w10', 'cmp w11,w10,uxtb', 'b.ls {nb0}',
       'add w10,w0,w1,lsl #5', 'cmp w10,#0x400', 'b.hs {nb0}',
       'ldr x9,[x9,#0x60]', 'add x9,x9,w10,uxtw', 'ldrb w10,[x9,#8]', 'cbz w10,{nb0}', 'cmp w10,#0xfa', 'b.hi {nb0}',
       'adrp x9,0x220a000', 'ldr x9,[x9,#0x350]', 'ldr x9,[x9,#0x38]', 'cbz x9,{nb0}',
       'sub w10,w10,#1', 'mov w11,#0x8b0', 'umaddl x0,w10,w11,x9', 'ldr x9,[x0,#0x188]', 'cbz x9,{nb0}', 'ret',
       ('L', 'nb0'), 'mov x0,xzr', 'ret']
G = Gaps(0x1800000, 0x1c00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['HK'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('hook', hex(labels['HK']), 'spread', hex(labels['sp']), 'nb', hex(labels['nb']), 'words', len(new))
