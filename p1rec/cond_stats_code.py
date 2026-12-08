"""Owner 2026-12-08: "1. make the condition work" (Myson's Last Word: HP <= 50% -> Lck x1.5) and "2. yes" (Smyrnos's Channels: Atk+1 per 5 Mag).
The permanent bonuses of a unit (timing-2 skills) are cached by 0x6C89A0 and tested with 0x849E00 only: 引数１ / 比較 / 引数２ were ignored, so both always ran.
- Channels: 0x902EAC (the sum of the timing-2 Atk / Hit / Avo.. cells; only caller 0x6C948C, skill set = unit+0x6D0) calls 0x84A160(skill, unit), the game's own
  version with the conditions (same tests first). The stats cache +0x2CC is finished by then, so "Mag" is the unit's full Mag. The only timing-2 rows with a
  condition and such cells are the 20 SID_[e]FW_ThunderFist_mag* rows.
- Last Word: HP changes without a refresh, so it is tested on every read instead: 0x6DF050 (stat getter with bonuses, x21 unit, w19 stat, s0 = its multiplier):
  stat 5 (Lck) of a person with +0x22E = 2 and 2 x HP (+0x1EC) <= max HP -> multiplier x1.5. Data: last_word_data() sets PID_ミュソン field 96 = 2 (enemy_named.py
  keeps it) and the row SID_[e]FW_Myson_lastword to Lck x1.0.
Base IPS in place, records bak_condstat/written.json. Run any time after the other code scripts. No skill masks."""
import os, sys, json, struct, shutil, subprocess
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_condstat/'; os.makedirs(BK, exist_ok=True)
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
def last_word_data():
    for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
    from sk import SK
    G = R + 'Mods/romfs/GameData/'; S = SK(G + 'Skill.bin'); P = SK(G + 'Person.bin'); k = 'SID_[e]FW_Myson_lastword'; o = S.o(k) + S.F[91][3]; v = struct.unpack_from('<f', S.K.data, o)[0]
    assert S.F[91][0] == '幸運' and v in (1.0, 1.5) and [q for q in P.rows if q and k in (P.get(q, 13) or [])] == ['PID_ミュソン'] and P.F[96][3] == 0x22e
    if v != 1: struct.pack_into('<f', S.K.data, o, 1.0); S.save(G + 'Skill.bin')
    if P.get('PID_ミュソン', 96) != 2: P.num('PID_ミュソン', 96, 2); P.save(G + 'Person.bin')
    assert {q for q in SK(G + 'Person.bin').rows if q and P.get(q, 96) == 2} == {'PID_ミュソン'}
last_word_data()
HC, HL = 0x902eac, 0x6df050
chk(HC, 'bl #0x849e00'); chk(0x902ea4, 'ldp x20, x1, [x0, #8]'); chk(0x6c9488, 'add x1, x19, #0x6d0'); chk(0x6c948c, 'bl #0x902300'); chk(0x84a240, 'add x1, x19, #0x6d0')
chk(HL, 'ldr s0, [x24, #4]'); chk(HL + 4, 'fmov s1, #1.00000000'); chk(0x6defec, 'mov x21, x0'); chk(0x6def40, 'stp x29, x30, [sp, #0x10]'); chk(0x6df05c, 'mov x0, x21'); chk(0x6df060, 'mov x1, x22')
for h in (HC, HL): assert cover(h) is None, hex(h)
items = [('L', 'C'), 'sub x1,x1,#0x6d0', 'b @0x84a160',
         ('L', 'W'), 'ldr s0,[x24,#4]', 'cmp w19,#5', 'b.ne {Wb}', 'ldr x9,[x21,#0x188]', 'ldrh w9,[x9,#0x22e]', 'cmp w9,#2', 'b.ne {Wb}',
         'sub sp,sp,#0x20', 'str w8,[sp]', 'str s0,[sp,#4]', 'strb wzr,[sp,#8]', 'mov x0,x21', 'add x1,sp,#8', 'mov w2,#1', 'bl @0x6dec50',
         'ldrsh w9,[x21,#0x1ec]', 'ldr w8,[sp]', 'ldr s0,[sp,#4]', 'add sp,sp,#0x20', 'cmp w0,w9,lsl #1', 'b.lt {Wb}', 'fmov s1,#1.5', 'fmul s0,s0,s1',
         ('L', 'Wb'), 'b @%#x' % (HL + 4)]
G = fwsw.make_gaps2(gapasm)(0xf00000, 0xfff000)
L, code = G.assemble(items)
code[HC] = b(HC, L['C'], True); code[HL] = b(HL, L['W'], False)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
for s_ in (HC, HL):   # read back, following the plain branches
    a = s_; n = 0; print(hex(s_))
    while n < 45:
        i = next(md.disasm(bytes(m[a:a + 4]), a)); print('   %x %s %s' % (a, i.mnemonic, i.op_str)); n += 1
        if a != s_ and i.mnemonic == 'b' and int(i.op_str[1:], 16) not in code: break
        a = int(i.op_str[1:], 16) if i.mnemonic == 'b' or a == s_ else a + 4
print('words', len(new))
