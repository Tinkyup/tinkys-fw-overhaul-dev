"""Owner 2026-12-08, Smyrnos's Channels: "can it calculate damage at combined str and mag? and split the damage output itself to be half physical half magical" / "B".
- Attacks that count as physical: Atk = (Str + Mag) / 2 + Mt + bonuses, damage = Atk - (Def + Res) / 2 (both rounded down).
- Attacks that count as magical (Thoron Gauntlet, ..): as before, with Atk+1 per 5 Mag: the 20 SID_[e]FW_ThunderFist_mag* rows keep 魔攻, 物攻 is now 0.
Code (main.mem): 0x6E0410(unit, magical, Mt, Mt factor, bonuses) makes every Atk. Its callers set bit 1 of w4 when the weapon is one of the Channels (item numbers
417, 468-470, the game's own rows): E = equipped weapon (unit+0x7A0), B = the battle side's weapon (+0x2C, else slot +0x28), P / Q = an item pointer. 0x6E04AC: with
that bit, Str -> average with Mag. 0x79F934 (Atk - defence in 0x79F290, x19 attacker's side, x23 target): physical attack (0x7A3FA0) on Def (0x7A4280) with the
Channels -> runs the game's defence block again for Res (first value kept in the upper half of x24) and subtracts the average. Not for gambits (skill kind 5); Blaze Arts have their own weapon.
Effects that change the foe's defence for one attack use the physical side (0x7A3020), so here they count half.
Text: weapon and art help, EN / CN. Base IPS in place, records bak_channels/written.json. Run any time after the other code scripts (after smyrnos_text.py). No skill masks."""
import os, sys, json, struct, shutil, subprocess
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_channels/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
import zstandard, msbtx
RF = R + 'Mods/romfs/'
def data_text():
    I = SK(RF + 'GameData/Item.bin'); n = {k: struct.unpack_from('<H', I.K.data, I.o(k) + 0x10)[0] for k in I.rows if k and 'スミルノスの雷甲' in k}
    assert sorted(n.values()) == [417, 468, 469, 470], n
    S = SK(RF + 'GameData/Skill.bin'); f = [k for k in S.rows if k and k.startswith('SID_[e]FW_ThunderFist_mag')]; assert len(f) == 20 and S.F[57][0] == '物攻' and all(S.get(k, 58) == 1 for k in f)
    for k in f:
        if S.get(k, 57): S.num(k, 57, 0)
    S.save(RF + 'GameData/Skill.bin')
    TX = (('Item', 'MIID_H_SmirnosGautlet1', 'Allows use of the Thoron Gauntlet combat art.\nAttacks use the average of Str and Mag. Half of the\ndamage is physical, half is magical.',
           '可使用战技“雷甲托隆”。\n以力量与魔力的平均值攻击。\n伤害一半为物理，一半为魔法。'),
          ('Skill', 'MSID_H_GauntletTron', 'Treated as a magical attack.\nGrants Atk+1 for every 5 Mag. (Max +20)', '视为魔法攻击。\n魔力每5点，攻击+1。（最多+20）'))
    for fn, l, en, cn in TX:
        for lang, v, w in (('USen', en, 55), ('CNzh', cn, 24)):
            p = RF + 'Msg/%s/%s.msbt.zst' % (lang, fn); M, _ = msbtx.load(p); q = v.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= w
            if M.texts[M.labels[l]] != (v + '\0').encode(): M.texts[M.labels[l]] = (v + '\0').encode(); open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
