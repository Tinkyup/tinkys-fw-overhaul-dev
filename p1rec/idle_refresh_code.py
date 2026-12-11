"""Owner 2026-12-10: "riposte is pretty feature complete , except for when you zoom while pressing R3 up, the unit still looks like
regular idle, not guarding idle (the guarding idle works when enemy attacks the unit)".
Traced (main.mem, read only):
  - Every map motion request 0x81FB60(unit, hash, ..) asks the idle chooser 0x81F560 (stance_idle_code.py makes it return GuardLoop
    for a unit with a stance status) and stores the result as the model's idle-after-motion, [[unit+0x108]+0x48]+0x70
    (0x81FCE8..0x81FD1C; IdleLoop is stored as 0). The idle refresh 0x81FFB0(unit) does the same store (0x820028) and replaces a
    running idle loop; it does nothing while [unit+0x20] is set.
  - Statuses are added by 0x6CC220. The two grant loops a skill action uses call it without refreshing the idle: the combat-log loop
    0x79A6C0 (status type 0x0E, call at 0x79A914) and the action-skill grant 0x748B60 (call at 0x748D28). So the idle stored at the
    gesture / attack request, before the status existed, stays IdleLoop until the next motion request or phase tick.
  - Not traced: which of the two loops grants SID_[e]FW_リポストの構え[効果] (both are covered), and what the R3 close-up camera does
    with the model's idle (inferred to show the same stored idle).
Patch (main IPS, in place, records bak_idlerefresh/written.json): both 'bl 0x6CC220' sites -> bl HK: HK calls 0x6CC220 with the same
arguments, keeps its result, calls 0x81FFB0(unit), returns the result. Applies to every status these loops add (the refresh only
changes the idle when the chooser's answer differs). Run after the other in-place code scripts, then skill_limit_code.py.
Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_idlerefresh/'; os.makedirs(BK, exist_ok=True)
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
chk(0x79a910, 'mov x1, x19'); chk(0x79a914, 'bl #0x6cc220'); chk(0x748d24, 'mov x1, x22'); chk(0x748d28, 'bl #0x6cc220')
chk(0x81ffc4, 'ldr w8, [x0, #0x20]'); chk(0x820028, 'str w8, [x21, #0x70]')
C = [('L', 'HK'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'bl @0x6cc220', 'str w0,[sp,#0x18]',
     'ldr x0,[sp,#0x10]', 'bl @0x81ffb0', 'ldr w0,[sp,#0x18]', 'ldp x29,x30,[sp],#0x20', 'ret']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
for s in (0x79a914, 0x748d28):
    assert cover(s) is None, hex(s); code[s] = b(s, labels['HK'], True)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('HK',)}, 'words', len(code))
