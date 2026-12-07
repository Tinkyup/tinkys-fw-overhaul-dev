"""Owner 2026-12-07 ("maxim prestige blink - after swapping he cannot move, just can attack"; chose: move up to 2, then attack).
Traced (main.mem): after an action 0x763D20 asks 0x7484F0 (action skill has 攻撃 -> the unit goes on; Maxim's Encore on Swap / Foul
Play). True: player's next state (proc [0x220F890] +0x98) = 0xD, the command menu. Only when false are 0x6CAF30 / 0x74A500 (canto:
sets record flag 0x4000, move power +0x34) asked, next state 4 (choose a tile). So Encore hid the canto. Flag 0x4000 also closes
Attack / arts (0x7497E0 by action type, 0x749BC0 by art).
Data: SID_[e]FW_P_瞬転[再移動2] 配置確率 (+0x27A) = 0xEB (marker only; also in prestige_data.py).
Patch (base IPS in place, bak_blinkmove/written.json; run any time after the other code scripts). Two record flag bits (+0x3180) that
no found game access uses: bit 40 = "the Blink move was given in this action", bit 41 = "canto just prepared by S1". The word is
zeroed with the record and kept in the undo history like the other bits.
  0x763EAC 'bl 0x7484F0' -> S1: false -> false. Bit 40 already set -> clear 0x4000, true (menu, no second move). Not a player-controlled
      turn (control byte 1 and no auto battle), no 0xEB status in the unit's list (+0x6F0), or 0x74A500 false (no tile to go to) ->
      true, as before. Otherwise (0x74A500 has prepared the canto) set bits 40 + 41 and return false: the game's canto path runs.
  0x763F04 'bl 0x74A500' -> S2: bit 41 set -> clear it, true (already prepared); bit 40 set -> false (one move per turn); else 0x74A500.
  Menu / target-list callers of 0x7497E0 and 0x749BC0 -> S3 / S4: with bit 40 and 0x4000 set, 0x4000 is hidden during the call, so
      the commands open are the ones Encore opens today. Range display callers (0xF42xxx / 0xF43xxx) untouched."""
