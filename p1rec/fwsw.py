"""Original Difficulty uses kind 66. The former kind 65 reader returns OFF for compatibility.

Historical implementation notes follow.
Shared pieces for the one-pack switch hooks (owner 2026-12-03, design/pack_switch_design.md).
The switches are Boons of Salvation (switch_boons.py): kind 65 key 5章以降 = Original Outfits, kind 66 key 6章以降 =
Original Difficulty. A switch is ON when 因果報酬_レベル_<key> >= 1 (bought) and 因果報酬_状態_<key> != 1 (the game's own
ON / OFF test, 0x9EC5AC). Variables are looked up in the store [[0x220AB10]+0x30] with 0x65CD00 and key = FNV-1 64 of the
name (as elite_code.py / orpheus_roam_code.py do); a missing store or variable counts as 'not bought' (switch OFF).
sw_sub(label, key) returns gapasm items for a subroutine: result in w16 (1 = switch ON), every other register x0-x15,
x17, x18, x29, x30 and sp preserved; flags clobbered. Callers must not keep anything in x16."""
OUTFIT, DIFF = '5章以降', '6章以降'
def sw_off(label):   # owner 2026-12-03: the Original Outfits switch is removed (the outfit button replaces it); its readers
    return [('L', label), 'mov w16,#0', 'ret']   # get this stub: always OFF (mod looks), even in saves that bought the boon
def fnv(s):
    h = 0xcbf29ce484222325
    for c in s.encode(): h = ((h * 0x100000001b3) & (2 ** 64 - 1)) ^ c
    return h or 2 ** 64 - 1
def mov64(r, v):
    return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, (v >> s) & 0xffff, s) for s in (16, 32, 48)]
SV = [('x0', 'x1', 0x10), ('x2', 'x3', 0x20), ('x4', 'x5', 0x30), ('x6', 'x7', 0x40), ('x8', 'x9', 0x50), ('x10', 'x11', 0x60),
      ('x12', 'x13', 0x70), ('x14', 'x15', 0x80), ('x17', 'x18', 0x90)]
