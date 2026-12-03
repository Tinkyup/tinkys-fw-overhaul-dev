"""Shared pieces for the one-pack switch hooks (owner 2026-12-03, design/pack_switch_design.md).
The switches are Boons of Salvation (switch_boons.py): kind 65 key 5章以降 = Original Outfits, kind 66 key 6章以降 =
Original Difficulty. A switch is ON when 因果報酬_レベル_<key> >= 1 (bought) and 因果報酬_状態_<key> != 1 (the game's own
ON / OFF test, 0x9EC5AC). Variables are looked up in the store [[0x220AB10]+0x30] with 0x65CD00 and key = FNV-1 64 of the
name (as elite_code.py / orpheus_roam_code.py do); a missing store or variable counts as 'not bought' (switch OFF).
sw_sub(label, key) returns gapasm items for a subroutine: result in w16 (1 = switch ON), every other register x0-x15,
x17, x18, x29, x30 and sp preserved; flags clobbered. Callers must not keep anything in x16."""
OUTFIT, DIFF = '5章以降', '6章以降'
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
