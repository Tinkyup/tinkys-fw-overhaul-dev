"""Always-on code patch (Mods/exefs): the Boons of Salvation tables hold 80 kinds instead of 32, so the pack's
recruit switches (kinds 33-71) have a level and an ON/OFF state variable of their own.
Found: two vectors of 0x28-byte variable handles, level 0x2238620 and state 0x2238638, sized to 32 in the init
0x9ED000 and named '因果報酬_レベル' / '因果報酬_状態' + '_' + suffix[kind] (0x65C740; suffix array 0x1FF71C0, 32
names). The variables are registered by 0x82F3E0 through 0x9ECEC0, which walks kinds 0-31 twice. Everything else
indexes the vectors by a row's 効果 byte without a bound, and the menu builds its list from hash maps keyed by kind.
State 1 = OFF (0x9EC5AC `cmp w8,#1`), 0 / absent = ON.
Patch: every 32 / 31 / 0x500 in the init and in the registration walk becomes 80 / 79 / 0xC80, and the name loop
switches to the static name list 0x1FD9C48 ('0章','1章',...; 54 distinct names) from index 32 on, so kind 33's
variables are 因果報酬_レベル_1章 / 因果報酬_状態_1章, kind k's use name k-32. Kind 32 stays unused (the init uses 0x20
as its 'no previous kind' sentinel)."""
import os, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
N = 80
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid
old = open('/home/claude/p1rec/bak_recruit/exefs/%s.ips' % bid, 'rb').read(); recs = {}; p = 5
while old[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', old, p); p += 6; recs[a] = old[p:p + n]; p += n
open(P, 'wb').write(old)                      # start from the backup so a re-run is clean
simple = [(0x9ecf14, 'cmp w20, #0x20', 'cmp w20,#%d' % N), (0x9ecf94, 'cmp w19, #0x20', 'cmp w19,#%d' % N),
          (0x9ed33c, 'cmp x10, #0x1f', 'cmp x10,#%d' % (N - 1)), (0x9ed3e4, 'cmp x10, #0x1f', 'cmp x10,#%d' % (N - 1)),
          (0x9ed344, 'mov w8, #0x20', 'mov w8,#%d' % N), (0x9ed3ec, 'mov w8, #0x20', 'mov w8,#%d' % N),
          (0x9ed35c, 'cmp x9, #0x500', 'cmp x9,#%d' % (N * 0x28)), (0x9ed404, 'cmp x9, #0x500', 'cmp x9,#%d' % (N * 0x28)),
          (0x9ed364, 'add x20, x8, #0x500', 'add x20,x8,#%d' % (N * 0x28)), (0x9ed40c, 'add x20, x8, #0x500', 'add x20,x8,#%d' % (N * 0x28)),
          (0x9ed4d0, 'cmp x22, #0x500', 'cmp x22,#%d' % (N * 0x28))]
code = {}
for a, was, new in simple: chk(a, was); code[a] = asm(new)
chk(0x9ed4a4, 'ldr x21, [x23], #8'); chk(0x9ed4a8, 'mov x1, x19'); chk(0x9ed46c, 'adrp x23, #0x1ff7000'); chk(0x9ed4cc, 'add x22, x22, #0x28')
G = Gaps(0x800000, 0xa00000)
labels, stub = G.assemble(['cmp x22,#0x500', 'b.ne {go}', 'adrp x23,0x1fd9000', 'add x23,x23,#0xc48', ('L', 'go'), 'ldr x21,[x23],#8', 'b @0x9ed4a8'])
START = min(stub); code.update(stub); code[0x9ed4a4] = b(0x9ed4a4, START, False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
ips = bytearray(b'IPS32')
allrec = dict(recs); allrec.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
for a in sorted(allrec): ips += struct.pack('>IH', a, len(allrec[a])) + allrec[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
show(dict(code), 0x9ed4a0, 14)
print(len(recs), 'old records +', len(code), 'new ->', len(ips), 'bytes')
