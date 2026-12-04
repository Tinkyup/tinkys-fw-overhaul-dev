"""Owner 2026-12-04: without the 'Enemy Levels Whole Army' folder, a new route (no carry-over, no NG+) has Lv 43 enemies
with a Lv 1 army; "the game is counting Eshmel from prologue as in the army".
Game code (checked): the enemy-level base (top-10 average of your units' levels, stored at game state +0x44) is built by
0x122F8E0. The game runs it when the Part changes (0x7186AC, chapter-change path; the folder also runs it every chapter).
Entering Part 1 from the prologue, the prologue's Eshmel (PID_イシュマール, Person roster number +0x30 = 39, the only person
with 39) is still counted, and the base is kept for the whole Part.
The real Eshmel is deployed only in the prologue (SC00_04-06) and in Part 3 (his route); Part 2's SC30_06 uses a separate
person (PID_SC30_06_イシュマール). The mod also makes him recruitable in Part 1 (Dagsion): that Eshmel must keep counting.
The prologue's Eshmel is a guest there (the folder's guest test had to exclude him, CHANGES 2026-11-25), while a
recruited unit is not (PID_イシュマール has no SID_ゲスト in its 強制スキル; the guest skill comes from map / script at
runtime). So only a guest Eshmel is left out, and only in Parts 1-2.
Guest test: the loop's own result from 0x8534F0 (unit +0x6D0, skill [x25] & 0xFFF) at 0x122F984 is still in w0 at
0x122F9B0 on both paths that reach it (0x122F98C-0x122F9AC and the folder's 0x122F988 code do not write w0).
Patch (base IPS): the level read 0x122F9B0 (already 'b' to the NG+ power-score stub of power_code.py) -> b ES:
  unit x20, person [x20+0x188]; if the unit is a guest (w0 bit 0) and its person roster byte +0x30 == 39 and game state ([0x220AB10]) Part (+0x3C) is 1 or 2 ->
  0x122FA8C (the loop's next-unit path, the same target the game's own guest skip uses); else -> the previous target of
  0x122F9B0 (asserted to be the power-score stub 0xEA1168), unchanged. x8 / x9 are free at 0x122F9B0 (both written before
  use on both paths). With the folder on, its guest checks run before this point; both together just skip Eshmel.
Base IPS, in place; records p1rec/bak_eshlevel/written.json; the word it replaced at 0x122F9B0 kept in
p1rec/bak_eshlevel/replaced.json and put back on a re-run before rebuilding. Run after power_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_eshlevel/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR, RP = BK + 'written.json', BK + 'replaced.json'
SITE, SKIP, POWER = 0x122f9b0, 0x122fa8c, 0xea1168
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
if os.path.exists(RP):
    for a, h in json.load(open(RP)).items(): RECS[int(a)] = bytearray(bytes.fromhex(h))
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
# game code around the site
chk(0x122f984, 'bl #0x8534f0'); chk(0x122f988, 'tbz w0, #0, #0x122f9b0'); chk(0x122f9ac, 'b.ne #0x122fa8c')
chk(SITE, 'ldrb w23, [x20, #0x1f2]'); chk(0x122f9b4, 'ldp x24, x8, [sp, #0x18]'); chk(SKIP, 'cbz x28, #0x122faf0')
chk(0x122fa90, 'ldr x8, [x28, #0x1b0]'); chk(0x122fa9c, 'ldr x9, [x28, #0x1b8]')
# the current word at the site must be power_code's branch
k = cover(SITE); assert k == SITE + 0x100 and len(RECS[k]) == 4, ('site record', k)
prev = RECS[k]; i = next(md.disasm(bytes(prev), SITE)); assert i.mnemonic == 'b' and int(i.op_str[1:], 16) == POWER, (i.mnemonic, i.op_str)
json.dump({str(k): bytes(prev).hex()}, open(RP, 'w'))
RECS.pop(k)
items = ['and w9,w0,#1', 'cbz w9,{go}', 'ldr x8,[x20,#0x188]', 'cbz x8,{go}', 'ldrb w9,[x8,#0x30]', 'cmp w9,#0x27', 'b.ne {go}',
         'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{go}', 'ldr w9,[x8,#0x3c]', 'sub w9,w9,#1', 'cmp w9,#1', 'b.ls {skip}',
         ('L', 'go'), 'b @%#x' % POWER, ('L', 'skip'), 'b @%#x' % SKIP]
WIN = (0x1790000, 0x1870000)
G = Gaps(*WIN)
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + q) in U for a in code if a != SITE for q in range(4)), 'overlap'
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
for a in sorted(code): print(hex(a), *(lambda t: (t.mnemonic, t.op_str))(next(md.disasm(bytes(m[a:a + 4]), a))))
print('Eshmel left out of the enemy-level average in Parts 1-2: stub', hex(START), 'words', len(new))
