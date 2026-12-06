"""Owner 2026-12-04 (prestige row 27, Simon: "always triggers once per map at any HP"). Close Call / Divine Protection
are effect 23 (効果). Their only handler is case 23 of the effect switch in 0x7A3020 (jump table 0x1B78B4C, 16-bit,
effects 9..51; the other effect switch at 0x781D00 sends 23 to its default):
  0x7A3194 ldr w9,[x28,#0x78] (damage) / ldr w8,[x28,#0x60] (HP) / mov w0,wzr / cmp w9,w8 / b.lt out (not lethal)
  0x7A31A8 cmp w8,#2 / b.lt out   <- the hard-coded "HP >= 2" (Close Call's text argument '2')
  0x7A31B0 sub w8,w8,#1 / str w8,[x28,#0x78] (damage = HP - 1) / b 0x7A3888;  out = 0x7A3C20 (epilogue, returns w0 = 0).
Patch: 0x7A31A8 -> b ST. ST: HP >= 2 -> 0x7A31B0 (the game's path). HP == 1 and the skill being run has the marker
配置確率 (+0x27A, 0 on every skill; 0xED = display rows, 0xEE = the Charge pack) == 0xEF -> 0x7A31B0 (damage = 0, the
unit stays at 1 HP); else -> 0x7A3C20 as the game. The skill is read as 0x7A3888 does: [x27] & 0xFFF -> skill table
[0x22099F0]+0x40. w9 / x10 are reloaded before use on both exits (0x7A3888 loads x8-x11; 0x7A3C20 is the epilogue).
Data: SID_FW_P_死にそびれ 配置確率 = 0xEF (prestige_data.py); 0xF1 = Lyrah's dragon survive (see below). Without this patch the marker does nothing.
Base IPS, in place, records in p1rec/bak_closecall/written.json (first-run IPS backup base.ips). In-place script: run it
again after any script that rebuilds the IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_closecall/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
HK, OK, OUT = 0x7a31a8, 0x7a31b0, 0x7a3c20
for a, t in ((0x7a30ac, 'ldrb w9, [x8, #0xfa]'), (0x7a30b0, 'sub w9, w9, #9'), (0x7a30c8, 'ldrh w12, [x10, x9, lsl #1]'),
             (0x7a3194, 'ldr w9, [x28, #0x78]'), (0x7a3198, 'ldr w8, [x28, #0x60]'), (0x7a319c, 'mov w0, wzr'), (0x7a31a0, 'cmp w9, w8'),
             (0x7a31a4, 'b.lt #0x7a3c20'), (HK, 'cmp w8, #2'), (0x7a31ac, 'b.lt #0x7a3c20'), (OK, 'sub w8, w8, #1'),
             (0x7a31b4, 'str w8, [x28, #0x78]'), (0x7a31b8, 'b #0x7a3888'), (0x7a3888, 'adrp x10, #0x216a000'), (0x7a388c, 'ldr w8, [x27]'),
             (0x7a3894, 'and x9, x8, #0xfff'), (OUT, 'ldp x20, x19, [sp, #0xa0]'), (0x7a3048, 'mov x27, x1')):
    chk(a, t)
assert struct.unpack_from('<H', mem, 0x1b78b4c + 2 * (23 - 9))[0] * 4 + 0x7a30d4 == 0x7a3194
assert cover(HK) is None
# Owner 2026-12-06 (Lyrah's dragon form, lyrah_dragon_data.py): marker 0xF1 (SID_[e]FW_Lyrah_竜化守り, only on PID_FW_ライラー)
# survives at any HP >= 1 while she has not transformed on this map: variable FW_ライラー竜化 (stamp of the phase check where
# she transformed, beckon_code.py part 4) == 0, or greater than now (turn * 16 + phase * 2: only after Fortuna's rewind to
# before the transform). Else no effect. The variable lookup is a call (0x65CD00(map [[0x220AB10]+0x30], &hash), as
# beckon_code.py VG), so x0-x18 and x30 are saved around it; float registers in 0x7A3020 are temporaries of other cases.
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
VL = fnv('FW_ライラー竜化')
it = [('L', 'ST'), 'cmp w8,#1', 'b.lt {out}', 'mov w9,#0',
      'ldr w11,[x27]', 'and x11,x11,#0xfff', 'adrp x10,0x2209000', 'ldr x10,[x10,#0x9f0]', 'ldr x10,[x10,#0x40]',
      'ldr x10,[x10,x11,lsl #3]', 'cbz x10,{nm}', 'ldrb w9,[x10,#0x27a]',
      ('L', 'nm'), 'cmp w9,#0xf1', 'b.eq {ly}', 'cmp w8,#2', 'b.ge {ok}', 'cmp w9,#0xef', 'b.eq {ok}', 'b {out}',
      ('L', 'ly'), 'sub sp,sp,#0xb0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + [
      'stp x18,x30,[sp,#0x90]', 'str wzr,[sp,#0xa8]']
for k in range(4):
    w = (VL >> (16 * k)) & 0xffff; it.append(('movz x9,#%#x' % w) if k == 0 else ('movk x9,#%#x,lsl #%d' % (w, 16 * k)))
it += ['str x9,[sp,#0xa0]', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{rs}', 'ldr x0,[x8,#0x30]', 'cbz x0,{rs}',
       'add x1,sp,#0xa0', 'bl @0x65cd00', 'cbz x0,{rs}', 'ldr w9,[x0,#0x20]', 'cbz w9,{al}',
       'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{rs}', 'ldrb w10,[x8,#0x18]', 'ldrh w11,[x8,#0x1a]',
       'lsl w11,w11,#4', 'add w11,w11,w10,lsl #1', 'cmp w9,w11', 'b.ls {rs}',
       ('L', 'al'), 'mov w9,#1', 'str w9,[sp,#0xa8]',
       ('L', 'rs')] + ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + [
       'ldp x18,x30,[sp,#0x90]', 'ldr w9,[sp,#0xa8]', 'add sp,sp,#0xb0', 'cbnz w9,{ok}', 'b {out}',
      ('L', 'ok'), 'b @%#x' % OK, ('L', 'out'), 'b @%#x' % OUT]
chk(0x65cd00, 'ldr x8, [x1]')
sys.path.insert(0, '/home/claude/p1rec'); import gapasm, fwsw
G = fwsw.make_gaps2(gapasm)(0x1700000, 0x1a00000)   # 2026-12-06: the Lyrah gate made the stub 84 words; whole free gaps (fwsw.make_gaps2)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['ST'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(labels['ST']), 'words', len(new))
show(code, labels['ST'], 30)
