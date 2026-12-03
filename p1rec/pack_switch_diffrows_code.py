"""One pack, step 5 code (owner 2026-12-03; design 2.2 / 2.4; static trace by a read-only subagent, sites re-checked here):
the Original Difficulty switch (fwsw.py, boon kind 66) for skirmish member lists and Person 難易度差分.
(A) Skirmish forces: 0x9A38E0 (force init, only caller 0x1364AA0) builds one unit per メンバー entry, in order, using the
    list's own count: 0x9A3948 'ldrh w24, [x21, #0x88]'. -> b GM: switch ON and the row's base count byte (+0x21,
    pack_switch_gmap_data.py) non-zero -> w24 = min(w24, base count). Saved forces are not rebuilt (save loader 0x136B380),
    so the switch acts on forces created after it. Free there: x8-x17, x23; x30 saved by 0x9A38E0.
(B) 難易度差分: Person +0x138 name is resolved to the row pointer at +0x140 (0x676620 via 0x68440C, map [0x22099E0]);
    the five readers (0x6C750C / 0x7BC824 unit setup, 0x16FF718 / 0x16FF820 / 0x1707658 UI) load 'ldr x8, [x8, #0x140]',
    fall back to the class link (+0x190 -> +0x118) when it is null, then take group = row + slot ([unit+0x270], <= 2) * 0x30.
    Data facts (checked): the mod's 54 extra links all point to DID_FW_Hard_* rows (indices >= the first of them, all at the
    end; empty in the no-difficulty pack), and every base 難易度差分 row has identical groups 0 / 1 / 2 in the base game while
    the mod changed only groups 1 / 2 of 17 rows. So while the switch is ON: a link to a DID_FW_Hard row reads as null
    (class fallback, as in the base game) and any other row is read through group 0 (x8 -= slot * 0x30, the reader adds it
    back). Each site 'ldr x8, [x8, #0x140]' -> bl Sk ('ldr x8, [x8, #0x140]', x9 = unit, b COM). x9 / x10 / x16 / x17 are
    written before use after every site; the next instruction is cbnz; each function saves x30. 0x16FF718 and 0x16FF820 are
    in one function and are gated together (0x16FF820 has no null check of its own).
Base IPS, in place, records in p1rec/bak_pswdrow/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_pswdrow/'; os.makedirs(BK, exist_ok=True)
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
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from fwsw import sw_sub, DIFF, make_gaps2
from isfile import IsFile
from isschema import Schema
from dump import cell, key
# ---- data facts for (B): DID_FW_Hard rows at the end; first index = threshold
K = IsFile(open(R + 'Mods/romfs/GameData/Person.bin', 'rb').read()); S = Schema(K)
di = [x for x in S.inst if x['name'] == '難易度差分'][0]; dt = S.types[di['type']]
names = [key(K, di['rows'] + dt['rs'] * r) for r in range(di['count'])]
idx = [struct.unpack_from('<H', K.data, di['rows'] + dt['rs'] * r + 0x10)[0] for r in range(di['count'])]
assert idx == list(range(di['count']))
fw = [r for r, nm in enumerate(names) if nm and nm.startswith('DID_FW_Hard')]
TH = fw[0]; assert fw == list(range(TH, di['count'])), fw
V = IsFile(open('/home/claude/gd/x/GameData/Person.bin', 'rb').read()); SV = Schema(V)
vi = [x for x in SV.inst if x['name'] == '難易度差分'][0]; vt = SV.types[vi['type']]
assert vi['count'] == TH, (vi['count'], TH)
vf = vt['fields']; g = [f for f in vf if f[0] == '初期スキル']
assert len(g) == 3
# base rows: groups identical (the group is 0x30 bytes from field 初期スキル on); checked on the cells of each group
ga = [f for f in vf]
grp = lambda Kx, o, k: [cell(Kx, o, f) for f in ga[3 * k:3 * k + 3]]
for r in range(vi['count']):
    o = vi['rows'] + vt['rs'] * r
    assert grp(V, o, 0) == grp(V, o, 1) == grp(V, o, 2), names[r]
    om = di['rows'] + dt['rs'] * r
    assert grp(K, om, 0) == grp(V, o, 0), ('mod group 0 differs from base', names[r])
assert [f[-1] for f in ga[:9]][0::3] == [0x20, 0x50, 0x80], [f[-1] for f in ga[:9]]
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
# (A)
chk(0x9a3944, 'cbz x21, #0x9a3a0c'); chk(0x9a3948, 'ldrh w24, [x21, #0x88]'); chk(0x9a394c, 'cbz x24, #0x9a3a00')
FA = list(md.disasm(bytes(mem[0x9a38e0:0x9a3b00]), 0x9a38e0))
assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in FA)
# (B)
SITES = [(0x6c750c, 'x19', 0x6c7510, 0x6c7520), (0x7bc824, 'x20', 0x7bc828, 0x7bc838), (0x16ff718, 'x22', 0x16ff71c, 0x16ff72c),
         (0x16ff820, 'x22', 0x16ff824, 0x16ff838), (0x1707658, 'x21', 0x170765c, 0x170766c)]
for a, u, nx, slot in SITES:
    chk(a - (8 if a == 0x16ff718 else 4), 'ldr x8, [%s, #0x188]' % u); chk(a, 'ldr x8, [x8, #0x140]')
    if a == 0x16ff718: chk(0x16ff714, 'ldrb w23, [x22, #0x1f1]'); chk(nx, 'cbnz x8, #%#x' % (slot if a != 0x16ff820 else 0x16ff830))
    chk(nx + 4, 'ldr x8, [%s, #0x190]' % u); chk(nx + 8, 'ldr x8, [x8, #0x118]')
    assert cover(a) is None, hex(a)
for a, t in ((0x6c7520, 'ldrb w9, [x19, #0x270]'), (0x6c7538, 'umaddl x21, w9, w10, x8'), (0x7bc838, 'ldrb w9, [x20, #0x270]'),
             (0x7bc848, 'umaddl x21, w9, w10, x8'), (0x16ff72c, 'ldrb w9, [x22, #0x270]'), (0x16ff740, 'umaddl x8, w9, w10, x8'),
             (0x16ff838, 'ldrb w9, [x22, #0x270]'), (0x16ff840, 'umaddl x8, w9, w10, x8'), (0x170766c, 'ldrb w9, [x21, #0x270]'),
             (0x170767c, 'umaddl x23, w9, w10, x8'), (0x68440c, 'bl #0x676620')):
    chk(a, t)
for lo in (0x6c6cc0, 0x7bc420, 0x16feae0, 0x1706ec0):
    s_ = lo
    while mem[s_:s_ + 4] != bytes.fromhex('7f2303d5'): s_ -= 4
    ins = list(md.disasm(bytes(mem[s_:s_ + 0x3000]), s_)); e = next(i.address for i in ins if i.mnemonic == 'retab')
    u16 = [i for i in ins if i.address <= e and re.search(r'\b[xw]1[67]\b', i.op_str)]
    assert all(not any(a0 <= i.address < a0 + 0x40 for a0, *_ in SITES) for i in u16), [hex(i.address) for i in u16][:4]
assert cover(0x9a3948) is None
it = [('L', 'GM'), 'ldrh w24,[x21,#0x88]', 'bl {SWD}', 'cbz w16,{GMo}', 'ldrb w16,[x21,#0x21]', 'cbz w16,{GMo}', 'cmp w24,w16',
      'csel w24,w16,w24,hi', ('L', 'GMo'), 'b @0x9a394c']
for k, (a, u, nx, slot) in enumerate(SITES):
    it += [('L', 'S%d' % k), 'ldr x8,[x8,#0x140]', 'mov x9,%s' % u, 'b {COM}']
it += [('L', 'COM'), 'cbz x8,{Cr}', 'mov x17,x30', 'bl {SWD}', 'mov x30,x17', 'cbz w16,{Cr}',
       'ldrh w16,[x8,#0x10]', 'cmp w16,#%d' % TH, 'b.hs {Cn}', 'ldrb w16,[x9,#0x270]', 'cmp w16,#2', 'b.hi {Cr}',
       'mov w10,#0x30', 'msub x8,x16,x10,x8', 'ret', ('L', 'Cn'), 'mov x8,xzr', ('L', 'Cr'), 'ret'] + sw_sub('SWD', DIFF)
G = make_gaps2(gapasm)(0x1700000, 0x1800000)
labels, code = G.assemble(it)
code[0x9a3948] = b(0x9a3948, labels['GM'], False)
for k, (a, u, nx, slot) in enumerate(SITES): code[a] = b(a, labels['S%d' % k], True)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('threshold', TH, 'GM', hex(labels['GM']), 'COM', hex(labels['COM']), 'words', len(new))
