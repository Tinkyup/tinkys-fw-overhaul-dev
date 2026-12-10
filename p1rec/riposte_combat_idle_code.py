"""Owner 2026-12-10: "I want the stance visible when attacked by enemy", "I want it to be start with guardloop if in riposte".
Combat scene (animations on): a fighter whose map unit has SID_[e]FW_リポストの構え[効果] waits in GuardLoop.
Traced (main.mem, read only):
  0x10B95D0(x0): picks a combat fighter's waiting clip (hash, h*31 of the name): IdleLoop 0x0723D4B8 or GuardLoop 0x6C4E9EC9
    depending on scene flags; x11 = [x0+8] = game::combat::CombatCharacter, side at +0x60 (sides 2 / 3 always get IdleLoop).
    Callers store the result, e.g. 0x10AEBB4 -> [x19+0x44].
  CombatCharacter (ctor 0x1085F80) holds no unit pointer. The map battle reaches the combat HUD instead: the battle-scene proc state
    0xE83490 (and 0xEB8430 for another battle proc) calls 0x17F8870(HUD [0x2259978], battle), which stores the battle at HUD +0x98;
    the HUD reads the side-0 unit as [battle + 0x28] (0x17F8174 via 0x17F8360). duty_redirect_code.py: sides at battle +0x10 + 0x2F8 * n,
    unit at battle + 0x2F8 * n + 0x28.
Patch: 0x10B95D0 'mov x8, x0' -> b stub. Stub (frame of its own, x0 kept): side = [[x0+8]+0x60]; side 0 / 1 only; battle = [[0x2259978]+0x98];
  unit = [battle + side * 0x2F8 + 0x28]; if the unit has the Riposte status (skill handle 0x849560 by name hash, list check 0x8534F0 on
  unit +0x6D0, as stance_idle_code.py) -> return GuardLoop; else 'mov x8, x0' and continue at 0x10B95D4.
Assumptions NOT verified in code: combat side n = map battle side n; HUD +0x98 holds the battle of the combat being shown (it is set at the
start of each battle scene; a combat without that setter would read the previous battle).
Base IPS in place, records bak_ripostecombat/written.json. Run after stance_idle_code.py, then skill_limit_code.py. Untested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_ripostecombat/'; os.makedirs(BK, exist_ok=True)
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
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def h31(t):
    h = 0
    for c in t.encode(): h = (h * 31 + c) & 0xffffffff
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
assert h31('GuardLoop') == 0x6c4e9ec9 and h31('IdleLoop') == 0x0723d4b8
chk(0x10b95d0, 'mov x8, x0'); chk(0x10b95d4, 'ldr x11, [x8, #8]'); chk(0x10b95d8, 'mov w0, #0xd4b8'); chk(0x10b9648, 'mov w0, #0x9ec9')
chk(0x10b95e0, 'ldrsw x13, [x11, #0x60]')
chk(0x17f8884, 'str x1, [x0, #0x98]'); chk(0xe834bc, 'add x8, x8, #0x978'); chk(0x17f8174, 'ldr x8, [x8, #0x1b8]')
chk(0x8534f0, 'ldr w8, [x1]')
ST = 'SID_[e]FW_リポストの構え[効果]'
C = [('L', 'RC'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'mov x19,x0',
     'ldr x8,[x0,#8]', 'cbz x8,{no}', 'ldrsw x9,[x8,#0x60]', 'cmp x9,#1', 'b.hi {no}',
     'adrp x10,0x2259000', 'ldr x10,[x10,#0x978]', 'cbz x10,{no}', 'ldr x10,[x10,#0x98]', 'cbz x10,{no}',
     'mov x11,#0x2f8', 'madd x10,x9,x11,x10', 'ldr x20,[x10,#0x28]', 'cbz x20,{no}'] + mov64(8, fnv(ST)) + [
     'str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560',
     'ldr w8,[sp,#0x28]', 'and w8,w8,#0x7fff', 'cbz w8,{no}', 'str w8,[sp,#0x28]',
     'add x0,x20,#0x6d0', 'add x1,sp,#0x28', 'bl @0x8534f0', 'and w0,w0,#1', 'cbz w0,{no}',
     'movz w0,#0x9ec9', 'movk w0,#0x6c4e,lsl #16', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret',
     ('L', 'no'), 'mov x0,x19', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'mov x8,x0', 'b @0x10b95d4']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
code[0x10b95d0] = b(0x10b95d0, labels['RC'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({'RC': hex(labels['RC'])}, 'words', len(code))
