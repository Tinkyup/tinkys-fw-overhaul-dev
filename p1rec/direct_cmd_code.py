"""Owner 2026-12-10 test of the path commands (Dance stalls with a blank popup, Repair plays the generic gesture and stalls, Shield
Ally hangs); direct_art_code.py's fix opened the Combat Arts list ("FIX IS COMPLETELY WRONG") and was taken out.
Traced (main.mem, read only):
  - Map human sequence (game::map::ProcMapSeqHuman, desc table 0x220D1C8 built at 0x738600; menu items store their label in
    [[0x220F890]+0x98] from item vfunc +0x280): label 0x18 = the battle proc 0x78B540 directly; 0xE = 0x1A34320 =
    MapUnitCommandSkillMenu (0x15F0F20, mode 2 = the Combat Arts list); 0x15 / 0x17 = 0x1A342A0: if [[0x220D148]+0x3070] then
    MapUnitCommandAttackMenu (0x1652060) else label 0x18.
  - The Combat Arts flow: ArtsMenuItem (vtable 0x2166428, action kind 5) -> label 0xE -> SkillMenuItem (vtable 0x2090960) press:
    0x15F1F20 = 0x77B5A0(action [0x220D148] +8, unit, kind 5, 0), skill in [action +0x30] (15 bits), then the action's target
    pass; its vfunc +0x240 = 0x15F1F00 sets label 0x17 -> MapUnitCommandAttackMenu, which with a skill in the action shows it as
    SkillFixMenuItem and lists the targets -> battle with kind 5. Vanilla Dance (Skill 種類 2) ran this way.
  - DirectSkillMenuItem (vtable 0x2168CE0; the item the game makes for each 種類 2 skill with コマンド名): vfunc +0x268 =
    0x1A33970 does the same action setup with kind = vfunc +0x260 (0x1A33960: 0x12, the map-gimmick kind of Calm / Throw Feed /
    Quell Sandstorm) and the press 0x1A336A0 stores vfunc +0x260 in [[0x216B010]+0x14] and vfunc +0x280 (0x1A33A30: 0x18) as the
    label: straight to the battle proc as a gimmick action, with no target menu.
Patch (main IPS, in place, records bak_directcmd/written.json): the functions behind DirectSkillMenuItem vtable +0x260 / +0x280
(0x1A33960 / 0x1A33A30) start with b K / b Q (first version patched the vtable words; that crashed, see below): for a skill
with 表示 (Skill +0x2F2) bit 1 (the BMAP gesture; the path commands have 3 / 7, the game's three gimmicks 1) return 5 / 0x17 (the
Combat Arts action kind and the art's target menu), else 0x12 / 0x18 as before.
Run after the other in-place code scripts, before skill_limit_code.py. Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_directcmd/'; os.makedirs(BK, exist_ok=True)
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
if '--remove' in sys.argv:
    json.dump([], open(WR, 'w')); print('direct cmd: removed'); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
q = lambda a: struct.unpack_from('<Q', mem, a)[0]
VT = 0x2168ce0; SK, SQ = VT + 0x260, VT + 0x280
assert (q(VT + 0xc8), q(SK), q(SQ), q(VT + 0x268)) == (0x1a336a0, 0x1a33960, 0x1a33a30, 0x1a33970)
chk(0x1a33960, 'mov w0, #0x12'); chk(0x1a33a30, 'mov w0, #0x18')
chk(0x1a339b0, 'ldr x8, [x8, #0x260]'); chk(0x1a33728, 'ldr x8, [x8, #0x260]'); chk(0x1a3373c, 'ldr x8, [x8, #0x280]')
assert q(0x2166428 + 0x260) == 0x1a30c80; chk(0x1a30c80, 'mov w0, #5')            # ArtsMenuItem kind
assert q(0x2090960 + 0x240) == 0x15f1f00; chk(0x15f1f0c, 'mov w9, #0x17')          # SkillMenuItem -> label 0x17
# RELR coverage of the two words
mod0 = struct.unpack_from('<I', mem, 4)[0]; dyn = mod0 + struct.unpack_from('<i', mem, mod0 + 4)[0]; D = {}; i = dyn
while True:
    tag, val = struct.unpack_from('<qQ', mem, i); i += 16
    if tag == 0: break
    D[tag] = val
RL = set(); where = 0
for k in range(D[35] // 8):
    e = q(D[36] + 8 * k)
    if e & 1 == 0: RL.add(e); where = e + 8
    else:
        bb, pp = e >> 1, where
        while bb:
            if bb & 1: RL.add(pp)
            bb >>= 1; pp += 8
        where += 63 * 8
assert SK in RL and SQ in RL
TEST = ['ldr w16,[x0,#0x54]', 'and x16,x16,#0x7fff', 'cbz x16,{N}', 'adrp x17,0x216a000', 'ldr x17,[x17,#0x8c0]', 'ldr x17,[x17]',
        'ldr x17,[x17,#0x40]', 'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{N}', 'ldrh w16,[x17,#0x2f2]', 'and w16,w16,#2', 'cbz w16,{N}']
C = [('L', 'K')] + [t.replace('{N}', '{KN}') for t in TEST] + ['mov w0,#5', 'ret', ('L', 'KN'), 'mov w0,#0x12', 'ret',
     ('L', 'Q')] + [t.replace('{N}', '{QN}') for t in TEST] + ['mov w0,#0x17', 'ret', ('L', 'QN'), 'mov w0,#0x18', 'ret']
GA = fwsw.make_gaps2(gapasm)(0x1000000, 0x1400000); labels, code = GA.assemble(C)
new = {}
# Owner 2026-12-10 crash (ObeliskChamber GUEST TRAP, x8 = K, "fault address is not inside lifted code"): Set up lifts only the
# functions it finds from code, so a stub reached only through a vtable word is never lifted. The vtable words stay as they are;
# the two original functions (lifted, 'mov w0, #imm; ret') now start with a direct branch to the stubs instead.
for f, lab in ((0x1a33960, 'K'), (0x1a33a30, 'Q')):
    assert cover(f) is None, hex(f); code[f] = b(f, labels[lab], False)
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('K', 'Q')}, 'words', len(code), 'records', len(new))
