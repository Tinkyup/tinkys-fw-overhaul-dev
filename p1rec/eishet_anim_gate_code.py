"""Owner 2026-12-03 (chose option 1 of CHANGES "Eishet riding pose"): Eishet stands inside the mount when riding. AssetTable
row 2223 ([AID_イシエト] / [AID_イシエト, AID_イリアナ]) carries her whole look AND her on-foot battle set AB_103FA_W#, and
no row may be added. Code gate, no data change: when the resolver applies a row whose アニメ list is exactly
[AB_103FA_W#], the animation list is skipped unless the look keys pass the game's lord-row test
SID_歩兵 && !重装移動 && !資格試験 (the test of the vanilla lord rows; mount_gate_fix.py adds デフォルト衣装 too, but row
2223 never had it, so it is left out as the owner's option said).

Traced in code (vanilla main.mem):
- 0x7F1AC0(result x0, row x1, &variant x2) applies one row: x26 = row (file layout, in place), x22 = [row+0x18] = the
  row's parsed struct. 0x7F21A4 'ldrb w8,[x22,#0x14b]' / 0x7F21A8 'str x22,[sp,#8]' / 'cmp w8,#1' / 0x7F21B0
  'b.ne 0x7F2354' guards the アニメ part: 0x7F21B4-0x7F2350 appends the strings of vector [x22 + 0x28 + variant*0x18]
  to result+0x68 (no duplicates); 0x7F2354 'ldr x26,[sp,#8]' continues with the next part (flag 0x14c).
- The parsed struct is built at 0x7F5514-0x7F5528: flag 0x14b = (row u16 +0x80 != 0), +0x80 being the アニメ count
  (schema AssetTable field 11 アニメ string[] at row offset 0x80; pointer to the string-pointer array at +0x88).
- 0x7F1AC0 is called only from the resolver 0x7ECE40 (0x7ED774 miss path after the condition test, 0x7EDFB4 the
  default row [0x2219e10], 0x7EE0BC cache hit). The keys are part of the cache hash, so the gate gives the same answer
  on a hit as on the miss that filled it.
- Keys: the set at [0x2219db0] (buckets, index = hash & 0xfff, node {hash, next}); the condition test passes the
  container 0x2219d98 and reads [x1+0x18] (0x7F726C-0x7F7290). Condition atoms are hashed with 0x7AC700 (FNV-1 64 of
  the UTF-8 text, 0 -> ~0; '!' prefix -> negative list, 0x7F420C-0x7F4244). The stub repeats that lookup inline.
Row found by content: in both AssetTables only row 2223 (as of 2026-12-03) has the list [AB_103FA_W#] (asserted below;
the Iliana named row 5542 has [AB_998FA_W3, AB_414FA_W3, AB_103FA_W3, AB_700FA_W3], which the gate does not touch).

Patch (base IPS, in place, records in bak_gateeishet/written.json): 0x7F21A4 -> b stub. Stub: flag test as the game;
if the row's list is exactly 'AB_103FA_W#' and the keys fail the test, store x22 to [sp+8] and go to 0x7F2354
(skip the list); otherwise store x22 and go to 0x7F21B4 (the game's path). Registers: w8 as the game (written again at
both continuations before any read), x16 / x17 (not used anywhere in 0x7F1AC0), x13-x15 saved on the stack around the
test and restored before either exit; no calls.
Order: in place; run again after any script that rebuilds the base IPS from an older backup."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_gateeishet/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
def fnv(s):
    h = 0xcbf29ce484222325
    for c in s.encode(): h = ((h * 0x100000001b3) & (2 ** 64 - 1)) ^ c
    return h or 2 ** 64 - 1
# ---- data: the row the gate is for, both AssetTables
ANIM = 'AB_103FA_W#'
for P in (R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'):
    A = SK(P); rs = A.t['rs']; b0 = A.i['rows']; F = A.F
    assert F[0][0] == '条件' and F[11][0] == 'アニメ' and F[11][-1] == 0x80 and F[11][1] == 'string[]', F[11]
    hit = []
    for r in range(A.i['count']):
        an = cell(A.K, b0 + rs * r, F[11]) or []
        if ANIM in an: hit.append((r, cell(A.K, b0 + rs * r, F[0]), an))
    assert [(h[0], h[2]) for h in hit] == [(2223, [ANIM])], hit
    assert hit[0][1] == [['AID_イシエト'], ['AID_イシエト', 'AID_イリアナ']], hit
    o = b0 + rs * 2223; assert struct.unpack_from('<H', A.K.data, o + 0x80)[0] == 1
    t = A.K.target(o + 0x88); assert t[0] == 'd' and A.K.target(t[1]) == ('s', ANIM), t
# ---- code checks (vanilla)
HK = 0x7f21a4
chk(0x7f2190, 'ldrb w10, [x26, #0x153]'); chk(HK, 'ldrb w8, [x22, #0x14b]'); chk(0x7f21a8, 'str x22, [sp, #8]')
chk(0x7f21ac, 'cmp w8, #1'); chk(0x7f21b0, 'b.ne #0x7f2354'); chk(0x7f21b4, 'ldrb w9, [x2]')
chk(0x7f21b8, 'ldr x10, [sp, #8]'); chk(0x7f21bc, 'mov w8, #0x18'); chk(0x7f2354, 'ldr x26, [sp, #8]')
chk(0x7f2358, 'ldrb w8, [x26, #0x14c]')
chk(0x7f5514, 'strb wzr, [x10, #0x14b]'); chk(0x7f5518, 'ldrh w8, [x26, #0x80]'); chk(0x7f5528, 'strb w8, [x10, #0x14b]')
chk(0x7f726c, 'ldr x10, [x1, #0x18]'); chk(0x7f7274, 'and x12, x11, #0xfff'); chk(0x7f7278, 'ldr x12, [x10, x12, lsl #3]')
chk(0x7ed6f8, 'adrp x26, #0x2219000'); chk(0x7ed6fc, 'add x26, x26, #0xd98'); chk(0x7ed754, 'mov x1, x26')
chk(0x7ece7c, 'ldr x8, [x8, #0xdb0]')
chk(0x7f4210, 'cmp w8, #0x21'); chk(0x7f4220, 'bl #0x7ac700'); chk(0x7f4244, 'bl #0x7ac700')
chk(0x7ac718, 'mov x21, #0x2325'); chk(0x7ac71c, 'mov x20, #0x1b3')
FN = list(md.disasm(bytes(mem[0x7f1ac0:0x7f3000]), 0x7f1ac0))
assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in FN), 'x16/x17 used in 0x7F1AC0'
chk(0x7f21bc, 'mov w8, #0x18'); chk(0x7f2358, 'ldrb w8, [x26, #0x14c]')   # w8 rewritten at both continuations
assert cover(HK) is None
# ---- stub
def mov64(r, v):
    return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, (v >> s) & 0xffff, s) for s in (16, 32, 48)]
def has(key, yes, no):          # key in the look-key set -> {yes} else {no}; x13 = bucket table
    n = 'k%x' % (key & 0xffff)
    return mov64(14, key) + ['and x15,x14,#0xfff', 'ldr x15,[x13,x15,lsl #3]', ('L', n), 'cbz x15,{%s}' % no,
                              'ldr x16,[x15]', 'cmp x16,x14', 'b.eq {%s}' % yes, 'ldr x15,[x15,#8]', 'b {%s}' % n]
w0, w1 = struct.unpack('<QI', ANIM.encode() + b'\0')
it = [('L', 'ST'), 'ldrb w8,[x22,#0x14b]', 'cmp w8,#1', 'b.ne {OUT}',
      'stp x13,x14,[sp,#-0x20]!', 'str x15,[sp,#0x10]',
      'ldrh w13,[x26,#0x80]', 'cmp w13,#1', 'b.ne {GO}',
      'ldr x13,[x26,#0x88]', 'cbz x13,{GO}', 'ldr x13,[x13]', 'cbz x13,{GO}',
      'ldr x14,[x13]'] + mov64(15, w0) + ['cmp x14,x15', 'b.ne {GO}',
      'ldr w14,[x13,#8]', 'movz w15,#%#x' % (w1 & 0xffff), 'movk w15,#%#x,lsl #16' % (w1 >> 16), 'cmp w14,w15', 'b.ne {GO}',
      'adrp x13,0x2219000', 'ldr x13,[x13,#0xdb0]'] + \
     has(fnv('SID_歩兵'), 'T2', 'SKIP') + [('L', 'T2')] + has(fnv('重装移動'), 'SKIP', 'T3') + [('L', 'T3')] + \
     has(fnv('資格試験'), 'SKIP', 'GO') + \
     [('L', 'GO'), 'ldr x15,[sp,#0x10]', 'ldp x13,x14,[sp],#0x20', 'str x22,[sp,#8]', 'b @0x7f21b4',
      ('L', 'SKIP'), 'ldr x15,[sp,#0x10]', 'ldp x13,x14,[sp],#0x20', ('L', 'OUT'), 'str x22,[sp,#8]', 'b @0x7f2354']
G = Gaps(0x1800000, 0x1c00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['ST'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(labels['ST']), 'words', len(new), 'keys', [hex(fnv(s)) for s in ('SID_歩兵', '重装移動', '資格試験')])