def sw_sub(label, key):
    L = lambda s: label + s
    look = lambda name, miss: mov64(9, fnv(name)) + [
        'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{%s}' % miss, 'str x9,[sp,#0xa0]', 'str xzr,[sp,#0xa8]',
        'ldr x0,[x8,#0x30]', 'add x1,sp,#0xa0', 'bl @0x65cd00']
    return ([(('L', label)), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp'] + ['stp %s,%s,[sp,#%#x]' % s for s in SV] +
            look('因果報酬_レベル_' + key, L('n')) + ['cbz x0,{%s}' % L('n'), 'ldr w9,[x0,#0x20]', 'cbz w9,{%s}' % L('n')] +
            look('因果報酬_状態_' + key, L('y')) + ['cbz x0,{%s}' % L('y'), 'ldr w9,[x0,#0x20]', 'cmp w9,#1', 'b.eq {%s}' % L('n'),
             ('L', L('y')), 'mov w16,#1', 'b {%s}' % L('o'), ('L', L('n')), 'mov w16,#0', ('L', L('o'))] +
            ['ldp %s,%s,[sp,#%#x]' % s for s in SV] + ['ldp x29,x30,[sp],#0xb0', 'ret'])

# ---- Gaps2: like gapasm.Gaps, but also uses the 5- and 6-word padding gaps (gaps_free.json; free in every IPS under out143
# (gapasm's used()); preceded by ret / retab / b / br, so never executed). Each gap holds len-1 instructions + a chain 'b'.
# Keep a stub inside one 1 MB window (lo, hi) so conditional branches (+-1 MB) reach.
def make_gaps2(gapasm_mod):
    import json, re, struct
    G0 = gapasm_mod.Gaps
    class Gaps2(G0):
        def __init__(s, lo, hi):
            U = gapasm_mod.used(); md, mem = gapasm_mod.md, gapasm_mod.mem
            s.G = []; s.cap = {}
            for a, l in json.load(open('/home/claude/exefs/gaps_free.json')):
                if l >= 5 and lo < a < hi and not any((a + k) in U for k in range(4 * l)) and \
                   next(md.disasm(bytes(mem[a - 4:a]), a - 4)).mnemonic in ('ret', 'retab', 'b', 'br'):
                    s.G.append(a); s.cap[a] = l
            s.G.sort(); s.i = 0
        def assemble(s, items):
            mem, b, adrp, cbz, bcond, asm = gapasm_mod.mem, gapasm_mod.b, gapasm_mod.adrp, gapasm_mod.cbz, gapasm_mod.bcond, gapasm_mod.asm
            COND = gapasm_mod.COND
            seq = []; labels = {}; pend = []; g = None; k = 0; capg = 0
            for it in items:
                if isinstance(it, tuple): pend.append(it[1]); continue
                if g is None or k == capg - 1:
                    ng = s.G[s.i]; s.i += 1
                    if g is not None: seq.append((g + 4 * k, 'b @%#x' % ng))
                    g = ng; k = 0; capg = s.cap[ng]
                a = g + 4 * k; k += 1
                for p_ in pend: labels[p_] = a
                pend = []; seq.append((a, it))
            assert not pend
            out = {}
            for a, t in seq:
                t = re.sub(r'\{(\w+)\}', lambda m: '@%#x' % labels[m.group(1)], t)
                m = re.match(r'(bl?) @(0x[0-9a-f]+)$', t)
                if m: out[a] = b(a, int(m.group(2), 16), m.group(1) == 'bl'); continue
                m = re.match(r'adrp x(\d+),(0x[0-9a-f]+)$', t)
                if m: out[a] = adrp(a, int(m.group(2), 16), int(m.group(1))); continue
                m = re.match(r'(cbz|cbnz) ([wx])(\d+),@(0x[0-9a-f]+)$', t)
                if m:
                    d = int(m.group(4), 16); assert abs(d - a) < 0xff000, (hex(a), t)
                    out[a] = cbz(a, d, int(m.group(3)), m.group(2) == 'x') | (0x01000000 if m.group(1) == 'cbnz' else 0); continue
                m = re.match(r'b\.(\w\w) @(0x[0-9a-f]+)$', t)
                if m:
                    d = int(m.group(2), 16); assert abs(d - a) < 0xff000, (hex(a), t)
                    out[a] = bcond(a, d, COND[m.group(1)]); continue
                out[a] = asm(t)
            for a in out: assert struct.unpack_from('<I', mem, a)[0] == 0, hex(a)
            return labels, out
    return Gaps2

# ---- owner 2026-12-06: Enemy Level Bonus boon (enemy_level_boon.py: kind 68, key 8章以降, rows = levels 1..21, 値 0..20).
ENEMYLV = '8章以降'
def el_sub(label):
    """w16 = the mod's extra Hard enemy levels: not bought / variable missing -> 5 (the old default), else レベル - 1
    (at most 20); 状態 == 1 (OFF) -> 0. Every other register preserved (as sw_sub), flags clobbered."""
    L = lambda s: label + s
    look = lambda name, miss: mov64(9, fnv(name)) + [
        'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{%s}' % miss, 'str x9,[sp,#0xa0]', 'str xzr,[sp,#0xa8]',
        'ldr x0,[x8,#0x30]', 'add x1,sp,#0xa0', 'bl @0x65cd00']
    return ([('L', label), 'stp x29,x30,[sp,#-0xc0]!', 'mov x29,sp'] + ['stp %s,%s,[sp,#%#x]' % s for s in SV] +
            ['mov w9,#5', 'str w9,[sp,#0xb0]'] +
            look('因果報酬_レベル_' + ENEMYLV, L('o')) + ['cbz x0,{%s}' % L('o'), 'ldr w9,[x0,#0x20]', 'cbz w9,{%s}' % L('o'),
             'sub w9,w9,#1', 'cmp w9,#20', 'b.ls {%s}' % L('c'), 'mov w9,#20', ('L', L('c')), 'str w9,[sp,#0xb0]'] +
            look('因果報酬_状態_' + ENEMYLV, L('o')) + ['cbz x0,{%s}' % L('o'), 'ldr w9,[x0,#0x20]', 'cmp w9,#1', 'b.ne {%s}' % L('o'),
             'str wzr,[sp,#0xb0]', ('L', L('o')), 'ldr w16,[sp,#0xb0]'] +
            ['ldp %s,%s,[sp,#%#x]' % s for s in SV] + ['ldp x29,x30,[sp],#0xc0', 'ret'])

# ---- owner 2026-12-08: Enemy HP x1.5 boon (enemy_hp_boon.py: kind 69, key 9章以降).
ENEMYHP = '9章以降'
def off_sub(label, key):
    """w16 = 1 only when 因果報酬_状態_<key> == 1 (bought and switched OFF); never bought / variable missing / ON -> 0.
    Every other register preserved (as sw_sub), flags clobbered."""
    L = lambda s: label + s
    return ([('L', label), 'stp x29,x30,[sp,#-0xc0]!', 'mov x29,sp'] + ['stp %s,%s,[sp,#%#x]' % s for s in SV] + ['str wzr,[sp,#0xb0]'] +
            mov64(9, fnv('因果報酬_状態_' + key)) + ['adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{%s}' % L('o'), 'str x9,[sp,#0xa0]',
             'str xzr,[sp,#0xa8]', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0xa0', 'bl @0x65cd00', 'cbz x0,{%s}' % L('o'), 'ldr w9,[x0,#0x20]',
             'cmp w9,#1', 'b.ne {%s}' % L('o'), 'str w9,[sp,#0xb0]', ('L', L('o')), 'ldr w16,[sp,#0xb0]'] +
            ['ldp %s,%s,[sp,#%#x]' % s for s in SV] + ['ldp x29,x30,[sp],#0xc0', 'ret'])
