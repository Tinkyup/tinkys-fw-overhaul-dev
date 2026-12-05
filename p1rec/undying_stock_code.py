"""Undying no longer wastes HP pips (owner 2026-12-05: "can you code patch it for these undying enemies?" - bosses with
Undying (SID_不死身) plus an HP pip, e.g. the Dietrich ch. 2 sea monster SC12_01 with Elite Enemies' +1 pip, ended the map at
the first lethal hit).
Traced (game code):
  * Pips: unit +0x1F0 = HP pips left, +0x1F1 = pips at most (u8). The pip revive is mode 1 of the dying sequence 0x7723E0
    (0x772464: pips == 0 -> no revive; 0x772624..0x77266C: pips - 1, then 'Bmap_HPStock_Heal_Hit').
  * Undying: SID_不死身 has no effect type; its skill index is cached at [[0x216B370] + 0x144] (written at 0x7CC08C as
    0x22198E4), tested with the skill-set bit test 0x8534F0(unit + 0x6D0, &index). The game's 'dead' tests (e.g. 0x73D10C,
    0x772EC4) all read: HP (+0x1EC) == 0 AND pips == 0 AND not Undying, so a unit with pips left is not dead.
  * The dying sequence's mode is chosen in four builders, identical blocks: 0x76D760 / 0x76D9A0 / 0x76DCC0 / 0x76DF70
    (block at +0xEC .. +0x148, e.g. 0x76DA8C .. 0x76DAE8):  Undying -> mode 3 (stays on the map at 0 HP); else pips > 0 ->
    mode 1 (pip revive); else skill [[0x216B370] + 0x148] -> mode 2; else 0 (dies). Undying came BEFORE the pips, so a
    unit with both never used a pip: it stayed at 0 HP, and maps that clear on 'boss at 0 HP' ended at the first break.
Patch (always on, in place, no stub; Mods/exefs IPS): each block rewritten in its own 24 words with the order pips -> Undying
-> skill 0x148 -> 0. With no pips left everything is as in the base game (Undying -> mode 3). Same registers and calls as
the game's block (x20 unit, x21 sequence, x22 cached-index table; 0x8534F0 keeps the original arguments), result stored
by one 'strb w8,[x21,#0xA0]' at the block's last word, which falls through to the original next instruction.
Records in bak_undyingstock/written.json; re-runs drop them first (idempotent). The block words must be untouched by any
other record (asserted). Order: independent of the other code scripts (no record overlaps), but scripts that rebuild the
IPS from an older backup (see CHANGES) drop it: run this after them."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_undyingstock/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
if os.path.exists(WR):
    for a in json.load(open(WR)): recs.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + rs[a]
    open(P, 'wb').write(bytes(o + b'EEOF'))
wr(recs)
def covered(addr):
    o = addr + 0x100
    return any(a <= o < a + len(v) for a, v in recs.items())
def dis(a, wd): i = next(md.disasm(struct.pack('<I', wd), a)); return '%s %s' % (i.mnemonic, i.op_str)
def tbnz(a, d, bit, rt): return 0x37000000 | ((bit & 0x1f) << 19) | ((((d - a) >> 2) & 0x3fff) << 5) | rt
BUILDERS = [0x76D760, 0x76D9A0, 0x76DCC0, 0x76DF70]
def orig_block(s):
    """the game's 24-word block at s, as text, checked word by word"""
    e = s + 23 * 4; nxt = e + 4
    want = ['ldr w8, [x22, #0x144]', 'and w8, w8, #0xfff', 'str w8, [sp, #8]', 'bl #0x8534f0', 'tbz w0, #0, #%#x' % (s + 0x20),
            'mov w8, #3', 'strb w8, [x21, #0xa0]', 'b #%#x' % nxt, 'ldrb w8, [x20, #0x1f0]', 'cbz w8, #%#x' % (s + 0x34),
            'mov w8, #1', 'strb w8, [x21, #0xa0]', 'b #%#x' % nxt, 'ldr w8, [x22, #0x148]', 'add x0, x20, #0x6d0',
            'sub x1, x29, #4', 'and w8, w8, #0xfff', 'stur w8, [x29, #-4]', 'bl #0x8534f0', 'tbz w0, #0, #%#x' % e,
            'mov w8, #2', 'strb w8, [x21, #0xa0]', 'b #%#x' % nxt, 'strb wzr, [x21, #0xa0]']
    got = [dis(s + 4 * k, struct.unpack_from('<I', mem, s + 4 * k)[0]) for k in range(24)]
    assert got == want, (hex(s), [(hex(s + 4 * k), g, w) for k, (g, w) in enumerate(zip(got, want)) if g != w])
    # the two words before set x0 / x1 for the first test; after: the sequence goes on with 'mov x0,x21'
    assert dis(s - 0x10, struct.unpack_from('<I', mem, s - 0x10)[0]) == 'add x0, x20, #0x6d0'
    assert dis(s - 8, struct.unpack_from('<I', mem, s - 8)[0]) == 'add x1, sp, #8'
    assert dis(s - 4, struct.unpack_from('<I', mem, s - 4)[0]) == 'ldr x22, [x22, #0x370]'
    assert dis(nxt, struct.unpack_from('<I', mem, nxt)[0]) == 'mov x0, x21'
    return e
