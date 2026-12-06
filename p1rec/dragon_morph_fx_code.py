"""Owner 2026-12-06: "dragons should have entrance clip" -> transform clip, played on transforming only ("Transform only").
ProcUnitMorph (built by 0x76ED40(proc, unit, skill, on); flag [proc+0xA8] bit 0 = on, from w3 at 0x76EDAC / 0x76EDEC):
  fade-out step 0x773E70: effect = [skill + (on ? 0x2F8 : 0x310)] -> ProcUnitFade 0x76E9D0;
  fade-in step 0x774030:  effect = [skill + (on ? 0x310 : 0x2F8)].
  Skill runtime layout = file row layout (名前 +0x20, 種類 +0x68): +0x2F8 発動エフェクト (field 141), +0x310 命中エフェクト (144).
  So changing back would play the two effects in reverse. Patch: the two loads 'ldr x2,[x8,x9]' (0x773E90, 0x774064; flags
  still those of 'tst w9,#1' at 0x773E84 / 0x774058, mov / csel in between do not set flags) -> b stub:
  'ldr x2,[x8,x9]; csel x2,x2,xzr,ne; b back' (no effect when on == 0; ProcUnitFade already takes x2 = 0, 0x773E98).
  Only the mod's morph skills fill 変身先, so no game morph is affected (research 2026-12-06). Data: dragon_morph_fx.py.
In place (base IPS, records in bak_dragonfx/written.json); run again after any script that rebuilds the IPS."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_dragonfx/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
chk(0x76edac, 'mov w24, w3'); chk(0x76edec, 'and w25, w24, #1'); chk(0x76ee74, 'strb w25, [x20, #0xa8]')
chk(0x773e78, 'ldrb w9, [x0, #0xa8]'); chk(0x773e7c, 'mov w10, #0x2f8'); chk(0x773e84, 'tst w9, #1')
chk(0x773e88, 'mov w9, #0x310'); chk(0x773e8c, 'csel x9, x10, x9, ne'); chk(0x773e90, 'ldr x2, [x8, x9]'); chk(0x773e94, 'b #0x76e9d0')
chk(0x774050, 'ldrb w9, [x19, #0xa8]'); chk(0x774054, 'mov w10, #0x310'); chk(0x774058, 'tst w9, #1')
chk(0x77405c, 'mov w9, #0x2f8'); chk(0x774060, 'csel x9, x10, x9, ne'); chk(0x774064, 'ldr x2, [x8, x9]'); chk(0x774068, 'b #0x774070')
H1, H2 = 0x773e90, 0x774064
for h in (H1, H2): assert cover(h) is None, hex(h)
G = Gaps(0x1500000, 0x1600000)
labels, code = G.assemble([('L', 'S1'), 'ldr x2,[x8,x9]', 'csel x2,x2,xzr,ne', 'b @0x773e94',
                           ('L', 'S2'), 'ldr x2,[x8,x9]', 'csel x2,x2,xzr,ne', 'b @0x774068'])
code[H1] = b(H1, labels['S1'], False); code[H2] = b(H2, labels['S2'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x) if isinstance(x, int) else x)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
cur = open(BP, 'rb').read(); RB = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RB[a] = cur[p:p + n]; p += n
for h, s in ((H1, 'S1'), (H2, 'S2')):
    i = next(md.disasm(RB[h + 0x100], h)); assert i.mnemonic == 'b' and int(i.op_str.lstrip('#'), 16) == labels[s]
    print(hex(h), '->', [(lambda j: j.mnemonic + ' ' + j.op_str)(next(md.disasm(RB[labels[s] + 4 * k + 0x100], labels[s] + 4 * k))) for k in range(3)])
