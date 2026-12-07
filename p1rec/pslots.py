"""Owner 2026-12-02: 3 personal-ability rows (like the 4th class-ability row of 1.2, slot4.py / mklayout.py).
Stats page (Common_UnitInfoFull_Page00): L_Person01 / L_Person02 under L_Person00 (layout: mkplayout.py).
Code (base IPS, records in bak_pslots/written.json; words changed inside existing records are restored from
bak_pslots/orig.json on re-run):
  init 0x163C2E0: the personal row (page+0x510) is allocated 0x58 instead of 0x48; a stub at 0x163C85C builds row objects
      for panes L_Person01 / L_Person02 with the game's own calls (same as for L_Person00) and keeps them at
      row+0x48 / row+0x50 (the page object has no spare field).
  page update 0x163EC40: after the personal row is drawn (0x163FF2C), the stub draws the extra rows with the unit's 2nd /
      3rd personal-type skill (Skill +0x68 == 10, from the same list unit+0x6F0 the game scans for the 1st), then the
      unit's hidden-ability display rows (Skill +0x27A == 0xED, hidden_display.py; owner 2026-12-02), or blank.
      Personal-type skills with the same name as one already counted (tiers, e.g. SID_戦場の作劇 + SID_戦場の作劇＋＋ granted
      by SID_追加演出＋) are skipped (2026-12-06; previous pslots.before_dedupe.py). A unit with
      no personal gets its first display row in row 0.
  destructor 0x163B7A0 (0x163BD74): deletes the extra rows before the personal row.
  help cursor 0x16474A0: list buffer 0x420 -> 0x4E0 (13 entries); "L_Page00/L_Person01", "/L_Person02" after L_Person00.
  Abilities menu (SkillUnitMenu): personal section cap (table 0x22995B0 entry 1, +0x38) 1 -> 3 (0x15EFDB4); the blank-row
      padding stub at 0x15ECBF0 (slot4.py) is replaced: personal pads to 1, class to 3, more rows only for units with more."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_pslots/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'; OR = BK + 'orig.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
ORIG = {int(k): v for k, v in (json.load(open(OR)).items() if os.path.exists(OR) else [])}
for a, w in ORIG.items():
    ra = cover(a); RECS[ra][a + 0x100 - ra:a + 0x104 - ra] = bytes.fromhex(w)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
_asm = gapasm.asm
SPECIAL = {'ldadd x9,x8,[x8]': 0xf8290108, 'ldaddal x9,x8,[x8]': 0xf8e90108}
gapasm.asm = lambda t: SPECIAL[t] if t in SPECIAL else _asm(t)
def word(a):
    ra = cover(a)
    return bytes(RECS[ra][a + 0x100 - ra:a + 0x104 - ra]) if ra is not None else bytes(mem[a:a + 4])
def chk(a, t):
    i = next(md.disasm(word(a), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
sys.path.insert(0, '/home/claude/p1rec')
import fwsw
G2 = fwsw.make_gaps2(gapasm)(0xd00000, 0xdff000)   # FILL only: the 0x1500000 window is full (2026-12-07)
G = Gaps(0x1500000, 0x1600000); code = {}; inplace = {}
def put(items):
    labels, c = G.assemble(items); code.update(c); return labels
def setw(a, w):
    if cover(a) is None: code[a] = w
    else: inplace[a] = w
def data(bs):
    g = G.G[G.i]; G.i += 1; bs = bs.ljust(28, b'\0'); assert len(bs) <= 28
    for k in range(7):
        assert struct.unpack_from('<I', mem, g + 4 * k)[0] == 0; code[g + 4 * k] = struct.unpack_from('<I', bs, 4 * k)[0]
    return g
S1 = data(b'L_Page00/L_Person01\0'); S2 = data(b'L_Page00/L_Person02\0')   # pane names = these + 9 ("L_Person0x")
# ---- 1) init
chk(0x163c7e8, 'mov w1, #0x48'); chk(0x163c83c, 'str x22, [x25, #0x510]'); chk(0x163c85c, 'adrp x0, #0x1b24000')
chk(0x163c7d8, 'stp x8, x9, [x29, #-0x38]'); chk(0x163c7e0, 'bl #0x163ea40'); chk(0x163c834, 'bl #0x1638be0')
setw(0x163c7e8, _asm('mov w1,#0x58'))
it = ['ldr x0,[x25,#0x510]', 'stp xzr,xzr,[x0,#0x48]']
for k, S in ((0, S1), (1, S2)):
    it += ['adrp x8,%#x' % ((S + 9) & ~0xfff), 'add x8,x8,#%#x' % ((S + 9) & 0xfff), 'mov w9,#10', 'stp x8,x9,[x29,#-0x38]',
           'sub x8,x29,#0x10', 'sub x1,x29,#0x38', 'mov x0,x21', 'bl @0x163ea40',
           'ldr x0,[x24]', 'mov w1,#0x48', 'mov w2,#0x10', 'mov w3,wzr', 'bl @0x652310',
           'ldp x8,x23,[x29,#-0x10]', 'mov x22,x0', 'stp x8,x23,[x29,#-0x38]', 'cbz x23,{nl%d}' % k,
           'add x8,x23,#0x10', 'mov w9,#1', 'sub x1,x29,#0x38', 'mov x0,x22', 'ldadd x9,x8,[x8]', 'bl @0x1638be0',
           'mov x0,x23', 'bl @0x1a41fb0', 'b {st%d}' % k,
           ('L', 'nl%d' % k), 'sub x1,x29,#0x38', 'mov x0,x22', 'bl @0x1638be0',
           ('L', 'st%d' % k), 'ldr x0,[x25,#0x510]', 'str x22,[x0,#%#x]' % (0x48 + 8 * k),
           'ldur x0,[x29,#-8]', 'cbz x0,{f%d}' % k, 'bl @0x1a41fb0', ('L', 'f%d' % k)]
it += ['adrp x0,0x1b24000', 'b @0x163c860']
L = put([('L', 'INIT')] + it); setw(0x163c85c, b(0x163c85c, L['INIT'], False))
# ---- 2) page update: draw the extra rows after the personal row
chk(0x163ff28, 'bl #0x1639070'); chk(0x163ff2c, 'ldr x23, [x27, #0x428]'); chk(0x163fe38, 'ldrh w8, [x19, #0x720]')
chk(0x163fe60, 'ldr x11, [x11, #0x8c0]'); chk(0x163fe8c, 'ldrb w12, [x12, #0x68]'); chk(0x163feac, 'ldr x24, [x24, #0x8e8]')
# rows 0..2 show, in order, the unit's personal-type skills (Skill +0x68 == 10, only when unit+0x720 bit 10 is set, as the
# game's own scan) and then its hidden-ability display rows (Skill +0x27A == 0xED, hidden_display.py), from unit+0x6F0.
# Row 0 is the game's; it is redrawn only when the unit has no personal and a display row goes there.
it = ['stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
      'stp x25,x26,[sp,#0x40]', 'ldr x20,[x27,#0x510]', 'cbz x20,{done}', 'ldr x19,[x27,#0x428]', 'mov w25,#0']
it += [('L', 'row'), 'mov x22,x20', 'cbz w25,{r0}', 'add x8,x20,#0x40', 'ldr x22,[x8,w25,uxtw #3]', 'cbz x22,{next}',
       ('L', 'r0'), 'adrp x8,0x216a000', 'ldr x8,[x8,#0x8e8]', 'ldr w21,[x8]', 'cbz x19,{blank}',
       'adrp x11,0x216a000', 'ldr x11,[x11,#0x8c0]', 'ldr x11,[x11]', 'ldr x11,[x11,#0x40]', 'mov w24,#0',
       'ldrh w8,[x19,#0x720]', 'and w8,w8,#0x400', 'cbz w8,{pb}',
       'ldr x8,[x19,#0x6f0]', 'ldr x9,[x19,#0x6f8]',
       ('L', 'sa'), 'cmp x8,x9', 'b.hs {pb}', 'ldr w12,[x8]', 'and x13,x12,#0xfff', 'ldr x13,[x11,x13,lsl #3]',
       'ldrb w10,[x13,#0x68]', 'cmp w10,#0xa', 'b.ne {na}',
       # 2026-12-07: skip it when the list also has a higher tier (personal type, same group [skill+0x18]+0x468, higher +0x6C),
       # as in ability_views_code.py; row 0 is now always redrawn (the game's own scan takes the first tier in the list)
       'ldrb w0,[x13,#0x6c]', 'cbz w0,{tk}', 'ldr x1,[x13,#0x18]', 'ldr w1,[x1,#0x468]', 'ldr x2,[x19,#0x6f0]',
       ('L', 'tl'), 'cmp x2,x9', 'b.hs {tk}', 'ldr w3,[x2],#4', 'and x3,x3,#0xfff', 'ldr x3,[x11,x3,lsl #3]',
       'ldrb w4,[x3,#0x6c]', 'cmp w4,w0', 'b.ls {tl}', 'ldrb w4,[x3,#0x68]', 'cmp w4,#0xa', 'b.ne {tl}',
       'ldr x3,[x3,#0x18]', 'ldr w3,[x3,#0x468]', 'cmp w3,w1', 'b.eq {na}', 'b {tl}', ('L', 'tk'),
       # 2026-12-06 (Dante showed Stage Directions twice: SID_追加演出＋ grants SID_戦場の作劇＋＋ via 同時習得, and tiers share
       # one name): a personal-type skill whose name pointer (Skill +0x20) equals the first or the last one counted is skipped
       'ldr x10,[x13,#0x20]', 'cbz w24,{nf}', 'cmp x10,x14', 'b.eq {na}', 'cmp x10,x15', 'b.eq {na}',
       ('L', 'nf'), 'cbnz w24,{nl}', 'mov x14,x10', ('L', 'nl'), 'mov x15,x10',
       'cmp w24,w25', 'b.eq {fa}', 'add w24,w24,#1',
       ('L', 'na'), 'add x8,x8,#4', 'b {sa}',
       ('L', 'fa'), 'mov w21,w12', 'b {draw}',
       ('L', 'pb'), 'sub w24,w25,w24', 'mov w26,#0', 'ldr x8,[x19,#0x6f0]', 'ldr x9,[x19,#0x6f8]',
       ('L', 'sb'), 'cmp x8,x9', 'b.hs {blank}', 'ldr w12,[x8]', 'and x13,x12,#0xfff', 'ldr x13,[x11,x13,lsl #3]',
       'ldrb w13,[x13,#0x27a]', 'cmp w13,#0xed', 'b.ne {nb}', 'cmp w26,w24', 'b.eq {fb}', 'add w26,w26,#1',
       ('L', 'nb'), 'add x8,x8,#4', 'b {sb}',
       ('L', 'fb'), 'mov w21,w12', 'b {draw}',
       ('L', 'blank'), 'cbz w25,{next}',
       ('L', 'draw'), 'mov x0,x22', 'bl @0x1638d20', 'ldr x0,[x22,#0x10]', 'cbz x0,{set}', 'bl @0x1a42420', 'cbz x0,{set}',
       'mov x23,x0', 'ldr x0,[x22,#8]', 'cbz x0,{rel}', 'ldr x8,[x0]', 'mov w1,#1', 'ldr x8,[x8,#0x28]', 'blr x8',
       ('L', 'rel'), 'add x8,x23,#8', 'mov x9,#-1', 'ldaddal x9,x8,[x8]', 'cbnz x8,{set}', 'ldr x8,[x23]', 'mov x0,x23',
       'ldr x8,[x8,#0x10]', 'blr x8', 'mov x0,x23', 'bl @0x1a41fb0',
       ('L', 'set'), 'mov w8,#3', 'str x19,[x22,#0x20]', 'str w8,[x22,#0x18]', 'str w21,[x22,#0x3c]', 'strb wzr,[x22,#0x40]',
       'mov x0,x22', 'bl @0x1639070',
       ('L', 'next'), 'add w25,w25,#1', 'cmp w25,#2', 'b.ls {row}',
       ('L', 'done'), 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x25,x26,[sp,#0x40]',
       'ldp x29,x30,[sp],#0x60', 'ldr x23,[x27,#0x428]', 'b @0x163ff30']
L, c_ = G2.assemble([('L', 'FILL')] + it); code.update(c_); setw(0x163ff2c, b(0x163ff2c, L['FILL'], False))
# ---- 3) destructor
chk(0x163bd74, 'ldr x0, [x19, #0x510]'); chk(0x163bd78, 'str xzr, [x19, #0x510]')
it = ['ldr x0,[x19,#0x510]', 'cbz x0,{out}']
for off in (0x48, 0x50):
    it += ['ldr x16,[x0,#%#x]' % off, 'cbz x16,{s%x}' % off, 'str xzr,[x0,#%#x]' % off,
           'stp x30,x0,[sp,#-0x10]!', 'mov x0,x16', 'ldr x8,[x0]', 'ldr x8,[x8,#8]', 'blr x8', 'ldp x30,x0,[sp],#0x10',
           ('L', 's%x' % off)]
it += [('L', 'out'), 'ret']
L = put([('L', 'DTOR')] + it); setw(0x163bd74, b(0x163bd74, L['DTOR'], True))
# ---- 4) help cursor
chk(0x1647e54, 'mov w1, #0x420'); chk(0x1647e6c, 'add x8, x0, #0x420'); chk(0x1647e8c, 'adrp x1, #0x1afe000')
chk(0x1647e88, 'bl #0x1639d60'); chk(0x1647e84, 'mov w2, #0x13')
setw(0x1647e54, _asm('mov w1,#0x4e0')); setw(0x1647e6c, _asm('add x8,x0,#0x4e0'))
it = []
for S in (S1, S2):
    it += ['adrp x1,%#x' % (S & ~0xfff), 'add x1,x1,#%#x' % (S & 0xfff), 'add x0,sp,#0x30', 'mov w2,#0x13', 'bl @0x1639d60']
it += ['adrp x1,0x1afe000', 'b @0x1647e90']
L = put([('L', 'NAV')] + it); setw(0x1647e8c, b(0x1647e8c, L['NAV'], False))
# ---- 5) Abilities menu
chk(0x15efdb4, 'str w21, [x0, #0x38]'); chk(0x15efdac, 'mov w21, #1')
L = put([('L', 'CAP'), 'mov w16,#3', 'str w16,[x0,#0x38]', 'ret']); setw(0x15efdb4, b(0x15efdb4, L['CAP'], True))
chk(0x15ecbf4, 'subs w26, w24, w23')
L = put([('L', 'PAD'), 'cmp w22,#0xb', 'b.ne {p}', 'mov w24,#3', 'cmp w23,#3', 'b.le {st}', 'mov w24,w23', 'b {st}',
         ('L', 'p'), 'cmp w22,#0xa', 'b.ne {st}', 'mov w24,#1', 'cmp w23,#1', 'b.le {st}', 'mov w24,w23',
         ('L', 'st'), 'str w24,[sp,#0x1c]', 'b @0x15ecbf4'])
setw(0x15ecbf0, b(0x15ecbf0, L['PAD'], False))
# ---- write
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
orig = {}
for a, w in inplace.items():
    ra = cover(a); orig[a] = bytes(RECS[ra][a + 0x100 - ra:a + 0x104 - ra]).hex(); RECS[ra][a + 0x100 - ra:a + 0x104 - ra] = struct.pack('<I', w)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump({str(k): v for k, v in orig.items()}, open(OR, 'w'))
print('new words', len(new), 'in-place', {hex(a): v for a, v in orig.items()}, 'gaps used', G.i)
