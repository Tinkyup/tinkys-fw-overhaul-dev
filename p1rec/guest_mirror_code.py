"""Always-on code patch (Mods/exefs), owner 2026-12-01: story-map guest copies take your own unit's data.
Owner: "If I don't have the unit in the army, use the guest copy"; chose "Copy mirrors your unit" (script events in the
map scripts name the copies, so the copy keeps its identity).
Found: the Dispos deploy loop (around 0x741E00) handles a player-side row (軍 0) by looking its character up in the army
(0x6EC820, mask 0x50); when not found (a guest copy is never in the army) it makes the unit from the row with 0x743040,
called at 0x742358 (0x742068 is the call for the other forces).
Patch: 0x742358 'bl 0x743040' -> stub: run 0x743040; if a unit came back, the Part is not 0 (prologue copies stay as they
are; [[0x220AB10]+0x3C], 0 = prologue per BattleField's level table), the unit's character (+0x188) has no roster
number (+0x30 == 0) and borrows its look (Person アセット流用, runtime +0x270, followed to the end like the game at
0x6DE658) from another character, and that character has a unit in the army (0x6EC820 with the same mask 0x50) -> the
copy takes that unit's data with the game's merge Unit::Merge 0x6E47A0(copy, your unit, 1): class, level, stats,
items, skills; not the character (+0x188), so the map script still finds the copy. Runs after the optional Clear Data
Carry-Over (which may give the copy a clear-data record first), so your current unit wins.
Command battles (owner 2026-12-01: "Yes mirror in command battle"): their units (CmdBtl.bin starting guests and side
lists, script AddTemporaryGuest / AddTemporaryUnit) are made by the queue consumer 0x1051820 at 0x1051990 into x20
(request in x23, type +0x40: 1 = enemy side). 0x1051990 itself is wrapped by Clear Data Carry-Over, so the next
instruction 0x1051994 'ldr w8,[x23,#0x40]' -> stub: Part != 0, type != 1, the unit's character followed through
アセット流用 to its end (a real character is its own end) has a unit in the army (0x6EC820, mask 0x50) that is not x20
-> Unit::Merge(x20, your unit, 1); then the original instruction. x0-x17 / x30 saved around the calls.
In place; drops its own earlier records (bak_guestmirror/written.json)."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_guestmirror/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): recs.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + rs[a]
    open(P, 'wb').write(bytes(o + b'EEOF'))
wr(recs)
SITE = 0x742358
chk(SITE, 'bl #0x743040'); chk(SITE - 8, 'add x0, sp, #0x78'); chk(SITE + 4, 'str x0, [sp, #0x90]')
chk(0x7421fc, 'mov w8, #0x50'); chk(0x742210, 'bl #0x6ec820')
assert SITE + 0x100 not in recs
INV = {'b.eq': 'b.ne', 'b.ne': 'b.eq', 'cbz': 'cbnz', 'cbnz': 'cbz'}
def farify(items):
    far = []; q = [0]
    for it in items:
        if isinstance(it, str) and it.split()[0] in INV and '{' in it:
            op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
            far += ['%s %s{s%d}' % (INV[op], head, q[0]), 'b ' + tgt, ('L', 's%d' % q[0])]; q[0] += 1
        else: far.append(it)
    return far
items = [('L', 'entry'),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]',
 'bl @0x743040', 'mov x19,x0', 'cbz x0,{out}',
 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{out}', 'ldr w9,[x8,#0x3c]', 'cbz w9,{out}',
 'ldr x9,[x19,#0x188]', 'cbz x9,{out}', 'ldrb w11,[x9,#0x30]', 'cbnz w11,{out}', 'mov x10,x9',
 ('L', 'up'), 'ldr x11,[x10,#0x270]', 'cbz x11,{top}', 'mov x10,x11', 'b {up}',
 ('L', 'top'), 'cmp x10,x9', 'b.eq {out}',
 'str x10,[sp,#0x20]', 'mov w8,#0x50', 'str w8,[sp,#0x28]', 'add x0,sp,#0x20', 'add x1,sp,#0x28', 'bl @0x6ec820',
 'cbz x0,{out}', 'cmp x0,x19', 'b.eq {out}',
 'mov x1,x0', 'mov x0,x19', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'out'), 'mov x0,x19', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
SITE2 = 0x1051994
chk(SITE2, 'ldr w8, [x23, #0x40]'); chk(SITE2 - 4, 'bl #0x6d8ad0'); chk(SITE2 + 4, 'cmp w8, #1'); chk(0x105197c, 'ldrb w8, [x23, #0x3c]')
assert SITE2 + 0x100 not in recs
sv = ['sub sp,sp,#0xb0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['str x30,[sp,#0x90]']
rs_ = ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['ldr x30,[sp,#0x90]', 'add sp,sp,#0xb0']
items2 = [('L', 'cb')] + sv + [
 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{cbout}', 'ldr w9,[x8,#0x3c]', 'cbz w9,{cbout}',
 'ldr w9,[x23,#0x40]', 'cmp w9,#1', 'b.eq {cbout}',
 'cbz x20,{cbout}', 'ldr x10,[x20,#0x188]', 'cbz x10,{cbout}',
 ('L', 'cbup'), 'ldr x11,[x10,#0x270]', 'cbz x11,{cbtop}', 'mov x10,x11', 'b {cbup}',
 ('L', 'cbtop'), 'str x10,[sp,#0xa0]', 'mov w8,#0x50', 'str w8,[sp,#0xa8]', 'add x0,sp,#0xa0', 'add x1,sp,#0xa8',
 'bl @0x6ec820', 'cbz x0,{cbout}', 'cmp x0,x20', 'b.eq {cbout}',
 'mov x1,x0', 'mov x0,x20', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'cbout')] + rs_ + ['ldr w8,[x23,#0x40]', 'b @%#x' % (SITE2 + 4)]
G = Gaps(0x1600000, 0x1a00000)
labels, code = G.assemble(farify(items))
code = dict(code); code[SITE] = b(SITE, labels['entry'], True)
labels2, code2 = G.assemble(farify(items2))
code.update(code2); code[SITE2] = b(SITE2, labels2['cb'], False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); wr(recs)
show(dict(code), labels['entry'], 80); show(dict(code), labels2['cb'], 80)
print('records', len(recs))