for f in ('GameData/Skill.bin', 'Msg/USen/Item.msbt.zst', 'Msg/CNzh/Item.msbt.zst', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(RF + f, BK + f.replace('/', '_'))
data_text()
EQ = (0x6e0330, 0x17c9520, 0x17c9594, 0x17d7dec, 0x18d8530); HB, HP, HQ, HA, HD = 0x79ef7c, 0x713088, 0x6e03f8, 0x6e04ac, 0x79f934
for h in EQ: chk(h, ('b' if h in (0x6e0330, 0x18d8530) else 'bl') + ' #0x6e0410')
chk(HB, 'bl #0x6e0410'); chk(0x79ef80, 'mov w1, #1'); chk(0x79ef5c, 'mov x0, x20'); chk(HP, 'bl #0x6e0410'); chk(0x713078, 'ldrb w9, [x20, #3]'); chk(HQ, 'mov w1, w8'); chk(0x6e0344, 'ldrh w8, [x1]')
chk(HA, 'ldrsh w9, [x19, #0x272]'); chk(0x6e0428, 'mov w20, w4'); chk(HD, 'sub w24, w24, w8'); chk(HD + 4, 'ldaprb w8, [x21]'); chk(0x79f5f8, 'tbz w0, #0, #0x79f630'); chk(0x79f5e4, 'mov x0, x19')
for h in EQ + (HB, HP, HQ, HA, HD): assert cover(h) is None, hex(h)
def IS(no): return ['cmp w11,#417', 'b.eq {%s}' % (no + 'y'), 'sub w12,w11,#468', 'cmp w12,#3', 'b.hs {%s}' % no, ('L', no + 'y')]
def SIDE(x, l): return ['ldrh w11,[%s,#0x2c]' % x, 'cbnz w11,{%s}' % l, 'ldr w11,[%s,#0x28]' % x, 'tst w11,#0x80000000', 'b.ne {%sn}' % l, 'ldr x12,[%s,#0x18]' % x, 'cbz x12,{%sn}' % l,
                        'add x12,x12,x11,lsl #3', 'ldrh w11,[x12,#0x33c]', 'b {%s}' % l, ('L', l + 'n'), 'mov w11,#0', ('L', l)]
items = [('L', 'E'), 'ldrh w11,[x0,#0x7a0]', 'b {T}', ('L', 'P'), 'ldrh w11,[x20]', 'b {T}',
         ('L', 'B')] + SIDE('x20', 'Bs') + [('L', 'T')] + IS('To') + ['orr w4,w4,#2', ('L', 'To'), 'b @0x6e0410',
         ('L', 'Q'), 'ldrh w11,[x1]', 'mov w1,w8'] + IS('Qo') + ['orr w4,w4,#2', ('L', 'Qo'), 'b @%#x' % (HQ + 4),
         ('L', 'A'), 'and w9,w20,#2', 'cbz w9,{Ao}', 'sub sp,sp,#0x20', 'str w0,[sp]', 'mov w8,#2', 'strb w8,[sp,#8]', 'add x1,sp,#8', 'and w2,w20,#1', 'mov x0,x19', 'bl @0x6dec50',
         'ldr w8,[sp]', 'add sp,sp,#0x20', 'add w0,w0,w8', 'asr w0,w0,#1', ('L', 'Ao'), 'ldrsh w9,[x19,#0x272]', 'b @%#x' % (HA + 4),
         ('L', 'D'), 'lsr x9,x24,#32', 'cbnz x9,{D2}', 'and w9,w0,#1', 'cbnz w9,{Do}', 'ldr x9,[x19,#0x38]', 'cbz x9,{Dk}', 'ldrb w9,[x9,#0x68]', 'cmp w9,#5', 'b.eq {Do}', ('L', 'Dk')] + SIDE('x19', 'Ds') + IS('Do') + [
         'sub sp,sp,#0x20', 'str w8,[sp]', 'mov x0,x19', 'bl @0x7a3fa0', 'ldr w8,[sp]', 'add sp,sp,#0x20', 'and w9,w0,#1', 'cbnz w9,{Do}',
         'and w9,w8,#0xffff', 'orr w9,w9,#0x10000', 'mov w24,w24', 'orr x24,x24,x9,lsl #32', 'mov w0,#1', 'mov w8,#1', 'b @0x79f5f8',
         ('L', 'D2'), 'sxth w9,w9', 'add w8,w8,w9', 'asr w8,w8,#1', ('L', 'Do'), 'sub w24,w24,w8', 'b @%#x' % (HD + 4)]
G = fwsw.make_gaps2(gapasm)(0xf00000, 0xfff000)
L, code = G.assemble(items)
for h in EQ: code[h] = b(h, L['E'], h not in (0x6e0330, 0x18d8530))
code[HB] = b(HB, L['B'], True); code[HP] = b(HP, L['P'], True); code[HQ] = b(HQ, L['Q'], False); code[HA] = b(HA, L['A'], False); code[HD] = b(HD, L['D'], False)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
inv = {}
for k, a in L.items(): inv.setdefault(a, []).append(k)
a = L['E']; n = 0   # read back in order, following the chain branches
seen = set()
for a in sorted(code, key=lambda a: a):
    i = next(md.disasm(bytes(m[a:a + 4]), a)); print('%-10s %x %s %s' % (','.join(inv.get(a, [])), a, i.mnemonic, i.op_str))
print('words', len(new))
