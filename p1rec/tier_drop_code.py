"""Owner 2026-12-07 ("Prestige Requiem is STILL not replacing or superseding Requiem Style").
In the owner's save (007/Auto) five units have both the base and the prestige learned: Bertrand, Maxim, Goliath, Gates, Dante (skill
numbers 3106-3126); the other game-written prestige owners have only the prestige. The tier groups in Skill.bin are right and
0x8535A0 should drop the lower tier; why it does not for these five is NOT known. The 2026-12-07 row hiding compared the same
groups ([skill+0x18]+0x468) and did not work either (owner's screenshots 07:40 / 07:41, taken with that build).
Patch: at the end of the unit's skill list rebuild 0x6C6CC0 (0x6C86D4, after the co-learned skills, before the kind bits are
counted): when the list +0x6F0 has two or more personal-type skills (+0x68 == 10), look each prestige in FAM up by name hash (LOOK,
as elite_code.py); if it is in the unit's list, remove its lower tiers with the game's own 0x854320(list, &skill). No tier group and
no fixed skill number is used. Display and effects both read this list. Saves are not changed. Run after the other code scripts."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_tierdrop/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/exefs'); sys.path.insert(0, '/home/claude/p1rec'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)

H = 0x6c86d4
chk(H - 4, 'bl #0x855100'); chk(H, 'ldr x9, [x19, #0x6f8]'); chk(H + 4, 'ldr x8, [x19, #0x6f0]'); chk(H + 8, 'stp xzr, xzr, [x27]')
chk(0x854320, 'ldr w12, [x1]'); assert cover(H) is None
FAM = [('鎧葬流', ['']), ('瞬転', ['']), ('重量級の戦士', ['']), ('助太刀', ['', '＋']), ('戦場の作劇', ['', '＋', '＋＋']), ('冒険王の英運', [''])]
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from sk import SK
S_ = SK(R + 'Mods/romfs/GameData/Skill.bin')
for n, t in FAM:
    for k in ['SID_FW_P_' + n] + ['SID_' + n + x for x in t]: assert k in S_.rows and S_.get(k, 8) == 10, k
LOOK = [('L', 'LOOK'), 'ldr x10,[x0]', 'cbz x10,{Lnone}', 'ldr x9,[x10,#0x60]', 'cbz x9,{Lnone}', 'ldr x12,[x10,#0x58]',
        'sub x11,x9,#1', 'tst x9,x11', 'b.ne {Lm1}', 'and x8,x1,x11', 'b {Lh1}', ('L', 'Lm1'), 'udiv x8,x1,x9', 'msub x8,x8,x9,x1',
        ('L', 'Lh1'), 'ldr x13,[x12,x8,lsl #3]', 'cbz x13,{Lnone}', 'ldr x13,[x13]',
        ('L', 'Llp'), 'cbz x13,{Lnone}', 'ldr x14,[x13,#0x10]', 'cmp x14,x1', 'b.eq {Lfound}', 'ldr x14,[x13,#8]',
        'tst x9,x11', 'b.ne {Lm2}', 'and x14,x14,x11', 'b {Lh2}', ('L', 'Lm2'), 'udiv x15,x14,x9', 'msub x14,x15,x9,x14',
        ('L', 'Lh2'), 'cmp x14,x8', 'b.ne {Lnone}', 'ldr x13,[x13]', 'b {Llp}',
        ('L', 'Lfound'), 'ldr x0,[x13,#0x18]', 'ret', ('L', 'Lnone'), 'mov x0,#0', 'ret']
TBL = ['adrp x0,0x2209000', 'add x0,x0,#0x9f0']
items = [('L', 'S'), 'ldr x8,[x19,#0x6f0]', 'ldr x9,[x19,#0x6f8]', 'adrp x11,0x2209000', 'ldr x11,[x11,#0x9f0]', 'ldr x11,[x11,#0x40]', 'mov w10,#0',
         ('L', 'c'), 'cmp x8,x9', 'b.hs {ce}', 'ldr w12,[x8],#4', 'and x12,x12,#0xfff', 'ldr x12,[x11,x12,lsl #3]', 'ldrb w12,[x12,#0x68]',
         'cmp w12,#0xa', 'b.ne {c}', 'add w10,w10,#1', 'b {c}',
         ('L', 'ce'), 'cmp w10,#2', 'b.lo {out}', 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp']
for i_, (n, t) in enumerate(FAM):
    items += fwsw.mov64(1, fwsw.fnv('SID_FW_P_' + n)) + ['bl {HAS}', 'cbz w0,{n%d}' % i_]
    for x in t: items += fwsw.mov64(1, fwsw.fnv('SID_' + n + x)) + ['bl {REM}']
    items += ['b {done}', ('L', 'n%d' % i_)]
items += [('L', 'done'), 'ldp x29,x30,[sp],#0x20', ('L', 'out'), 'ldr x9,[x19,#0x6f8]', 'b @%#x' % (H + 4),
          # HAS: x1 = name hash -> w0 = 1 when that skill is in the list
          ('L', 'HAS'), 'stp x29,x30,[sp,#-0x10]!'] + TBL + ['bl {LOOK}', 'cbz x0,{Hx}', 'ldrh w10,[x0,#0x10]', 'and w10,w10,#0xfff', 'mov w0,#0',
          'ldr x8,[x19,#0x6f0]', 'ldr x9,[x19,#0x6f8]', ('L', 'Hl'), 'cmp x8,x9', 'b.hs {Hx}', 'ldr w12,[x8],#4', 'and w12,w12,#0xfff',
          'cmp w12,w10', 'b.ne {Hl}', 'mov w0,#1', ('L', 'Hx'), 'ldp x29,x30,[sp],#0x10', 'ret',
          # REM: x1 = name hash -> removed from the list if present
          ('L', 'REM'), 'stp x29,x30,[sp,#-0x20]!'] + TBL + ['bl {LOOK}', 'cbz x0,{Rx}', 'ldrh w10,[x0,#0x10]', 'and w10,w10,#0xfff',
          'str w10,[sp,#0x18]', 'add x1,sp,#0x18', 'add x0,x19,#0x6d0', 'bl @0x854320', ('L', 'Rx'), 'ldp x29,x30,[sp],#0x20', 'ret'] + LOOK
G = fwsw.make_gaps2(gapasm)(0xe00000, 0xe00000 + 0xff000)
L, code = G.assemble(items)
code[H] = b(H, L['S'], False)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(L['S']), 'words', len(new))
