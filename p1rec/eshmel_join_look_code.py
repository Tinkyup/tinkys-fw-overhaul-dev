"""Owner 2026-12-06 (a player's report: "when he recruit Eshmel they turn into a Generic NPC (original difficulty and no
carry over)"). Traced (research 2026-12-06, re-checked below): a recruit without a clear-data record builds a fresh unit:
0x1231D40 / 0x1231B80 -> 0x6D9E50 / 0x6D9C40 -> 0x6C4B30 (zeroes +0x188, name +0x840, look +0x858) -> 0x6D3200, whose look
block runs only for a person with an asset link ([person+0x270], 0x6D3250); PID_イシュマール (Person row 39) has none, so
his look stays all 0. 0x7EEF00 then adds no 男/女/頭部 token (gender byte 0) and he shows a generic body and the helmet
portrait. Save 0x71E500 / load 0x71E820 copy the look only when the unit's gender byte is set, so it never heals.
eshmel_look_code.py (1.5) hooks Unit::SetPerson 0x6DE600, which this path does not call.
Patch (base IPS, in place, records bak_eshjoin/written.json): 0x6D33A4 'cbz x21,#0x6d33cc' (common exit of 0x6D3200's look
block: skips at 0x6D3248 / 0x6D3254 / 0x6D3274, clear 0x6D3370, copy falls through) -> b stub, the 1.5 logic with the unit
in x19: if look gender +0x858 is 0 and the person root's +0x1B9 == 3 (avatar type), copy the stored avatar look
([0x220AB10]+0xB0 +0x90..+0x94) when set, else the game's default (gender 1, rest 0); then 'cbz x21' and back to 0x6D33A8.
x8-x10 are dead there (0x6D33A8.. reload them). Covers every builder that calls 0x6D3200.
Not fixed: an Eshmel saved blank before this patch stays blank (see CHANGES). In place; run again after any script that
rebuilds the IPS from an older backup (eshmel_look_code.py, recruit_boons_code.py)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_eshjoin/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
H = 0x6d33a4
chk(0x6d3238, 'mov x19, x0'); chk(0x6d3250, 'ldr x8, [x22, #0x270]'); chk(0x6d3254, 'cbz x8, #0x6d33a4')
chk(0x6d3248, 'b.eq #0x6d33a4'); chk(0x6d3274, 'b.ne #0x6d33a4'); chk(0x6d3370, 'b #0x6d33a4')
chk(H, 'cbz x21, #0x6d33cc'); chk(0x6d33a8, 'ldr x1, [x21, #0x70]'); chk(0x6d33b4, 'ldr x8, [x19, #0x190]')
for a in range(0x6d3200, 0x6d3500, 4): assert cover(a) is None, ('patched already', hex(a))
G = Gaps(0x1400000, 0x1500000)
labels, code = G.assemble([('L', 'S'),
    'ldrb w8,[x19,#0x858]', 'cbnz w8,{done}',
    'ldr x8,[x19,#0x188]', 'cbz x8,{done}',
    ('L', 'up'), 'ldr x9,[x8,#0x270]', 'cbz x9,{root}', 'mov x8,x9', 'b {up}',
    ('L', 'root'), 'ldrb w9,[x8,#0x1b9]', 'cmp w9,#3', 'b.ne {done}',
    'adrp x10,0x220a000', 'ldr x10,[x10,#0xb10]', 'cbz x10,{dflt}', 'ldr x10,[x10,#0xb0]', 'cbz x10,{dflt}',
    'ldrb w9,[x10,#0x90]', 'cbz w9,{dflt}',
    'strb w9,[x19,#0x858]', 'ldrb w9,[x10,#0x91]', 'strb w9,[x19,#0x859]', 'ldrb w9,[x10,#0x92]', 'strb w9,[x19,#0x85a]',
    'ldrb w9,[x10,#0x93]', 'strb w9,[x19,#0x85b]', 'ldrb w9,[x10,#0x94]', 'strb w9,[x19,#0x85c]', 'b {done}',
    ('L', 'dflt'), 'mov w9,#1', 'strb w9,[x19,#0x858]', 'add x9,x19,#0x859', 'str wzr,[x9]',
    ('L', 'done'), 'cbz x21,{z}', 'b @0x6d33a8', ('L', 'z'), 'b @0x6d33cc'])
code[H] = b(H, labels['S'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(dict(code), H, 50)
print('records', len(new))
