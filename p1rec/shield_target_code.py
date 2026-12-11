"""Owner 2026-12-11: Shield Ally "Can only guard a unit that has already finished their turn (like dancing requirement)".
Traced (main.mem, read only): the target check 0x781B40 switches on the skill's 効果 at 0x781D00 ('ldrb w11,[x10,#0xfa]';
'sub w11,w11,#9'; 'cmp w11,#0x1d'; jump table 0x1B766A6); case 12 (Dance) at 0x781EA4 returns the unit's acted flag
(unit+0x1A0 bit 0). x10 is the skill row, w12 is free there (the switch reloads it).
Patch (main IPS, in place, records bak_shieldtarget/written.json): 0x781D08 'sub w11,w11,#9' -> b HK. HK: if the skill's 配置確率
(+0x27A) is 0xF6 (shield_target.py marks SID_FW_盾の守り), w11 = 12; then 'sub w11,w11,#9' and back to 0x781D0C. Every other
skill runs the original switch. Run after the other in-place code scripts, then skill_limit_code.py.
Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_shieldtarget/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x781d00, 'ldrb w11, [x10, #0xfa]'); chk(0x781d08, 'sub w11, w11, #9'); chk(0x781d0c, 'cmp w11, #0x1d')
chk(0x781d14, 'adrp x12, #0x1b76000'); chk(0x781ea4, 'ldrb w8, [x24, #0x1a0]'); chk(0x781ea8, 'and w9, w8, #1')
assert mem[0x1b766a6 + 3] == (0x781ea4 - 0x781d2c) // 4
C = [('L', 'HT'), 'ldrb w12,[x10,#0x27a]', 'cmp w12,#0xf6', 'b.ne {HT1}', 'mov w11,#12', ('L', 'HT1'), 'sub w11,w11,#9',
     'b @0x781d0c']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
s = 0x781d08; assert cover(s) is None, hex(s); code[s] = b(s, labels['HT'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('HT',)}, 'words', len(code))
