"""Lyrah's Beckoning, code part (owner 2026-12-02, approved plan; data: build_beckon.py).
Hooks (base IPS; every record this script writes is listed in bak_beckon/written.json and removed on re-run):
  0x729240 'bl 0x84CF60' (map phase start: ProcMapSeqPhase jump, label 0; map state [0x220A338], phase byte +0x18)
  0x7296DC 'bl 0x84CF60' (map phase end: label 1)
  -> stub: BK(start = 1 / 0), then the original call with the same x0 / w1.
BK:
  1. Phase start and phase == 0 (Player Phase): each ally-army (force 3, green) unit with marker SID_[e]FW_誘引4 is removed
     from the map (fallback: script native Delete(int) 0x11A4B90: force 9, no death scene); with marker 3 it gets marker 4
     (Poison-type lethal phase-start damage, also added to the skill set +0x6D0 so the next ally phase start sees it
     without waiting for a rebuild); 2 -> 3; 1 -> 2. (Script Die(int) 0x11A4A10 -> 0x11A46F0 needs a running script
     thread: it reads the thread's context [+0x1120] without a null check, so it is not called from here.) Markers are checked and added in the unit's equipped list (+0x550; add = 0x8535A0,
     as elite_code.py does).
  2. Every phase start / end: if no ally-army unit has a marker (one at a time), the first enemy (force 1, then 2 = neutral / third army) unit
     whose skill set (+0x6D0, the set the game's own natives test, check 0x8534F0) has the status SID_[e]FW_誘引 and
     not SID_撃破対象 (boss) gets marker 1 and is moved to the ally army (script native Transfer(int, int) 0x119E1B0,
     force 3). Only one unit per call. (Before 2026-12-02 evening: ally = 2, which is the neutral army.)
Units: army list head [[[0x220A350]+0x38] + force*0x18 + 0x87BE0], next = unit+0x1B0, valid while +0x188 != 0,
index = byte +0x828 (0 = none) (as GetFirstIndex 0x1197140 / GetNextIndex 0x1197190). Skill handles: FNV-1 64 of the
SID (the game's 0x7AC700) -> 0x849560 (Skill index, low 12 bits; 0 = not found -> nothing is done)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_beckon/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
HOOKS = {0x729240: 1, 0x7296dc: 0}; ORIG = 0x84cf60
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
for h in HOOKS: assert cover(h) is None, hex(h)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h or 0xFFFFFFFFFFFFFFFF
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
for h in HOOKS: chk(h, 'bl #0x84cf60')
chk(0x72923c, 'mov w1, wzr'); chk(0x7296d8, 'mov w1, #1')
chk(0x7291f4, 'adrp x19, #0x220a000'); chk(0x7291f8, 'add x19, x19, #0x338')
chk(0x11e0ff0, 'adrp x8, #0x220a000'); chk(0x11e0ff4, 'add x8, x8, #0x338'); chk(0x11e1000, 'ldrb w0, [x8, #0x18]')
chk(0x119714c, 'adrp x8, #0x220a000'); chk(0x1197158, 'ldr x8, [x8, #0x350]'); chk(0x119715c, 'ldr x8, [x8, #0x38]')
chk(0x1197168, 'ldr x8, [x9, #0x7be0]'); chk(0x1197170, 'ldr x9, [x8, #0x188]'); chk(0x1197178, 'ldrb w8, [x8, #0x828]')
chk(0x11971b4, 'ldr x8, [x0, #0x1b0]'); chk(0x11971ac, 'bl #0x6ec380')
chk(0x119e1b0, 'tbnz w0, #0x1f, #0x119e32c'); chk(0x119e1d4, 'mov w20, w1'); chk(0x11a4b90, 'tbnz w0, #0x1f, #0x11a4cec')
chk(0xecca00, 'add x0, x22, #0x6d0'); chk(0xecca08, 'bl #0x8534f0'); chk(0xecc9fc, 'bl #0x849560')
G = Gaps(0x1400000, 0x1580000)
# Army numbers (owner 2026-12-02: the moved foe showed a yellow bar): 0x1867C58 picks the bar colour from the unit's
# army byte ([unit+0x1B8]+0x10): 0 Color_Player, 2 Color_Third (yellow, neutrals), 3 Color_Ally (green), else Color_Enemy.
ALLY, THIRD = 3, 2
ST, BOSS = fnv('SID_[e]FW_誘引'), fnv('SID_撃破対象'); MK = [fnv('SID_[e]FW_誘引%d' % i) for i in (1, 2, 3, 4)]
items = []
for h, flag in HOOKS.items():
    n = 'S%x' % h
    items += [('L', n), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'mov w0,#%d' % flag, 'bl {BK}',
              'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'b @%#x' % ORIG]
# helpers
HH = [('L', 'H'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'str wzr,[sp,#0x18]', 'add x0,sp,#0x18',
      'add x1,sp,#0x10', 'bl @0x849560', 'ldr w0,[sp,#0x18]', 'and w0,w0,#0xfff', 'ldp x29,x30,[sp],#0x20', 'ret']
HAS = [('L', 'HAS'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x1,sp,#0x10', 'bl @0x8534f0',
       'and w0,w0,#1', 'ldp x29,x30,[sp],#0x20', 'ret']
ADD = [('L', 'ADD'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x550', 'add x1,sp,#0x10',
       'mov w2,#1', 'bl @0x8535a0', 'ldp x29,x30,[sp],#0x20', 'ret']
# BK frame: 0x10.. x19-x26, 0x60 hS, 0x64 hB, 0x68 hM1, 0x6c hM2, 0x70 hM3, 0x74 hM4, 0x78 lookup byte, 0x80 idx[16], 0x90 stage[16]
B = [('L', 'BK'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
     'stp x23,x24,[sp,#0x30]', 'stp x25,x26,[sp,#0x40]', 'mov w25,w0',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{out}', 'ldrb w26,[x8,#0x18]',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{out}', 'ldr x8,[x8,#0x38]', 'cbz x8,{out}', 'add x24,x8,#0x80,lsl #12']
for off, v in ((0x60, ST), (0x64, BOSS), (0x68, MK[0]), (0x6c, MK[1]), (0x70, MK[2]), (0x74, MK[3])):
    B += mov64(0, v) + ['bl {H}', 'cbz w0,{out}', 'str w0,[sp,#%#x]' % off]
# part 1: markers (Player Phase start only)
B += ['cbz w25,{P2}', 'cbnz w26,{P2}', 'ldr x19,[x24,#%#x]' % (0x7be0 + 0x18 * ALLY), 'mov w20,#0',
      ('L', 'C1'), 'cbz x19,{A1}', 'ldr x8,[x19,#0x188]', 'cbz x8,{A1}', 'ldrb w21,[x19,#0x828]', 'cbz w21,{N1}']
for st, off in ((4, 0x74), (3, 0x70), (2, 0x6c), (1, 0x68)):
    B += ['add x0,x19,#0x550', 'ldr w1,[sp,#%#x]' % off, 'bl {HAS}', 'mov w22,#%d' % st, 'cbnz w0,{R1}']
B += ['b {N1}',
      ('L', 'R1'), 'cmp w20,#16', 'b.hs {A1}', 'add x8,sp,#0x80', 'strb w21,[x8,w20,uxtw]', 'add x8,sp,#0x90',
      'strb w22,[x8,w20,uxtw]', 'add w20,w20,#1',
      ('L', 'N1'), 'ldr x19,[x19,#0x1b0]', 'b {C1}',
      ('L', 'A1'), 'mov w23,#0',
      ('L', 'L1'), 'cmp w23,w20', 'b.hs {P2}', 'add x8,sp,#0x80', 'ldrb w21,[x8,w23,uxtw]', 'add x8,sp,#0x90',
      'ldrb w22,[x8,w23,uxtw]', 'cmp w22,#4', 'b.ne {G1}', 'mov w0,w21', 'bl @0x11a4b90', 'b {X1}',
      ('L', 'G1'), 'strb w21,[sp,#0x78]', 'add x0,sp,#0x78', 'bl @0x6ec380', 'cbz x0,{X1}', 'ldr w1,[sp,#0x6c]',
      'cmp w22,#2', 'b.ne {G2}', 'ldr w1,[sp,#0x70]', ('L', 'G2'), 'cmp w22,#3', 'b.ne {G3}', 'str x0,[sp,#0x50]',
      'ldr w1,[sp,#0x74]', 'bl {ADD}', 'ldr x0,[sp,#0x50]', 'ldr w1,[sp,#0x74]', 'bl {ADD6}', 'b {X1}', ('L', 'G3'), 'bl {ADD}',
      ('L', 'X1'), 'add w23,w23,#1', 'b {L1}']
# part 2: one enemy with the status -> ally army (only when no ally-army unit carries a marker)
B += [('L', 'P2'), 'ldr x19,[x24,#%#x]' % (0x7be0 + 0x18 * ALLY),
      ('L', 'C2'), 'cbz x19,{F}', 'ldr x8,[x19,#0x188]', 'cbz x8,{F}']
for off in (0x68, 0x6c, 0x70, 0x74):
    B += ['add x0,x19,#0x550', 'ldr w1,[sp,#%#x]' % off, 'bl {HAS}', 'cbnz w0,{out}']
B += ['ldr x19,[x19,#0x1b0]', 'b {C2}',
      ('L', 'F'), 'mov w23,#1']
B += [('L', 'FL'), 'cmp w23,#1', 'b.ne {F3}', 'ldr x19,[x24,#%#x]' % (0x7be0 + 0x18 * 1), 'b {C3}',
      ('L', 'F3'), 'ldr x19,[x24,#%#x]' % (0x7be0 + 0x18 * THIRD),
      ('L', 'C3'), 'cbz x19,{NF}', 'ldr x8,[x19,#0x188]', 'cbz x8,{NF}', 'ldrb w21,[x19,#0x828]', 'cbz w21,{N3}',
      'add x0,x19,#0x6d0', 'ldr w1,[sp,#0x60]', 'bl {HAS}', 'cbz w0,{N3}',
      'add x0,x19,#0x6d0', 'ldr w1,[sp,#0x64]', 'bl {HAS}', 'cbnz w0,{N3}',
      'mov x0,x19', 'ldr w1,[sp,#0x68]', 'bl {ADD}', 'mov w0,w21', 'mov w1,#%d' % ALLY, 'bl @0x119e1b0', 'b {out}',
      ('L', 'N3'), 'ldr x19,[x19,#0x1b0]', 'b {C3}',
      ('L', 'NF'), 'cmp w23,#%d' % THIRD, 'b.eq {out}', 'mov w23,#%d' % THIRD, 'b {FL}',
      ('L', 'out'), 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x25,x26,[sp,#0x40]',
      'ldp x29,x30,[sp],#0xb0', 'ret']
ADD6 = [('L', 'ADD6'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'add x1,sp,#0x10',
        'mov w2,#1', 'bl @0x8535a0', 'ldp x29,x30,[sp],#0x20', 'ret']
labels, code = G.assemble(items + B + HH + HAS + ADD + ADD6)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(x if isinstance(x, bytes) else struct.pack('<I', x))
for h in HOOKS:
    new[h + 0x100] = bytearray(struct.pack('<I', b(h, labels['S%x' % h], True)))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('BK at', hex(labels['BK']), 'words', len(code), {hex(h): hex(labels['S%x' % h]) for h in HOOKS})
