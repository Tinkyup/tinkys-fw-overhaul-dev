"""Always-on code patch (Mods/exefs): Eshmel never ends up with an empty look.
Found (owner's user's Auto, 2026-11-30): Eshmel's unit carried no look (gender / body / head / skin / hair bytes all 0),
so no 男/女/身体/頭部/肌色/髪色 token was added (0x7EEF00 skips a look whose gender byte is 0) and he showed a generic
body with the default helmet portrait. Unit::SetPerson 0x6DE600 copies the look onto an avatar-type person (person
root +0x1B9 == 3: PID_イシュマール and every story copy of him) from an Eshmel in the army, else the saved avatar look
([0x220AB10]+0xB0 +0x70 when +0x90 is set), else the blank default 0x2234AE0, and a blank source clears the unit's own
look (0x6DE730). The block for PID_イシュマール itself already falls back to the game's own default look
(gender 1, rest 0: 0x6DE8E4) when it finds nothing, but only when no source unit is found.
Patch: hook at 0x6DE928 (the common exit of both blocks, before the stat refresh): if the unit's look gender byte
(+0x858) is still 0 and the person root's +0x1B9 is 3, copy the stored avatar look ([0x220AB10]+0xB0, bytes +0x90..+0x94,
the same block the game reads; owner 2026-11-30: use the stored customization) when its gender byte is set, else write the game's own default (gender 1, body / head / skin /
hair 0), as 0x6DE8E4 does. Anything that already has a look is left alone. Appended to the base IPS; backup of the IPS
before this patch in p1rec/bak_eshlook (a re-run starts from it). NOTE: recruit_boons_code.py rebuilds the base IPS
from its own older backup; re-run this script after it if that one is ever re-run."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_eshlook/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
old = open(BK + 'base.ips', 'rb').read(); recs = {}; p = 5
while old[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', old, p); p += 6; recs[a] = old[p:p + n]; p += n
open(P, 'wb').write(old)
HOOK = 0x6de928
chk(HOOK, 'add x1, sp, #8'); chk(0x6de92c, 'mov w2, #1'); chk(0x6de8e4, 'mov w8, #1'); chk(0x6de66c, 'ldrb w8, [x9, #0x1b9]')
G = Gaps(0x800000, 0xa00000)
labels, stub = G.assemble([
    'ldrb w8,[x20,#0x858]', 'cbnz w8,{done}',
    'ldr x8,[x20,#0x188]', 'cbz x8,{done}',
    ('L', 'up'), 'ldr x9,[x8,#0x270]', 'cbz x9,{root}', 'mov x8,x9', 'b {up}',
    ('L', 'root'), 'ldrb w9,[x8,#0x1b9]', 'cmp w9,#3', 'b.ne {done}',
    'adrp x10,0x220a000', 'ldr x10,[x10,#0xb10]', 'cbz x10,{dflt}', 'ldr x10,[x10,#0xb0]', 'cbz x10,{dflt}',
    'ldrb w9,[x10,#0x90]', 'cbz w9,{dflt}',
    'strb w9,[x20,#0x858]', 'ldrb w9,[x10,#0x91]', 'strb w9,[x20,#0x859]', 'ldrb w9,[x10,#0x92]', 'strb w9,[x20,#0x85a]',
    'ldrb w9,[x10,#0x93]', 'strb w9,[x20,#0x85b]', 'ldrb w9,[x10,#0x94]', 'strb w9,[x20,#0x85c]', 'b {done}',
    ('L', 'dflt'), 'mov w9,#1', 'strb w9,[x20,#0x858]', 'add x9,x20,#0x859', 'str wzr,[x9]',
    ('L', 'done'), 'add x1,sp,#8', 'b @0x6de92c'])
code = dict(stub); code[HOOK] = b(HOOK, min(stub), False)
rec_addrs = {a - 0x100 for a in recs}
U = used(); assert not any((a + k) in U for a in stub for k in range(4)), 'overlap'
assert not any(a in rec_addrs for a in code), 'overlap with base records'
ips = bytearray(b'IPS32')
allrec = dict(recs); allrec.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
for a in sorted(allrec): ips += struct.pack('>IH', a, len(allrec[a])) + allrec[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
show(dict(code), HOOK, 30)
print(len(recs), 'old records +', len(code), 'new ->', len(ips), 'bytes')
