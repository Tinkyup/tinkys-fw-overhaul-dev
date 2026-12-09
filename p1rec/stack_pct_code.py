"""Owner 2026-12-09: "can you make any +2 stat a flat +5% (on the base) instead? maxed at +25%? Same applies for crit, hit and avo, use the
permanent stat"; "prestige ones should change too"; "approve, prestige should make the % higher tho" (reading taken: Prestige +8% per stack).
Code half (data half: stack_pct_data.py). Traced:
- Timing-2 skill stats are summed per skill entry by two lambdas: 0x903520 (base stats HP..Mov: flat s16 at Skill +0x180.., float x at
  +0x198..+0x1C0) and 0x902E60 (combat Atk..AS: flat +0x14A.., float +0x15C..+0x17C). The flat value is multiplied by the stack count
  (entry word bits 22-26 since skill_limit_code.py, 19-23 in the base game; + 1; madd), the float multiplier is applied once whatever the stack count (ldr s0,[skill,#off]; fmul s0,s0,s1).
- 0x6DEF30 (unit stat): mult > 1 -> stat = own stat x mult + flat skill bonus (the multiplier is not applied to the flat bonuses).
This script: each of the 20 'ldr s0,[xN,#off]' sites -> 'bl T_k'; T_k loads the float, puts the skill in x16 and jumps to C:
if 重複数 (Skill +0x119) == 5, s0 = 1 + (s0 - 1) x stacks, else unchanged. Only rows with 重複数 5 and a float other than 1 are affected
(no such row before stack_pct_data.py; it asserts that). Registers other than s0 / x16 preserved; flags clobbered (not live there).
In place; records bak_stackpct/written.json."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_stackpct/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw, re
SITES = []
for lo, hi, offs in ((0x902e60, 0x903158, range(0x15c, 0x180, 4)), (0x903520, 0x903ca0, range(0x198, 0x1c4, 4))):
    ins = list(md.disasm(bytes(mem[lo:hi]), lo))
    for i, x in enumerate(ins):
        m = re.match(r'(s0), \[(x\d+), #(0x[0-9a-f]+)\]$', x.op_str)
        if x.mnemonic == 'ldr' and m:
            assert ins[i + 1].mnemonic == 'fmul' and ins[i + 1].op_str == 's0, s0, s1', hex(x.address)
            SITES.append((x.address, m.group(2), int(m.group(3), 16)))
assert [o for _, _, o in SITES] == list(range(0x15c, 0x180, 4)) + list(range(0x198, 0x1c4, 4)), SITES
items = []
for k, (a, r, o) in enumerate(SITES):
    items += [('L', 'T%d' % k), 'ldr s0,[%s,#%#x]' % (r, o), 'mov x16,%s' % r, 'b {C}']
items += [('L', 'C'), 'stp x9,x10,[sp,#-0x20]!', 'stp d1,d2,[sp,#0x10]', 'ldrb w9,[x16,#0x119]', 'cmp w9,#5', 'b.ne {Co}',
          'ldr w9,[x19]', 'ubfx w9,w9,#22,#5', 'add w9,w9,#1', 'scvtf s1,w9', 'fmov s2,#1.0', 'fsub s0,s0,s2', 'fmul s0,s0,s1',
          'fadd s0,s0,s2', ('L', 'Co'), 'ldp d1,d2,[sp,#0x10]', 'ldp x9,x10,[sp],#0x20', 'ret']
G = fwsw.make_gaps2(gapasm)(0x600000, 0x6ff000)
labels, code = G.assemble(items)
for k, (a, r, o) in enumerate(SITES): code[a] = b(a, labels['T%d' % k], True)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(labels, open(BK + 'labels.json', 'w'))
print('sites', len(SITES), 'words', len(code), 'C', hex(labels['C']))
