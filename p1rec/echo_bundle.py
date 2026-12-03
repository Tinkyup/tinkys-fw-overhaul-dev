"""Code patch 'Echo Bundles': a shop / exchange purchase puts the bought item straight into the bag with
0x8A25C0(store, item, count, result) and skips the game's item-gain routine 0x8B75A0, which is where a Magic Echo
Rock / Stone (use 23) is turned into 変換数 Magic Echo Shards (変換先). So a rock bought from a seller stays a rock.
The patch replaces the three purchase calls `bl 0x8a25c0` (0x189DDBC, 0x189EC80, 0x18A4700 - the three routines that
book the 買い物消費金額 record) with a call to a small ordinary function (own frame, no saved register used):
if the item is kind 14, use 23, has a 変換先 and 変換数 > 0, it calls 0x8A25C0 with the target item (built the way
0x8B75A0 builds it: index, 0, 0, count field 1) and count x 変換数; any other item goes to 0x8A25C0 unchanged.
The result structure (x8) is passed through, so the seller charges the price as for any purchase."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Echo Bundles'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITES = [0x189ddbc, 0x189ec80, 0x18a4700, 0x8aaad0]   # 0x8AAAD0: the exchange menu's purchase (ShopMenuItem_Trade 0x1733C70 -> 0x8AA800)
for s in SITES: chk(s, 'bl #0x8a25c0')
# the game's own conversion, which the function mirrors
chk(0x8b75bc, 'ldrh w8, [x1]'); chk(0x8b75dc, 'ldrb w10, [x8, #0x49]'); chk(0x8b75e0, 'cmp w10, #0x17'); chk(0x8b75e8, 'ldr x10, [x8, #0x160]')
chk(0x8b75ec, 'mov x11, #0x100000000'); chk(0x8b75f8, 'ldrh w22, [x10, #0x10]'); chk(0x8b7600, 'strh w22, [x29, #0x18]'); chk(0x8b7698, 'ldrb w20, [x8, #0x168]')
# item table access as in 0x8A25C0 itself
chk(0x1733d40, 'bl #0x8aa800'); chk(0x1733f70, 'bl #0x8aa800'); chk(0x8aaabc, 'mov w2, #1'); chk(0x8aaad8, 'bl #0x8aa0a0')
chk(0x1967404, 'ldr w10, [x8, #0x50]') if False else None
chk(0x9d0514, 'ldr w9, [x8, #0x50]'); chk(0x9d0490, 'mov w25, #0x869f'); chk(0x9d04a4, 'movk w25, #1, lsl #16'); chk(0x9d0528, 'str w9, [x8, #0x50]'); chk(0x189ddd4, 'ldr w9, [x8, #0x48]')
chk(0x8a2db4, 'adrp x8, #0x1b90000'); chk(0x8a2db8, 'add x8, x8, #0xf41')
chk(0x8a25c4, 'sub sp, sp, #0xd0'); chk(0x8a25e4, 'ldrh w10, [x1]'); chk(0x8a2614, 'ldr x9, [x9, x10, lsl #3]'); chk(0x8a261c, 'ldrb w13, [x9, #0x48]')
items = ['stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
         'ldrh w9,[x1]', 'cbz x9,{call}',
         'adrp x10,0x216a000', 'ldr x10,[x10,#0x8b8]', 'ldr x10,[x10]', 'ldr x10,[x10,#0x40]', 'ldr x11,[x10,x9,lsl #3]', 'cbz x11,{call}',
         'ldrb w12,[x11,#0x48]', 'cmp w12,#14', 'b.ne {call}',
         'ldrb w12,[x11,#0x49]', 'cmp w12,#23', 'b.ne {call}',
         'ldrb w12,[x11,#0x168]', 'cbz w12,{call}',
         'ldr x13,[x11,#0x160]', 'cbz x13,{karma}',
         'ldrh w13,[x13,#0x10]', 'cbz w13,{call}',
         'mov x14,#0x100000000', 'orr x14,x14,x13', 'str x14,[sp,#0x10]',
         'mul w2,w2,w12', 'add x1,sp,#0x10',
         ('L', 'call'), 'bl @0x8a25c0',
         ('L', 'out'), 'ldp x29,x30,[sp],#0x20', 'ret',
         # carrier without a target item: count x 変換数 karma shards ([[0x220AB10]+0x50], capped at 99999 as the
         # game does at 0x1967414), nothing is stored; the result says 'stored in slot 0' so the seller takes the price
         ('L', 'karma'), 'adrp x9,0x220a000', 'ldr x9,[x9,#0xb10]', 'cbz x9,{call}',
         'ldr w10,[x9,#0x50]', 'mul w13,w2,w12', 'add w10,w10,w13', 'bic w10,w10,w10,asr #31',
         'mov w13,#0x869f', 'movk w13,#1,lsl #16', 'cmp w10,w13', 'csel w10,w10,w13,lt', 'str w10,[x9,#0x50]',
         'adrp x9,0x1b90000', 'ldrb w9,[x9,#0xf41]', 'strb w9,[x8]', 'str wzr,[x8,#4]', 'b {out}']
# 'Is there room for this item' (0x8A4680(item): 1 = room, 0 = full). A rock is a one-per-slot item for that test,
# so with a full item store the line was greyed out as 'full' although shards stack. The seven shop-side calls go
# through a second small function that asks the question about the target item (the shard) instead.
ROOM = [0x8aa6a8, 0x189cec0, 0x189d134, 0x189dc34, 0x189e77c, 0x189f82c, 0x189f9c4]
for s_ in ROOM: chk(s_, 'bl #0x8a4680')
chk(0x8a4694, 'ldrh w8, [x0]'); chk(0x8a469c, 'ldrb w9, [x0, #3]'); chk(0x189cec4, 'tbz w0, #0, #0x189cedc')
items2 = ['stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
          'ldrh w9,[x0]', 'cbz x9,{call2}',
          'adrp x10,0x216a000', 'ldr x10,[x10,#0x8b8]', 'ldr x10,[x10]', 'ldr x10,[x10,#0x40]', 'ldr x11,[x10,x9,lsl #3]', 'cbz x11,{call2}',
          'ldrb w12,[x11,#0x48]', 'cmp w12,#14', 'b.ne {call2}',
          'ldrb w12,[x11,#0x49]', 'cmp w12,#23', 'b.ne {call2}',
          'ldrb w12,[x11,#0x168]', 'cbz w12,{call2}',
          'ldr x13,[x11,#0x160]', 'cbz x13,{room}',
          'ldrh w13,[x13,#0x10]', 'cbz w13,{call2}',
          'mov x14,#0x100000000', 'orr x14,x14,x13', 'str x14,[sp,#0x10]', 'add x0,sp,#0x10',
          ('L', 'call2'), 'bl @0x8a4680',
          ('L', 'out2'), 'ldp x29,x30,[sp],#0x20', 'ret',
          ('L', 'room'), 'mov w0,#1', 'b {out2}']     # karma carrier: always room
G = Gaps(0x800000, 0x900000)
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
n1 = G.i; labels2, code2 = G.assemble(items2); START2 = G.G[n1]
assert not set(code) & set(code2); code.update(code2)
for s_ in ROOM:
    code[s_] = b(s_, START2, True)
    i = next(md.disasm(struct.pack('<I', code[s_]), s_)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START2
for s in SITES:
    code[s] = b(s, START, True)
    i = next(md.disasm(struct.pack('<I', code[s]), s)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0, 'at', hex(START))
for a in sorted(k for k in code if k not in SITES and k not in ROOM):
    i = next(md.disasm(struct.pack('<I', code[a]), a)); print('%08x  %s %s' % (a, i.mnemonic, i.op_str))