code = {}
for f in BUILDERS:
    s = f + 0xEC; e = orig_block(s)
    for k in range(24): assert not covered(s + 4 * k), ('already patched', hex(s + 4 * k))
    STORE = e                                   # last word: strb w8,[x21,#0xa0] -> falls through to 'mov x0,x21'
    A = lambda k: s + 4 * k
    w = {}
    w[0] = asm('ldrb w8,[x20,#0x1f0]')          # pips left?
    w[1] = cbz(A(1), A(4), 8, False)            # none -> Undying test
    w[2] = asm('mov w8,#1')                     # mode 1: pip revive
    w[3] = b(A(3), STORE, False)
    w[4] = asm('ldr w8,[x22,#0x144]')           # Undying (the game's own test, same arguments)
    w[5] = asm('and w8,w8,#0xfff')
    w[6] = asm('str w8,[sp,#8]')
    w[7] = asm('add x0,x20,#0x6d0')
    w[8] = asm('add x1,sp,#8')
    w[9] = b(A(9), 0x8534F0, True)
    w[10] = asm('mov w8,#3')                    # mode 3: stays at 0 HP
    w[11] = tbnz(A(11), STORE, 0, 0)
    w[12] = asm('ldr w8,[x22,#0x148]')          # the game's third test, unchanged
    w[13] = asm('add x0,x20,#0x6d0')
    w[14] = asm('sub x1,x29,#4')
    w[15] = asm('and w8,w8,#0xfff')
    w[16] = asm('stur w8,[x29,#-4]')
    w[17] = b(A(17), 0x8534F0, True)
    w[18] = asm('ubfiz w8,w0,#1,#1')            # 2 if it has it, else 0
    for k in range(19, 23): w[k] = asm('nop')
    w[23] = asm('strb w8,[x21,#0xa0]')
    assert A(23) == STORE
    for k, wd in w.items(): code[A(k)] = wd
U = used()
for a in code:
    assert not any((a + k) in U for k in range(4)), ('used by another patch folder', hex(a))
new = {}
for a, wd in code.items(): new[a + 0x100] = struct.pack('<I', wd)
recs.update(new); wr(recs); json.dump(sorted(new), open(WR, 'w'))
# verify in the patched image
m2 = bytearray(mem)
for a, v in recs.items(): m2[a - 0x100:a - 0x100 + len(v)] = v
for f in BUILDERS:
    s = f + 0xEC
    txt = [dis(s + 4 * k, struct.unpack_from('<I', m2, s + 4 * k)[0]) for k in range(25)]
    assert txt[1] == 'cbz w8, #%#x' % (s + 16) and txt[3] == 'b #%#x' % (s + 92) and txt[11] == 'tbnz w0, #0, #%#x' % (s + 92), txt
    assert txt[9] == txt[17] == 'bl #0x8534f0' and txt[18] == 'ubfiz w8, w0, #1, #1' and txt[23] == 'strb w8, [x21, #0xa0]'
    assert txt[24] == 'mov x0, x21'
print('undying stock: builders', [hex(f) for f in BUILDERS], '| records', len(new))
f = BUILDERS[1]; s = f + 0xEC
for k in range(25): print('  %08x %s' % (s + 4 * k, dis(s + 4 * k, struct.unpack_from('<I', m2, s + 4 * k)[0])))
