"""Owner 2026-12-08: in Part 2 the certification exam and reclass views only have three class rows; add Master and Divine
the same way as in Part 1 (NG+).
Both menus take their rows from 0x96C600 (highest 兵種_表示_* that is set; no Part test). Those switches are only written by
the hub stub (orpheus_roam_code.py, inside the random free-roam placement) and by the rows' Variable.bin 条件.
Patch (base IPS, in place, records in bak_part2rows/written.json): 0x96C610 'mov w0, #0x19' (after the prologue) -> b S.
S, only in Part 2 ([0x220AB10]+0x3C == 2) and only while 兵種_表示_最上 or 兵種_表示_神将 is 0: when FW_周回 is set, or both
兵種_許可_最上 / 神将 are set, or the hub stub's own NG+ test holds (Elite Enemies boon and Clear Data Carry-Over boon owned and
not off, a non-empty route-clear roster in slots 1-9; this case also writes FW_周回 = 1), it writes 1 to 兵種_許可_最上 / 神将 and
兵種_表示_最上 / 神将. Then the replaced instruction runs and the function goes on. Parts 1 and 3 are unchanged.
Preview models: classchange_preview_code.py's five records already drop the 'Part == 3' test, so they cover Part 2.
Order: re-run after any script that rebuilds the base IPS from an older backup. Idempotent."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_part2rows/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
def rd(f):
    d = open(f, 'rb').read(); r = {}; p = 5
    while d[p:p + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', d, p); p += 6; r[a] = d[p:p + n]; p += n
    return r
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
RECS = rd(BP)
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
wr(RECS); BEFORE = dict(RECS)
def cover(addr): return next((a for a, v in RECS.items() if a < addr + 0x104 and addr + 0x100 < a + len(v)), None)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
HOOK = 0x96c610
chk(0x96c600, 'pacibsp'); chk(0x96c604, 'stp x29, x30, [sp, #-0x20]!'); chk(0x96c608, 'stp x20, x19, [sp, #0x10]')
chk(HOOK, 'mov w0, #0x19'); chk(0x96c614, 'bl #0x9b0840'); assert cover(HOOK) is None
for a in (0x16e99f8, 0x16e9e64, 0x16ea024, 0x16eae18, 0x149c0bc, 0x96c580, 0x96c5c0): assert RECS.get(a + 0x100) == bytes.fromhex('1f2003d5'), hex(a)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & (2 ** 64 - 1)) ^ c
    return h
def m64(v): return ['movz x1,#%#x' % (v & 0xffff)] + ['movk x1,#%#x,lsl #%d' % ((v >> s) & 0xffff, s) for s in (16, 32, 48)]
def get(n): return m64(fnv(n)) + ['bl {V}']
def put(n): return m64(fnv(n)) + ['bl {W}']
def boon(ch): return get('因果報酬_レベル_' + ch) + ['cbz w0,{out}'] + get('因果報酬_状態_' + ch) + ['cmp w0,#1', 'b.eq {out}']
items = [('L', 'S'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{end}', 'ldr w9,[x8,#0x3c]', 'cmp w9,#2', 'b.ne {end}'] + \
  get('兵種_表示_最上') + ['cbz w0,{t}'] + get('兵種_表示_神将') + ['cbnz w0,{end}', ('L', 't')] + \
  get('FW_周回') + ['cbnz w0,{set}'] + get('兵種_許可_最上') + ['cbz w0,{ng}'] + get('兵種_許可_神将') + ['cbnz w0,{set}', ('L', 'ng')] + \
  boon('3章以降') + boon('4章以降') + [
  'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{out}', 'mov w15,#1',
  ('L', 'cl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {yes}',
  'add w15,w15,#1', 'cmp w15,#9', 'b.ls {cl}', ('L', 'out'), 'b {end}', ('L', 'yes')] + put('FW_周回') + [('L', 'set')] + \
  put('兵種_許可_最上') + put('兵種_許可_神将') + put('兵種_表示_最上') + put('兵種_表示_神将') + [
  ('L', 'end'), 'mov w0,#0x19', 'b @0x96c614',
  # V: value of the variable with hash x1 (0 when missing); W: writes 1 to it. The store pointer was tested above.
  ('L', 'V'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl {F}', 'cbz x0,{Vo}', 'ldr w0,[x0,#0x20]', ('L', 'Vo'), 'ldp x29,x30,[sp],#0x20', 'ret',
  ('L', 'W'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl {F}', 'cbz x0,{Wo}', 'mov w8,#1', 'str w8,[x0,#0x20]', ('L', 'Wo'), 'ldp x29,x30,[sp],#0x20', 'ret',
  ('L', 'F'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x1,[sp,#0x10]', 'str xzr,[sp,#0x18]', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]',
  'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'ldp x29,x30,[sp],#0x20', 'ret']
sys.path.insert(0, '/home/claude/p1rec')
import gapasm, fwsw      # 5 / 6-word gaps (the 7-word ones are nearly used up); first window with enough room
for lo in range(0x700000, 0x1a00000, 0x80000):
    try: labels, code = fwsw.make_gaps2(gapasm)(lo, lo + 0xe0000).assemble(items); break
    except (IndexError, StopIteration): pass
code[HOOK] = b(HOOK, labels['S'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = struct.pack('<I', x)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
now = rd(BP); assert all(now[a] == v for a, v in BEFORE.items()) and set(now) - set(BEFORE) == set(new)
print('stub', hex(labels['S']), 'words', len(code), 'records', len(BEFORE), '->', len(now))
if '-v' in sys.argv: show(code, labels['S'], 260)
