"""The per-unit Outfit button is current. SWO is fixed OFF. See outfit_cycle_code.py for FWT3.

Historical implementation notes follow.
One pack, step 4 code (owner 2026-12-03; design 1a / 1b; owner: AssetTable rows OK, class-change list fixed): the Original
Outfits switch (fwsw.py, boon kind 65; ON = the no-outfits pack's looks).
(1) Look keys. The global key builder 0x7F0920 (once per key-set build; part keys '0部'..'3部' from Part [[0x220AB10]+0x3C])
    ends with 'bl 0x7F7860' at 0x7F0E08 -> bl KS: runs that call, then adds the key FWSW while the switch is OFF and the
    key FWTS while the switch is OFF or Part == 3, with the game's own insertion (0x7F0980-0x7F0A20: bucket [0x2219DB0] +
    (hash & 0xFFF); existing -> nothing; else node 0x7F7D00(0x2219D98, hash) linked at the tail, or into the empty bucket
    plus 0x7DA440(0x2219DC8, &index)). The merged AssetTable (pack_switch_outfit_data.py) tests FWTS where the no-outfits
    table tests 3部, and FWSW / !FWSW on the rows that differ otherwise. Keys are part of the resolver's key list, so the
    cache keys differ per switch state (inferred from 0x7ECFA8 / 0x7ED3CC, as the design notes).
(2) デフォルト衣装 (the outfit lock). Person.bin keeps the mod's 137-class lists (the class-change list stays as it is in
    both modes); pack_switch_outfit_data.py appends a sentinel (a second JID_無し) and the base game's list to each row
    where they differ. The person look keys 0x7EFCC4 pick the class vector by Part (table 0x1B3ABE0: Parts 0 / 3 ->
    ext+0x6E0 from 後期デフォルト兵種 (+0x58), Parts 1 / 2 -> ext+0x6C8 from 前期 (+0x48); Part > 3 -> +0x6B0) and add
    デフォルト衣装 if any class's hash ([job+0]) is a key (0x7F01F8-0x7F02B8).
    0x7F01A4 'ldr x10, [x19, #0x18]' -> b DF: switch OFF or vector +0x6B0 -> the game's code. Switch ON -> scans the raw
    list (person +0x48 / +0x58: u16 count, entries of 16 bytes, job at entry+8) after the sentinel (all of it when there is
    none: lists equal in both packs), testing each class and its linked class [job+0x58] (the loader 0x687740 adds both to
    the vector) in the key set; on a hit it enters the game's insertion at 0x7F0240 with x8 = buckets, x20 = 0x2219D98,
    x26 = 0x2219000 page and x24 / x25 set so the loop ends after it; no hit -> 0x7F02BC (the loop's end).
    x16 / x17 unused in 0x7EFCC4; after 0x7F02BC only x19 / x21 / x22 (callee-saved) are read.
Owner 2026-12-03: the Original Outfits switch is removed; SWO is fwsw.sw_off (always OFF), so the mod's looks always apply
(previous version pack_switch_outfit_code.before_nooutfit.py).
Base IPS, in place, records in p1rec/bak_pswoutc/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_pswoutc/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/p1rec')
from fwsw import sw_sub, sw_off, OUTFIT, fnv, mov64, make_gaps2
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
# (1) key builder end + the game's insertion pattern
for a, t in ((0x7f0e00, 'mov x1, x0'), (0x7f0e04, 'mov x0, x19'), (0x7f0e08, 'bl #0x7f7860'), (0x7f0e0c, 'ldp x20, x19, [sp, #0x60]'),
             (0x7f09c0, 'ldr x10, [x9]'), (0x7f09c4, 'cmp x10, x1'), (0x7f09e0, 'mov x22, x8'), (0x7f09e4, 'ldr x8, [x8, #8]'),
             (0x7f09ec, 'adrp x0, #0x2219000'), (0x7f09f0, 'add x0, x0, #0xd98'), (0x7f09f4, 'bl #0x7f7d00'), (0x7f09f8, 'str x0, [x22, #8]'),
             (0x7f0a00, 'and w8, w1, #0xfff'), (0x7f0a04, 'mov x0, x19'), (0x7f0a0c, 'bl #0x7f7d00'), (0x7f0a10, 'ldr x8, [x19, #0x18]'),
             (0x7f0a18, 'str x0, [x8, x22, lsl #3]'), (0x7f0a1c, 'add x0, x19, #0x30'), (0x7f0a20, 'bl #0x7da440')):
    chk(a, t)
# (2) person look keys
for a, t in ((0x7f017c, 'ldr w9, [x9, #0x3c]'), (0x7f0188, 'adrp x10, #0x1b3a000'), (0x7f01a0, 'mov w9, #0x6b0'),
             (0x7f01a4, 'ldr x10, [x19, #0x18]'), (0x7f01a8, 'add x9, x10, x9'), (0x7f01ac, 'ldp x24, x25, [x9]'),
             (0x7f01b8, 'adrp x26, #0x2219000'), (0x7f01bc, 'adrp x20, #0x2219000'), (0x7f01c0, 'add x20, x20, #0xd98'),
             (0x7f01ec, 'add x24, x24, #8'), (0x7f01f0, 'cmp x24, x25'), (0x7f01f4, 'b.eq #0x7f02bc'), (0x7f01f8, 'ldr x8, [x24]'),
             (0x7f01fc, 'ldr x9, [x8]'), (0x7f0200, 'ldr x8, [x23, #0xdb0]'), (0x7f0240, 'ldr x1, [x26, #0xd38]'),
             (0x7f024c, 'ldr x8, [x8, x27, lsl #3]'), (0x7f02bc, 'ldr w8, [x22, #0xe2c]'), (0x7efd84, 'adrp x23, #0x2219000'),
             (0x687740, 'ldurh w19, [x22, #0x48]'), (0x68774c, 'ldr x8, [x22, #0x50]'), (0x687760, 'ldr x1, [x24, #0x58]'),
             (0x687778, 'ldurh w19, [x22, #0x58]'), (0x687784, 'ldr x8, [x22, #0x60]')):
    chk(a, t)
assert struct.unpack_from('<4Q', mem, 0x1b3abe0) == (0x6e0, 0x6c8, 0x6c8, 0x6e0)
FN = list(md.disasm(bytes(mem[0x7efcc4:0x7f0328]), 0x7efcc4))
assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in FN)
for a in (0x7f0e08, 0x7f01a4): assert cover(a) is None, hex(a)
KS = [('L', 'KS'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x21,[sp,#0x10]', 'bl @0x7f7860',
      'bl {SWO}', 'mov w21,w16', 'cbnz w21,{KS1}'] + mov64(1, fnv('FWSW')) + ['bl {AK}',
      ('L', 'KS1'), 'cbz w21,{KS2}', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{KSe}', 'ldr w9,[x8,#0x3c]', 'cmp w9,#3',
      'b.ne {KSe}', ('L', 'KS2')] + mov64(1, fnv('FWTS')) + ['bl {AK}',
      ('L', 'KSe'), 'ldr x21,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret']
AK = [('L', 'AK'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
      'adrp x19,0x2219000', 'add x19,x19,#0xd98', 'mov x20,x1', 'ldr x8,[x19,#0x18]', 'and x22,x20,#0xfff',
      'ldr x9,[x8,x22,lsl #3]', 'cbz x9,{AKe}', 'mov x10,x9',
      ('L', 'AK1'), 'ldr x11,[x10]', 'cmp x11,x20', 'b.eq {AKd}', 'ldr x10,[x10,#8]', 'cbnz x10,{AK1}',
      'mov x21,x9', ('L', 'AK2'), 'ldr x10,[x21,#8]', 'cbz x10,{AK3}', 'mov x21,x10', 'b {AK2}',
      ('L', 'AK3'), 'mov x0,x19', 'mov x1,x20', 'bl @0x7f7d00', 'str x0,[x21,#8]', 'b {AKd}',
      ('L', 'AKe'), 'mov x0,x19', 'mov x1,x20', 'bl @0x7f7d00', 'ldr x8,[x19,#0x18]', 'str x0,[x8,x22,lsl #3]',
      'str w22,[sp,#0x30]', 'add x0,x19,#0x30', 'add x1,sp,#0x30', 'bl @0x7da440',
      ('L', 'AKd'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
def inset(reg_hash, hit):     # hash in x9 -> key set? (x8 = buckets); uses x10 / x11
    n = 'q%d' % len(DF)
    return ['and x10,%s,#0xfff' % reg_hash, 'ldr x10,[x8,x10,lsl #3]', ('L', n), 'cbz x10,{%sm}' % n, 'ldr x11,[x10]',
            'cmp x11,%s' % reg_hash, 'b.eq {%s}' % hit, 'ldr x10,[x10,#8]', 'b {%s}' % n, ('L', n + 'm')]
DF = [('L', 'DF'), 'bl {SWO}', 'cbz w16,{DFo}', 'cmp x9,#0x6b0', 'b.eq {DFo}',
      'add x12,x19,#0x48', 'cmp x9,#0x6c8', 'b.eq {DF1}', 'add x12,x19,#0x58', ('L', 'DF1'),
      'ldrh w13,[x12]', 'ldr x12,[x12,#8]', 'cbz w13,{DFn}', 'cbz x12,{DFn}',
      'ldr x14,[x12,#8]', 'mov x15,#1', ('L', 'DFs'), 'cmp x15,x13', 'b.hs {DFns}', 'add x9,x12,x15,lsl #4', 'ldr x9,[x9,#8]',
      'cmp x9,x14', 'b.eq {DFf}', 'add x15,x15,#1', 'b {DFs}',
      ('L', 'DFns'), 'mov x15,#0', 'b {DFsc}', ('L', 'DFf'), 'add x15,x15,#1',
      ('L', 'DFsc'), 'ldr x8,[x23,#0xdb0]', ('L', 'DFl'), 'cmp x15,x13', 'b.hs {DFn}', 'add x14,x12,x15,lsl #4',
      'add x15,x15,#1', 'ldr x14,[x14,#8]', 'cbz x14,{DFl}', 'ldr x9,[x14]']
DF += inset('x9', 'DFh')
DF += ['ldr x14,[x14,#0x58]', 'cbz x14,{DFl}', 'ldr x9,[x14]']
DF += inset('x9', 'DFh')
DF += ['b {DFl}',
       ('L', 'DFh'), 'adrp x26,0x2219000', 'adrp x20,0x2219000', 'add x20,x20,#0xd98', 'mov x24,#0', 'mov x25,#8',
       'b @0x7f0240',
       ('L', 'DFn'), 'b @0x7f02bc',
       ('L', 'DFo'), 'ldr x10,[x19,#0x18]', 'b @0x7f01a8']
G = make_gaps2(gapasm)(0x1800000, 0x1900000)
labels, code = G.assemble(KS + AK + DF + sw_off('SWO'))
code[0x7f0e08] = b(0x7f0e08, labels['KS'], True)
code[0x7f01a4] = b(0x7f01a4, labels['DF'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('KS', hex(labels['KS']), 'AK', hex(labels['AK']), 'DF', hex(labels['DF']), 'SWO', hex(labels['SWO']), 'words', len(new))
