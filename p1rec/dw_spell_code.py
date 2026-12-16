"""Dual Wield: the unit's look also carries its tome's spell (owner 2026-12-15: "Dig deeper for dual wield, weave weapon attack with
tome attack"). With dw_spell_data.py.
Read in main.mem: the unit-look key builder 0x7EC464 (map and battle look requests; x19 unit, x20 request) adds the equipped item's
keys at 0x7EC5A8 (0x7F0E40: its IID hash and アセットフラグ [row+0x1B8], FNV-1 64 via 0x7AC700); 0x7EC960(req, &hash) adds one key.
The battle scene loads the spell set named by the resolved AssetTable 魔法 (0x1090FC0 -> +0x2D60) and the cast clip's Signal_Shoot
plays it (0x10F23C0 -> 0x10D4C70 slot 2).
DWL at 0x7EC5AC ('mov x0, x19', reached after the weapon keys, also from repair_hammer_code.py's HK3): when the unit holds
SID_[e]FW_双持[効果] (skill set +0x6D0, 0x8534F0), the Dual Wield tome (the first of the 30 item slots unit+0x33C with row +0x48 5 or 6, +0x49 1
and uses left from duel_code.py's DPI slot, the one DWD / DWU use) gives the key FNV-1 64('FWDW_' + its アセットフラグ). dw_spell_data.py's rows
[['FWDW_<AID>']] then set 魔法 to that tome's spell. Nothing unit-, class- or map-specific.
Base IPS in place, records bak_dwspell/written.json, own window 0x700000-0x1A00000 (small gaps; far() turns every conditional branch into a skip over b). ORDER: after repair_hammer_code.py and duel_code.py, before the
last skill_limit_code.py."""
from dw_magic import attack_magic
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_dwspell/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
previous = set(json.load(open(WR))) if os.path.exists(WR) else set()
for a in previous: RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
from patch_publish import reserve, publish
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
reserve(gapasm, BP, RECS)
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x7ec5ac, 'mov x0, x19'), (0x7ec5b0, 'bl #0x6d5190'), (0x7ec5a8, 'bl #0x7f0e40'), (0x7ec48c, 'mov x20, x0'),
             (0x7ec960, 'mov x8, x1'), (0x7ec964, 'ldr x1, [x1]'), (0x7f0f0c, 'ldr x0, [x19, #0x1b8]'), (0x7f0f10, 'bl #0x7ac700'),
             (0x7ac718, 'mov x21, #0x2325'), (0x7ac71c, 'mov x20, #0x1b3')):
    chk(a, t)
import re as _re
_INV = {'eq': 'ne', 'ne': 'eq', 'lo': 'hs', 'hs': 'lo', 'hi': 'ls', 'ls': 'hi'}
def far(items):
    o = []
    for n, it in enumerate(items):
        m = isinstance(it, str) and (_re.match(r'b\.(\w+) (\{\w+\})$', it) or _re.match(r'(cbz|cbnz) (\w+),(\{\w+\})$', it) or _re.match(r'(tbz|tbnz) (\w+,#\d+),(\{\w+\})$', it))
        if not m: o.append(it); continue
        sk = '_f%d' % n
        if m.group(1) in ('cbz', 'cbnz', 'tbz', 'tbnz'):
            inv = {'cbz': 'cbnz', 'cbnz': 'cbz', 'tbz': 'tbnz', 'tbnz': 'tbz'}[m.group(1)]
            o += ['%s %s,{%s}' % (inv, m.group(2), sk), 'b ' + m.group(3), ('L', sk)]
        else: o += ['b.%s {%s}' % (_INV[m.group(1)], sk), 'b ' + m.group(2), ('L', sk)]
    return o
# uses left (duel_code.py _LEFT): entry +2 = uses spent, max = row +0x57 x entry +4 low nibble (0 = no durability)
def _LEFT(slot, row, skip):
    return ['ldrb w16,[%s,#0x57]' % row, 'ldr w17,[%s,#4]' % slot, 'and w17,w17,#0xf', 'mul w16,w16,w17', 'cmp w16,#0',
            'csinv w16,w16,wzr,ne', 'ldrb w17,[%s,#2]' % slot, 'cmp w17,w16', 'b.hs {%s}' % skip]
# 2026-12-15: the scan starts at duel_code.py's DPI (the slot of the tome picked in the Dual Wield menu, recorded by DWT, else 0;
#  x21 = unit, keeps x9), so the look's spell is the picked tome's, as DWD / DWU use it. Run duel_code.py first (it writes
#  bak_duel/dpi.json).
DPI = json.load(open('/home/claude/p1rec/bak_duel/dpi.json'))['DPI']
C = [('L', 'DWL'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
     'cbz x19,{DLo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{DLo}'] + mov64(8, fnv('SID_[e]FW_双持[効果]')) + [
     # Both lookup keys are {hash, optional string}. The second key overlaps the first.
     'stp x8,xzr,[sp,#0x40]', 'add x0,sp,#0x48', 'add x1,sp,#0x40', 'bl @0x849560',
     'ldr w1,[sp,#0x48]', 'and w1,w1,#0x7fff', 'cbz w1,{DLo}', 'str w1,[sp,#0x30]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x30', 'bl @0x8534f0',
     'and w0,w0,#1', 'cbz w0,{DLo}',
     'adrp x9,0x2209000', 'ldr x9,[x9,#0x9f8]', 'cbz x9,{DLo}', 'ldr x9,[x9,#0x40]', 'cbz x9,{DLo}', 'mov x21,x19', 'bl @%#x' % DPI,
     ('L', 'DLs'), 'add x13,x19,#0x33c', 'add x13,x13,x10,lsl #3', 'ldrh w12,[x13]', 'cbz w12,{DLn}', 'ldr x14,[x9,x12,lsl #3]', 'cbz x14,{DLn}',
     *attack_magic('x14', 'w15', 'DLn')] + _LEFT('x13', 'x14', 'DLn') + ['b {DLf}',
     ('L', 'DLn'), 'add w10,w10,#1', 'cmp w10,#30', 'b.lo {DLs}', 'b {DLo}',
     ('L', 'DLf'), 'ldr x11,[x14,#0x1b8]', 'cbz x11,{DLo}'] + mov64(12, fnv('FWDW_')) + mov64(13, 0x100000001b3) + [
     ('L', 'DLh'), 'ldrb w15,[x11],#1', 'cbz w15,{DLd}', 'mul x12,x12,x13', 'eor x12,x12,x15', 'b {DLh}',
     ('L', 'DLd'), 'stp x12,xzr,[sp,#0x38]', 'mov x0,x20', 'add x1,sp,#0x38', 'bl @0x7ec960',
     ('L', 'DLo'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'mov x0,x19', 'b @0x7ec5b0']
GA = fwsw.make_gaps2(gapasm)(0x700000, 0x1a00000)
# Reuse still-free spell gaps first. Otherwise freeing unrelated code can
# split a conditional skip across distant gaps and put it out of range.
GA.G.sort(key=lambda a: a + 0x100 not in previous)
labels, code = GA.assemble(far(C))
assert cover(0x7ec5ac) is None
code[0x7ec5ac] = b(0x7ec5ac, labels['DWL'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); publish(BP, cur, RECS, WR, new)
print({k: hex(labels[k]) for k in ('DWL',)}, 'words', len(code))
