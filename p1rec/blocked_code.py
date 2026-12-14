"""Owner 2026-12-14: "guard - ... instead of "NO DAMAGE" it should show "BLOCKED" for all attacks blocked by this command".
Read (main.mem): the combat damage pop-up is a layout object (pane T_Txt); its NoDamage method 0x18F4180 plays 'Anim_Attack'
and fetches the text 'MID_Battle_Damage_NoDamage' (System_Bmap.msbt) through 0xA60820 (label in x1 at 0x18F4200/0x18F4204);
Critical 0x18F4300 does the same with MID_Battle_Damage_Critical.
Patch: 0x18F4200 'adrp x1, 0x1adc000' -> HB: x1 = 'MID_Battle_Damage_NoDamage' as before; when the scene is a Shield Ally guard
fight (shield_scene_code.py's marker, bit 31 of scene info +0x74), x1 = 'MID_Battle_Damage_Blocked' (a new string in a free
gap; the text rows are written by blocked_text.py). Back to 0x18F4208. Only x1 and x16 change.
Known limit (not traced): the marker is per fight, so a 0-damage hit by the guarded ally in that same fight also reads Blocked.
Base IPS in place, records bak_blockedcode/written.json. Run after duel_voice_code.py, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_blockedcode/'; os.makedirs(BK, exist_ok=True)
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
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]


LBL = b'MID_Battle_Damage_Blocked\0'
chk(0x18f4200, 'adrp x1, #0x1adc000'); chk(0x18f4204, 'add x1, x1, #0x3bd')
assert mem[0x1adc3bd:0x1adc3bd + 27] == b'MID_Battle_Damage_NoDamage\0'
assert struct.unpack_from('<Q', mem, 0x216b488)[0] == 0x222c860
G = fwsw.make_gaps2(gapasm)(0x1000000, 0x1a00000)
nw = (len(LBL) + 3) // 4
SA = next(a for a in G.G[G.i:] if G.cap[a] >= nw); G.G.remove(SA)    # string home: a whole free gap, not code
C = [('L', 'HB'), 'adrp x1,0x1adc000', 'add x1,x1,#0x3bd', 'adrp x16,0x216b000', 'ldr x16,[x16,#0x488]', 'ldr x16,[x16]', 'cbz x16,{bo}',
     'ldr x16,[x16,#8]', 'cbz x16,{bo}', 'ldr w16,[x16,#0x74]', 'and w16,w16,#0x80000000', 'cbz w16,{bo}',
     'adrp x1,%#x' % (SA & ~0xfff), 'add x1,x1,#%#x' % (SA & 0xfff), ('L', 'bo'), 'b @0x18f4208']
labels, code = G.assemble(C)
pad = LBL + b'\0' * (4 * nw - len(LBL))
for k in range(nw):
    assert struct.unpack_from('<I', mem, SA + 4 * k)[0] == 0; code[SA + 4 * k] = struct.unpack_from('<I', pad, 4 * k)[0]
code[0x18f4200] = b(0x18f4200, labels['HB'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); print('HB', hex(labels['HB']), 'string', hex(SA), 'words', len(code))
