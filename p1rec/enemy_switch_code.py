"""Owner 2026-12-04: enemy growths tiered 400/450/500, named enemies +10 (enemy_tiers.py), enemy stat caps 255 instead of 99;
with Original Difficulty ON (switch boon, fwsw.py key 6章以降) enemies keep the base game's values ("Mod values only").
Base IPS, in place; records p1rec/bak_enemysw/written.json (first-run IPS backup base.ips); hook words checked against the
game code. Gaps: fwsw.make_gaps2 in one 1 MB window (conditional branches reach).
Growth (the two readers that pick own growth / class generic growth per stat, CHANGES "Enemy growth"):
  G1 0x6D77EC 'ldrh w9, [x9, #0x21c]' in 0x6D77C0 (x2 person, x3 job, x8 stat index, x9 = person + 2*index);
  G2 0x6D6EB0 'ldrh w8, [x8, #0x21c]' in 0x6D6BE0 (person [x19+0x188], [sp+0x40] = job + 0x162, x21 stat index).
  Switch OFF: the game's code (own growth if non-zero, else Job +0x162). Switch ON: own growth non-zero -> minus the
  person's marker (+0x22E, 10 on the persons enemy_tiers.py buffed, else 0); own growth zero and stat < 8 -> the packed
  base value ((([job+0x174] | [job+0x18A] << 16) >> 4*stat) & 15) * 5; Cha (8) -> Job +0x162 as before.
Caps (Person cap +0x232 + 2*stat, the lower of it and the class cap +0x14C is used):
  C1 0x6DF28C 'ldrh w9, [x9, #0x232]' and C2 0x6DF364 'ldrh w9, [x8, #0x232]' in the cap getter 0x6DF260 (x0 unit,
  person [x0+0x188]); C3 0x6DEFA0 'ldrsh w8, [x8, #0x232]' in the stat clamp 0x6DEF38 (x8 = person + 2*stat, x19 stat).
  A person without the roster flag (フラグ +0x31 bit 0) gets cap 255 while Original Difficulty is OFF; roster persons
  (already 255 in the data) and the switch ON keep the stored value (99 for every non-roster person).
Registers: x16 / x17 are not used by the three functions (checked to their ret); x30 is saved by each function's
prologue; the instruction after each site does not read the flags.
2026-12-08: the +0x22E marker is no longer subtracted (no person has the +10 any more); enemy_named.py uses the cell. Previous .before_marker.py."""
import os, sys, json, struct, shutil
sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import md, mem, b, used
from fwsw import sw_sub, make_gaps2, DIFF
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_enemysw/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x6d77e8, 'add x9, x2, x8, lsl #1'); chk(0x6d77ec, 'ldrh w9, [x9, #0x21c]'); chk(0x6d77f0, 'cbnz w9, #0x6d77fc')
chk(0x6d77f4, 'add x9, x3, x8, lsl #1'); chk(0x6d77f8, 'ldrh w9, [x9, #0x162]'); chk(0x6d77fc, 'add x10, x3, x8, lsl #1')
chk(0x6d6e58, 'add x8, x25, #0x162'); chk(0x6d6e60, 'str x8, [sp, #0x40]'); chk(0x6d6ea8, 'ldr x8, [x19, #0x188]')
chk(0x6d6eac, 'add x8, x8, x21, lsl #1'); chk(0x6d6eb0, 'ldrh w8, [x8, #0x21c]'); chk(0x6d6eb4, 'cbnz w8, #0x6d6ec0')
chk(0x6d6eb8, 'ldr x8, [sp, #0x40]'); chk(0x6d6ebc, 'ldrh w8, [x8, x21, lsl #1]'); chk(0x6d6ec0, 'ldr x9, [sp, #0x50]')
chk(0x6df27c, 'ldr x9, [x0, #0x188]'); chk(0x6df284, 'ldrb w10, [x1]'); chk(0x6df28c, 'ldrh w9, [x9, #0x232]'); chk(0x6df290, 'cbz x8, #0x6df368')
chk(0x6df354, 'ldr x8, [x0, #0x188]'); chk(0x6df364, 'ldrh w9, [x8, #0x232]'); chk(0x6df368, 'sxth w0, w9')
chk(0x6def6c, 'add x8, x8, x19, lsl #1'); chk(0x6defa0, 'ldrsh w8, [x8, #0x232]'); chk(0x6defa4, 'ldrsh w11, [x11, #0x1d4]')
for fs, fe in ((0x6d77c0, None), (0x6d6be0, None), (0x6df260, None), (0x6def38, None)):
    seen = set()   # first access of x16 / x17 in the function must write it (dead at the sites)
    for i in md.disasm(bytes(mem[fs:fs + 0x2000]), fs):
        ops = [x.strip() for x in i.op_str.replace('[', ',').replace(']', ',').split(',') if x.strip()]
        ndst = 2 if i.mnemonic in ('ldp', 'ldpsw') else (0 if i.mnemonic.startswith('st') or i.mnemonic in ('cmp', 'cmn', 'tst', 'cbz', 'cbnz', 'tbz', 'tbnz', 'b', 'bl', 'br', 'blr', 'ret', 'retab') else 1)
        for r in ('16', '17'):
            if r in seen: continue
            pos = [j for j, x in enumerate(ops) if x in ('x' + r, 'w' + r)]
            if pos:
                assert pos[0] < ndst and not any(x in ('x' + r, 'w' + r) for x in ops[ndst:]), (hex(fs), hex(i.address), i.mnemonic, i.op_str)
                seen.add(r)
        if i.mnemonic in ('ret', 'retab'): break
    first = list(md.disasm(bytes(mem[fs:fs + 0x20]), fs))
    assert any(i.mnemonic == 'stp' and 'x30' in i.op_str for i in first), hex(fs)
