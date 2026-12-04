"""Perch voices, always on (owner 2026-12-04: "both": the option folder 'Perch Voices' goes into the base IPS, and the
units that have none of the fallback clips get some).
Same routine as perch_voice.py (the former option folder, its docstring has the trace): the perch plays the cue
V_PTV_<voice>_Bird for the visiting unit (0x14C67F0; the name is built at 0x14C6820 with the formatter 0x7ABDE0 and
dropped when the sound data has no such cue, checked with 0xA488E0). The call at 0x14C6820 goes to a routine that builds
the _Bird name; if that cue does not exist, it tries the unit's numbered clips V_PTV_<voice>_NN in the order FALLBACK and
hands back the first that exists, else the _Bird name (the game's code then drops it as before). The game's code after
the call is unchanged and picks the expression from the played clip's number (FacilityScene 施設_PTV表情).
FALLBACK: 16, 17, 08, 07 as before, then 11, 12, 13, 20 (checked in the update's voice cue lists, data_sound_V_System_*:
Ganshin Gan0 has only 20 / 30, Rechnel Lec0 12, Hyoushi Hyo0 12 / 13 / 26 / 36, Dayan Day0 11 / 12 / 13 / 30; every other
added perch unit has 16). Units with a _Bird cue are unchanged.
Base IPS, in place; records in p1rec/bak_perchvoice/written.json (first-run IPS backup base.ips). Removes the folder
'Perch Voices' (its IPS is kept as p1rec/bak_perchvoice/option_folder.ips)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_perchvoice/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
OPT = R + 'Perch Voices/'
if os.path.isdir(OPT):
    shutil.copy(OPT + 'exefs/%s.ips' % bid, BK + 'option_folder.ips'); shutil.rmtree(OPT)
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)   # own old records out before the gap search (used() reads every IPS in the tree)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
SITE = 0x14c6820
chk(0x14c6814, 'ldr x1, [x0, #0x20]'); chk(0x14c6818, 'adrp x0, #0x1adb000'); chk(0x14c681c, 'add x0, x0, #0x8c3'); chk(SITE, 'bl #0x7abde0')
chk(0x14c6824, 'adrp x8, #0x216b000'); chk(0x14c6828, 'mov x20, x0'); chk(0x14c682c, 'ldr x8, [x8, #0x4a8]'); chk(0x14c6830, 'ldr x0, [x8]')
chk(0x14c6838, 'mov x1, x20'); chk(0x14c683c, 'bl #0xa488e0'); chk(0x14c6840, 'tbz w0, #0, #0x14c6870')
assert bytes(mem[0x1adb8c3:0x1adb8c3 + 14]) == b'V_PTV_%s_Bird\0' and bytes(mem[0x1af1c69:0x1af1c69 + 14]) == b'V_PTV_%s_%02d\0'
chk(0x1621c68, 'adrp x0, #0x1b1c000'); chk(0x1621c70, 'mov w2, w20'); chk(0x1621c74, 'bl #0x7abde0')   # same formatter with (fmt, string, number)
assert cover(SITE) is None, 'site already patched in the base IPS'
FALLBACK = (16, 17, 8, 7, 11, 12, 13, 20)
PACK = sum(n << (8 * k) for k, n in enumerate(FALLBACK)); assert all(0 < n < 100 for n in FALLBACK) and len(FALLBACK) <= 8
EXISTS = ['adrp x8,0x216b000', 'ldr x8,[x8,#0x4a8]', 'ldr x0,[x8]', 'cbz x0,{out}', 'mov x1,x20', 'bl @0xa488e0', 'and w0,w0,#1', 'cbnz w0,{out}']
# loop form (the unrolled form needed ~23 gaps; cbz / cbnz reach only +-1 MB and few gaps are left): x21 holds the clip
# numbers one per byte, lowest first; a zero byte ends the list.
items = ['stp x29,x30,[sp,#-0x30]!', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]', 'mov x29,sp', 'mov x19,x1',
         'bl @0x7abde0', 'mov x20,x0'] + EXISTS
items += ['movz x21,#%#x' % (PACK & 0xffff)] + ['movk x21,#%#x,lsl #%d' % ((PACK >> s) & 0xffff, s) for s in (16, 32, 48)]
items += [('L', 'loop'), 'and w2,w21,#0xff', 'cbz w2,{fail}', 'lsr x21,x21,#8',
          'adrp x0,0x1af1000', 'add x0,x0,#0xc69', 'mov x1,x19', 'bl @0x7abde0', 'mov x20,x0'] + EXISTS + ['b {loop}']
items += [('L', 'fail'), 'adrp x0,0x1adb000', 'add x0,x0,#0x8c3', 'mov x1,x19', 'bl @0x7abde0', 'mov x20,x0',
          ('L', 'out'), 'mov x0,x20', 'ldr x21,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
WIN = (0x1790000, 0x1870000)   # a window with enough free gaps that all lie within cbz / cbnz reach of each other
G = Gaps(*WIN)
# keep clear of the removed option folder's words: a player who leaves the old folder installed would otherwise load two
# patches writing different words at the same addresses
OLDW = set()
_d = open(BK + 'option_folder.ips', 'rb').read(); _p = 5
while _d[_p:_p + 4] != b'EEOF':
    _a, _n = struct.unpack_from('>IH', _d, _p); _p += 6; OLDW |= set(range(_a - 0x100, _a - 0x100 + _n)); _p += _n
G.G = [g for g in G.G if not any((g + k) in OLDW for k in range(28))]
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, True)
i = next(md.disasm(struct.pack('<I', code[SITE]), SITE)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
# readback: every word of the routine disassembles; the fallback numbers appear in order
m = bytearray(mem)
for a, x in code.items(): struct.pack_into('<I', m, a, x)
order = {g: k for k, g in enumerate(G.G[n0:G.i])}
gap_of = lambda a: max(g for g in order if g <= a)
words = sorted((a for a in code if a != SITE), key=lambda a: (order[gap_of(a)], a))
dis = [next(md.disasm(struct.pack('<I', code[a]), a), None) for a in words]
assert all(dis), 'undecodable word'
txt = [t.mnemonic + ' ' + t.op_str for t in dis]
assert sum(1 for t in txt if t.startswith('bl #0x7abde0')) == 3 and sum(1 for t in txt if t.startswith('bl #0xa488e0')) == 2, txt
k = [i for i, t in enumerate(txt) if t.startswith('mov x21') or t.startswith('movk x21')]
val = 0
for i in k:
    t = dis[i]; imm = int(t.op_str.split('#')[1].split(',')[0], 0); sh = int(t.op_str.split('lsl #')[1]) if 'lsl' in t.op_str else 0
    val = (val & ~(0xffff << sh)) | (imm << sh) if t.mnemonic == 'movk' else imm << sh
seen = [(val >> (8 * j)) & 0xff for j in range(8)]
assert [x for x in seen if x] == list(FALLBACK), seen
print('perch voices in base IPS: routine', hex(START), 'words', len(new), 'fallback', FALLBACK, 'option folder removed' if not os.path.isdir(OPT) else '')
