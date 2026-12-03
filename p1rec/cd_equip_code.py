"""Always-on code patch (Mods/exefs), owner 2026-12-01: a unit that takes its clear-data record keeps the record's equipped
abilities and combat arts instead of an automatic pick.
Traced: Unit::Merge 0x6E47A0(unit x19, record x22, flag w21). With flag 1 (the game's clear-data join 0x8F9894 and the
Clear Data Carry-Over stubs) it ends with 0x6CF800(unit, 0) and 0x6CFA40(unit, 0): each clears the unit's equipped list
(abilities: list object unit+0x4F0, vector +0x510/+0x518, cleared by 0x6CEAD0; arts: object unit+0x490, vector
+0x4B0/+0x4B8) and refills it from the unit's skill list +0x450 - skills of type 1 (abilities, up to 5) when unit+0x480
bit 1 is set, type 2 (arts, up to 0x855620()+3) when bit 2 is set - through 0x6CFC80, which adds each with
0x8535A0(list object, &skill, 1).
Patch: the two calls (0x6E4BA0, 0x6E4BAC) go through stubs. Each runs the original routine with its auto-pick bit of
unit+0x480 cleared for the call (so the list is cleared and the routine's own follow-up runs, nothing is picked), puts the
bit back, then adds the record's own equipped entries in order with 0x8535A0 (which only accepts skills the unit has)
and refreshes the unit the way the original does (bit 0x10000000 of +0x1A0, 0x6C6CC0 / 0x6C8880 / 0x6C89A0).
If the record is the unit itself, the original call runs unchanged.
Builds on the current base IPS; backup before the first run in p1rec/bak_cdequip (re-runs start from it). Re-run after
eshmel_look_code.py / recruit_level_code.py / roam_switch_code.py if any of those is re-run."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_cdequip/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
old = open(BK + 'base.ips', 'rb').read(); recs = {}; p = 5
while old[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', old, p); p += 6; recs[a] = old[p:p + n]; p += n
open(P, 'wb').write(old)
chk(0x6e4b98, 'mov x0, x19'); chk(0x6e4b9c, 'mov w1, wzr'); chk(0x6e4ba0, 'bl #0x6cf800')
chk(0x6e4ba4, 'mov x0, x19'); chk(0x6e4ba8, 'mov w1, wzr'); chk(0x6e4bac, 'bl #0x6cfa40')
chk(0x6e47c0, 'mov x22, x1'); chk(0x6cf874, 'tbz w8, #1, #0x6cf924'); chk(0x6cfaf0, 'tbz w8, #2, #0x6cfba0')
G = Gaps(0x900000, 0xc00000)
def stub(tag, orig, mask, listobj, vbeg):
    return [('L', tag),
        'cmp x0,x22', 'b.ne {%s_go}' % tag, 'b @%#x' % orig,
        ('L', tag + '_go'),
        'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]', 'mov x19,x0',
        'ldrb w20,[x19,#0x480]', 'and w8,w20,#%#x' % mask, 'strb w8,[x19,#0x480]',
        'mov w1,#0', 'bl @%#x' % orig, 'strb w20,[x19,#0x480]',
        'ldr x20,[x22,#%#x]' % vbeg, 'ldr x21,[x22,#%#x]' % (vbeg + 8),
        ('L', tag + '_loop'), 'cmp x20,x21', 'b.hs {%s_ref}' % tag,
        'add x0,x19,#%#x' % listobj, 'mov x1,x20', 'mov w2,#1', 'bl @0x8535a0', 'add x20,x20,#4', 'b {%s_loop}' % tag,
        ('L', tag + '_ref'), 'ldr w8,[x19,#0x1a0]', 'tst w8,#0x10000000', 'b.ne {%s_out}' % tag,
        'orr w8,w8,#0x10000000', 'str w8,[x19,#0x1a0]', 'mov x0,x19', 'bl @0x6c6cc0', 'mov x0,x19', 'bl @0x6c8880',
        'mov x0,x19', 'bl @0x6c89a0', 'ldr w8,[x19,#0x1a0]', 'and w8,w8,#0xefffffff', 'str w8,[x19,#0x1a0]',
        ('L', tag + '_out'), 'ldr x21,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
items = stub('ab', 0x6cf800, 0xfffffffd, 0x4f0, 0x510) + stub('ar', 0x6cfa40, 0xfffffffb, 0x490, 0x4b0)
INV = {'b.ne': 'b.eq', 'b.eq': 'b.ne', 'b.hs': 'b.lo', 'cbz': 'cbnz', 'cbnz': 'cbz'}
far = []; q = 0
for it in items:
    if isinstance(it, str) and it.split()[0] in INV and '{' in it:
        op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
        far += ['%s %s{s%d}' % (INV[op], head, q), 'b ' + tgt, ('L', 's%d' % q)]; q += 1
    elif isinstance(it, str) and it.startswith('tbnz') and '{' in it:
        reg, bit, tgt = [x.strip() for x in it[5:].split(',')]
        far += ['tbz %s,%s,{s%d}' % (reg, bit, q), 'b ' + tgt, ('L', 's%d' % q)]; q += 1
    else: far.append(it)
labels, code = G.assemble(far)
code = dict(code); code[0x6e4ba0] = b(0x6e4ba0, labels['ab'], True); code[0x6e4bac] = b(0x6e4bac, labels['ar'], True)
rec_addrs = {a - 0x100 for a in recs}
U = used(); assert not any((a + k) in U for a in code if a not in (0x6e4ba0, 0x6e4bac) for k in range(4)), 'overlap'
assert not any(a in rec_addrs for a in code), 'overlap with base records'
ips = bytearray(b'IPS32'); allrec = dict(recs); allrec.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
for a in sorted(allrec): ips += struct.pack('>IH', a, len(allrec[a])) + allrec[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
print('abilities stub'); show(dict(code), labels['ab'], 70)
print('arts stub'); show(dict(code), labels['ar'], 12)
print(len(recs), 'old records +', len(code), 'new ->', len(ips), 'bytes')
