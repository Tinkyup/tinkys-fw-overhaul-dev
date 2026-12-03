"""One pack, step 3 code (owner 2026-12-03; design 2.3): the Original Difficulty switch (fwsw.py, boon kind 66) and the
enemy class skills / Hard buff.
Checked in code: the Job row builder 0x677F8C makes three skill sets per class at [job+0x18]: +0x0 = 所持スキル (+0x90) +
属性スキル (+0xF0) (+ one global skill when [job+0x58] is set, 0x67838C); +0x60 = copy of +0x0 (0x8538C0) + 味方スキル
(+0xA0, 0x678610); +0xC0 = copy of +0x0 + 敵軍スキル (+0xB0, 0x678648). Units of armies 1 / 2 use +0xC0, army 9 / none
+0x0, others +0x60. The base game's 敵軍スキル lists are all empty (nodiff tree: 138 x []), so there +0xC0 = +0x0.
- The five places that pick +0xC0 ('add xD, x8, #0xc0' after the army test): 0x6C6DA8 (x24), 0x6C7034 (x1), 0x7418F8 (x28),
  0x757D18 (x19), 0x851228 (x8) -> stub: switch ON -> xD = x8 (set +0x0), else xD = x8 + 0xC0. x16 is free at each (unused
  in 0x757C00 / 0x8511C0; written before use in 0x6C6CC0 / 0x741740); the next instruction does not read flags.
- Hard grant 0x6D85D8 'ldr w8, [x21, #0x1f8]' (the SID_難易度_強化 index, read only here, on the Hard branch of 0x6D8460):
  switch OFF -> index of SID_FW_難易度_強化 (the mod's multipliers, pack_switch_hard_data.py), found by name hash in the
  Skill table [0x22099F0] with the lookup elite_code.py uses (LOOK; index = Skill +0x10); not found -> the game's index.
  Switch ON -> the game's index (SID_難易度_強化 = base values again). Until the add 0x6D85F0 only x0-x2 / x8 are live;
  0x6D8460 saves x30.
Base IPS, in place, records in p1rec/bak_pswhardc/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_pswhardc/'; os.makedirs(BK, exist_ok=True)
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
from fwsw import sw_sub, DIFF, fnv, mov64, make_gaps2
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
# the set builder
for a, t in ((0x678358, 'str x21, [x28, #0x18]'), (0x67835c, 'add x1, x28, #0x90'), (0x678380, 'add x1, x28, #0xf0'),
             (0x6785e8, 'ldr x8, [x22, #0x60]!'), (0x67860c, 'bl #0x8538c0'), (0x678610, 'add x1, x28, #0xa0'),
             (0x678620, 'ldr x8, [x22, #0xc0]!'), (0x678644, 'bl #0x8538c0'), (0x678648, 'add x1, x28, #0xb0')):
    chk(a, t)
SITES = [(0x6c6da8, 'x24', 0x6c6cc0, 0x6c8874), (0x6c7034, 'x1', 0x6c6cc0, 0x6c8874), (0x7418f8, 'x28', 0x741740, 0x742ad4),
         (0x757d18, 'x19', 0x757c00, 0x757ea0), (0x851228, 'x8', 0x8511c0, 0x851288)]
for a, d, lo, hi in SITES:
    chk(a, 'add %s, x8, #0xc0' % d); chk(a - 4, 'ldr x8, [x%s, #0x18]' % {0x6c6da8: '23', 0x6c7034: '23', 0x7418f8: '0', 0x757d18: '10', 0x851228: '20'}[a])
    assert cover(a) is None, hex(a)
    nx = next(md.disasm(bytes(mem[a + 4:a + 8]), a + 4))
    assert nx.mnemonic in ('ldr', 'b', 'cmp'), (hex(a), nx.mnemonic)
    FN = list(md.disasm(bytes(mem[lo:hi]), lo))
    first16 = next((i for i in FN if re.search(r'\b[xw]16\b', i.op_str)), None)
    assert first16 is None or (first16.address > a and (first16.op_str.startswith('x16,') and first16.mnemonic in ('add', 'ldr'))), (hex(a), first16)
# Hard grant
for a2, t in ((0x6d85d8, 'ldr w8, [x21, #0x1f8]'), (0x6d85dc, 'add x0, x19, #0x550'), (0x6d85e0, 'add x1, x29, #0x1c'),
              (0x6d85e4, 'mov w2, #1'), (0x6d85e8, 'and w8, w8, #0xfff'), (0x6d85ec, 'str w8, [x29, #0x1c]'), (0x6d85f0, 'bl #0x8535a0')):
    chk(a2, t)
assert cover(0x6d85d8) is None
LOOK = [('L', 'LOOK'), 'ldr x10,[x0]', 'cbz x10,{Lnone}', 'ldr x9,[x10,#0x60]', 'cbz x9,{Lnone}', 'ldr x12,[x10,#0x58]',
        'sub x11,x9,#1', 'tst x9,x11', 'b.ne {Lm1}', 'and x8,x1,x11', 'b {Lh1}', ('L', 'Lm1'), 'udiv x8,x1,x9', 'msub x8,x8,x9,x1',
        ('L', 'Lh1'), 'ldr x13,[x12,x8,lsl #3]', 'cbz x13,{Lnone}', 'ldr x13,[x13]',
        ('L', 'Llp'), 'cbz x13,{Lnone}', 'ldr x14,[x13,#0x10]', 'cmp x14,x1', 'b.eq {Lfound}', 'ldr x14,[x13,#8]',
        'tst x9,x11', 'b.ne {Lm2}', 'and x14,x14,x11', 'b {Lh2}', ('L', 'Lm2'), 'udiv x15,x14,x9', 'msub x14,x15,x9,x14',
        ('L', 'Lh2'), 'cmp x14,x8', 'b.ne {Lnone}', 'ldr x13,[x13]', 'b {Llp}',
        ('L', 'Lfound'), 'ldr x0,[x13,#0x18]', 'ret', ('L', 'Lnone'), 'mov x0,#0', 'ret']
it = []
for k, (a, d, lo, hi) in enumerate(SITES):
    it += [('L', 'S%d' % k), 'bl {SWD}', 'cbnz w16,{S%dn}' % k, 'add %s,x8,#0xc0' % d, 'b @%#x' % (a + 4),
           ('L', 'S%dn' % k), 'mov %s,x8' % d, 'b @%#x' % (a + 4)]
it += [('L', 'HG'), 'bl {SWD}', 'cbnz w16,{HGo}', 'adrp x0,0x2209000', 'add x0,x0,#0x9f0'] + mov64(1, fnv('SID_FW_難易度_強化')) + [
       'bl {LOOK}', 'cbz x0,{HGo}', 'ldrh w8,[x0,#0x10]', 'b @0x6d85dc',
       ('L', 'HGo'), 'ldr w8,[x21,#0x1f8]', 'b @0x6d85dc'] + LOOK + sw_sub('SWD', DIFF)
G = make_gaps2(gapasm)(0x1900000, 0x1a00000)
labels, code = G.assemble(it)
for k, (a, d, lo, hi) in enumerate(SITES): code[a] = b(a, labels['S%d' % k], False)
code[0x6d85d8] = b(0x6d85d8, labels['HG'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('sites', [hex(labels['S%d' % k]) for k in range(5)], 'HG', hex(labels['HG']), 'words', len(new))
