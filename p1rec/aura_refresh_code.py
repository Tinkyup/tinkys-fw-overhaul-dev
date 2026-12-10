"""Owner 2026-12-10: Prestige Royal Guard (SID_FW_P_近衛, range 3) halved damage for a unit that had moved far outside
Gilchris's range ("move away then attacked, a lot of spaces outside his 3 spaces"). Owner picked the code fix.
Traced:
- Aura pass 0x72EB60 rebuilds every unit's aura-received container (+0x670 bitset, +0x690 list) from scratch, using each
  source's +0x248/+0x249 position. The game calls it with 0x72E940 before and 0x72D700([map+0x98]) after; 0x745960 is
  exactly that sequence (map = [0x220A340], skipping nothing).
- Combat takes a unit's skills from its merged set +0x6D0: battle setup 0x794A80 calls 0x6C6CC0 per unit, which merges
  +0x670 into +0x6D0 (0x6C75F4), and 0x7A1560 copies +0x6D0 into the battle side (+0x1A8, then +0x208 for the rolls).
  So timing-17 rows granted by an aura come from whatever the last aura pass left in +0x670.
- The 0x248 writes that look like move commits (0x745640, 0x73C280, 0x747920, ...) are not followed by an aura pass;
  the ones that are (0x78B540 / 0x793560 / 0x7907E0 / 0x78DAE0) save, temp-set and restore a unit's position.
  NOT traced: every path; whether the stale list is the only cause.
Patch: 0x794A80 'pacibsp' -> b HK. HK runs 0x745960 (refresh auras from the units' current positions) when the map,
[map+0x60] and [map+0x98] exist, then pacibsp, b 0x794A84. So every combat (and forecast) uses auras for where the units
stand at that moment. Main IPS, in place, records in p1rec/bak_aurafresh/written.json. In-place script: run it again
after any script that rebuilds the IPS from an older backup."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_aurafresh/'; os.makedirs(BK, exist_ok=True)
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
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == txt, (hex(a), i.mnemonic, i.op_str)
HK = 0x794a80
for a, t in ((HK, 'pacibsp'), (0x794a84, 'sub sp, sp, #0x100'),
             (0x745960, 'pacibsp'), (0x745970, 'adrp x8, #0x220a000'), (0x745974, 'add x8, x8, #0x340'), (0x745978, 'ldr x20, [x8]'),
             (0x74597c, 'ldr x19, [x20, #0x60]'), (0x745984, 'bl #0x72e940'), (0x74598c, 'bl #0x72eb60'), (0x745990, 'ldr x0, [x20, #0x98]'),
             (0x7459a0, 'b #0x72d700'),
             (0x6c75f4, 'add x1, x19, #0x670'), (0x6c75fc, 'bl #0x853ce0'),
             (0x7a163c, 'add x1, x8, #0x6d0'), (0x7a168c, 'bl #0x8538c0'),
             (0x794fd8, 'bl #0x6c6cc0'), (0x7951c0, 'bl #0x7a1560')):
    chk(a, t)
assert cover(HK) is None
it = [('L', 'HK'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]',
      'adrp x9,0x220a000', 'ldr x9,[x9,#0x340]', 'cbz x9,{out}', 'ldr x10,[x9,#0x60]', 'cbz x10,{out}',
      'ldr x10,[x9,#0x98]', 'cbz x10,{out}', 'bl @0x745960',
      ('L', 'out'), 'ldr x0,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'pacibsp', 'b @0x794a84']
G = Gaps(0x1800000, 0x1c00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['HK'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
SITES = "/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/ObeliskChamber.sites"
if os.path.exists(SITES):
    _s = [int(x, 16) - 0x7100000000 for x in re.findall(r'^inline (0x[0-9a-f]+)', open(SITES).read(), re.M)]
    _hit = [hex(s) for s in _s if any(cover(s + k) is not None for k in range(4))]
    assert not _hit, ('records on ObeliskChamber inline sites', _hit)
    print('ObeliskChamber inline sites clear:', len(_s))
wr(RECS); json.dump(sorted(new), open(WR, 'w'))
for a in sorted(code): print('%x  %s' % (a, ' '.join(i.mnemonic + ' ' + i.op_str for i in md.disasm(struct.pack('<I', code[a]), a))))
print('hook', hex(labels['HK']), 'words', len(new))