for s in (0x6d77ec, 0x6d6eb0, 0x6df28c, 0x6df364, 0x6defa0): assert cover(s) is None, ('site already patched', hex(s))
SW = 'esw'
unpack = lambda dst, idx, lo, hi: ['ldrh w%s,[%s]' % (dst, lo), 'ldrh w17,[%s]' % hi, 'orr w%s,w%s,w17,lsl #16' % (dst, dst),
                                   'lsl w17,%s,#2' % idx, 'lsr w%s,w%s,w17' % (dst, dst), 'and w%s,w%s,#15' % (dst, dst),
                                   'add w%s,w%s,w%s,lsl #2' % (dst, dst, dst)]
G1 = ['ldrh w9,[x9,#0x21c]', 'bl {%s}' % SW, 'cbz w16,{g1off}',
      'cbz w9,{g1gen}', 'ldrh w16,[x2,#0x22e]', 'mov w9,w9', 'b @0x6d77fc',
      ('L', 'g1gen'), 'cmp w8,#8', 'b.hs {g1cls}'] + unpack('9', 'w8', 'x3,#0x174', 'x3,#0x18a') + ['b @0x6d77fc',
      ('L', 'g1off'), 'cbz w9,{g1cls}', 'b @0x6d77fc',
      ('L', 'g1cls'), 'add x9,x3,x8,lsl #1', 'ldrh w9,[x9,#0x162]', 'b @0x6d77fc']
G2 = ['ldrh w8,[x8,#0x21c]', 'bl {%s}' % SW, 'cbz w16,{g2off}',
      'cbz w8,{g2gen}', 'ldr x16,[x19,#0x188]', 'ldrh w16,[x16,#0x22e]', 'mov w8,w8', 'b @0x6d6ec0',
      ('L', 'g2gen'), 'cmp x21,#8', 'b.hs {g2cls}', 'ldr x16,[sp,#0x40]'] + unpack('8', 'w21', 'x16,#0x12', 'x16,#0x28') + ['b @0x6d6ec0',
      ('L', 'g2off'), 'cbz w8,{g2cls}', 'b @0x6d6ec0',
      ('L', 'g2cls'), 'ldr x8,[sp,#0x40]', 'ldrh w8,[x8,x21,lsl #1]', 'b @0x6d6ec0']
def cap(lbl, load, reg, person, back):
    # person pointer first: C3's load overwrites x8
    return person + [load] + ['ldrb w16,[x16,#0x31]', 'and w16,w16,#1', 'cbnz w16,{%s}' % (lbl + 'k'), 'bl {%s}' % SW, 'cbnz w16,{%s}' % (lbl + 'k'),
                              'mov %s,#255' % reg, ('L', lbl + 'k'), 'b @%#x' % back]
C1 = cap('c1', 'ldrh w9,[x9,#0x232]', 'w9', ['ldr x16,[x0,#0x188]'], 0x6df290)
C2 = cap('c2', 'ldrh w9,[x8,#0x232]', 'w9', ['ldr x16,[x0,#0x188]'], 0x6df368)
C3 = cap('c3', 'ldrsh w8,[x8,#0x232]', 'w8', ['sub x16,x8,x19,lsl #1'], 0x6defa4)
G = make_gaps2(gapasm)(0x6e0000, 0x7d0000)
labels, code = G.assemble([('L', 'g1')] + G1 + [('L', 'g2')] + G2 + [('L', 'c1')] + C1 + [('L', 'c2')] + C2 + [('L', 'c3')] + C3 + sw_sub(SW, DIFF))
for site, lab in ((0x6d77ec, 'g1'), (0x6d6eb0, 'g2'), (0x6df28c, 'c1'), (0x6df364, 'c2'), (0x6defa0, 'c3')):
    code[site] = b(site, labels[lab], False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
assert all(next(md.disasm(bytes(m[a:a + 4]), a), None) for a in code), 'undecodable word'
print('enemy switch code: %d words; stubs g1 %#x g2 %#x c1 %#x c2 %#x c3 %#x sw %#x' % (
    len(new), labels['g1'], labels['g2'], labels['c1'], labels['c2'], labels['c3'], labels[SW]))