import os, sys, json, struct, shutil, subprocess
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_blinkmove/'; os.makedirs(BK, exist_ok=True)
SB = R + 'Mods/romfs/GameData/Skill.bin'
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
if not os.path.exists(BK + 'GameData_Skill.bin'): shutil.copy(SB, BK + 'GameData_Skill.bin')
from sk import SK
S = SK(SB); K = 'SID_[e]FW_P_瞬転[再移動2]'; PJ = next(j for j, f in enumerate(S.F) if f[3] == 0x27a); assert S.F[PJ][0] == '配置確率'
assert not [k for k in S.rows if k and k != K and S.get(k, PJ) == 0xEB]
if S.get(K, PJ) != 0xEB: S.num(K, PJ, 0xEB); S.save(SB)
A, B = SK(BK + 'GameData_Skill.bin'), SK(SB)
print('Skill.bin vs backup:', [(k, B.F[j][0], A.get(k, j), B.get(k, j)) for k in B.rows if k for j in range(len(B.F)) if A.get(k, j) != B.get(k, j)])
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
sys.path.insert(0, '/home/claude/exefs'); sys.path.insert(0, '/home/claude/p1rec'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def mc(t):   # llvm-mc encodes every plain instruction
    o = subprocess.run(['llvm-mc', '-triple=aarch64', '-show-encoding'], input=t, capture_output=True, text=True).stdout
    h = re.search(r'encoding: \[([^\]]+)\]', o); assert h, (t, o)
    return int.from_bytes(bytes(int(x, 16) for x in h.group(1).split(',')), 'little')
gapasm.asm = mc
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
H1, H2 = 0x763eac, 0x763f04
MENU = [0xa27284, 0xa27338, 0xa274ac, 0x1a2af1c, 0x1a2bf0c, 0x1a2bf28, 0x1a2f5d4]; TAIL = 0x1a2ecec
ARTS = [0x15f1f7c, 0x1a30140, 0x1a30ea0, 0x1a31e68]
chk(H1 - 4, 'mov x0, x21'); chk(H1, 'bl #0x7484f0'); chk(H1 + 4, 'tbz w0, #0, #0x763ef4'); chk(H2, 'bl #0x74a500'); chk(H2 + 4, 'tbz w0, #0, #0x763fe8')
for a in MENU: chk(a, 'bl #0x7497e0')
for a in ARTS: chk(a, 'bl #0x749bc0')
chk(TAIL, 'b #0x7497e0')
for h in [H1, H2, TAIL] + MENU + ARTS: assert cover(h) is None, hex(h)
G = fwsw.make_gaps2(gapasm)(0xe00000, 0xeff000)
def hide(L, fn):
    return [('L', L), 'ldr x9,[x0,#0x3180]', 'ubfx x10,x9,#40,#1', 'cbz w10,{%sgo}' % L, 'ubfx x10,x9,#14,#1', 'cbz w10,{%sgo}' % L,
            'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'and x9,x9,#0xffffffffffffbfff', 'str x9,[x0,#0x3180]',
            'bl @%#x' % fn, 'ldr x9,[sp,#0x10]', 'ldr x10,[x9,#0x3180]', 'orr x10,x10,#0x4000', 'str x10,[x9,#0x3180]',
            'ldp x29,x30,[sp],#0x20', 'ret', ('L', L + 'go'), 'b @%#x' % fn]
items = [('L', 'S1'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x19,[sp,#0x10]', 'mov x19,x0', 'bl @0x7484f0', 'cbz w0,{no}',
         'ldr x9,[x19,#0x3180]', 'ubfx x10,x9,#40,#1', 'cbz w10,{first}', 'and x9,x9,#0xffffffffffffbfff', 'str x9,[x19,#0x3180]', 'b {yes}',
         ('L', 'first'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'ldrb w9,[x8,#0x18]', 'add x9,x8,x9', 'ldrb w9,[x9,#0x10]', 'cmp w9,#1', 'b.ne {yes}',
         'ldrb w9,[x8,#0x17]', 'ubfx w9,w9,#6,#1', 'cbnz w9,{yes}',
         'add x0,x19,#8', 'ldrb w8,[x0]', 'cbz w8,{yes}', 'bl @0x6ec380', 'cbz x0,{yes}',
         'adrp x11,0x2209000', 'ldr x11,[x11,#0x9f0]', 'ldr x11,[x11,#0x40]', 'ldr x8,[x0,#0x6f0]', 'ldr x9,[x0,#0x6f8]',
         ('L', 'lp'), 'cmp x8,x9', 'b.hs {yes}', 'ldr w12,[x8],#4', 'and x12,x12,#0xfff', 'ldr x13,[x11,x12,lsl #3]', 'cbz x13,{lp}',
         'ldrb w13,[x13,#0x27a]', 'cmp w13,#0xeb', 'b.ne {lp}',
         'mov x0,x19', 'bl @0x74a500', 'cbz w0,{yes}',
         'ldr x9,[x19,#0x3180]', 'orr x9,x9,#0x30000000000', 'str x9,[x19,#0x3180]',
         ('L', 'no'), 'mov w0,#0', 'b {out}', ('L', 'yes'), 'mov w0,#1', ('L', 'out'), 'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret',
         ('L', 'S2'), 'ldr x9,[x0,#0x3180]', 'ubfx x10,x9,#41,#1', 'cbz w10,{s2b}', 'and x9,x9,#0xfffffdffffffffff', 'str x9,[x0,#0x3180]', 'mov w0,#1', 'ret',
         ('L', 's2b'), 'ubfx x10,x9,#40,#1', 'cbz w10,{s2c}', 'mov w0,#0', 'ret', ('L', 's2c'), 'b @0x74a500'] + hide('S3', 0x7497e0) + hide('S4', 0x749bc0)
L, code = G.assemble(items)
code[H1] = b(H1, L['S1'], True); code[H2] = b(H2, L['S2'], True); code[TAIL] = b(TAIL, L['S3'], False)
for a in MENU: code[a] = b(a, L['S3'], True)
for a in ARTS: code[a] = b(a, L['S4'], True)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(L[k]) for k in ('S1', 'S2', 'S3', 'S4')}, 'words', len(new))
for a in sorted(code):
    i = next(md.disasm(struct.pack('<I', code[a]), a)); print('  %08x %s %s' % (a, i.mnemonic, i.op_str))
