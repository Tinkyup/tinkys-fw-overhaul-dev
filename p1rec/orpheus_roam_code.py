"""Owner 2026-12-01: Orpheus (not yet joined) still showed his normal look walking in Dagsion.
Traced: his look only turns to data form through the asset flag SID_電子兵 of his own hub row (Hub_000 配置
オルフェウス_FW, Fridays, '!キャラ配置済'). On other days the game's random free-roam placement (0xFB15C0, per-character
check 0xFB3D60 called at 0xFB6950, already redirected by roam_switch_code.py to its stub 0xC01BE4) places him first
without any asset flag, and his row is skipped. The [AID_オルフェウス, 拠点, ...] rows did not help: placed NPCs get
their tags from 0x114DAA0, which adds 拠点 only when 0x11B68C0() == 1 (not shown to hold for them).
Patch (base IPS, in place, records in bak_orproam/written.json): 0xFB6950 -> new pre-stub. If the character is
PID_オルフェウス (FNV-1 64 of the PID, the game's 0x7AC700) and not on the player side (army lookup 0x6EC820, mask 0xF1,
as the roam stub does), the random placement skips him (returns 0); otherwise the existing roam stub 0xC01BE4 runs
unchanged. Once he has joined, random placement takes him again and his own row is skipped (normal look).
NG+ flag (owner 2026-12-02, Solel / Lyrah NG+ recruits): the stub first writes the variable FW_周回 (Variable.bin) = the
rival code's NG+ test E (Elite Enemies boon 因果報酬_レベル_3章以降 >= 1, 因果報酬_状態_3章以降 != 1, a non-empty route-clear
roster in slots 1-9). Random placement runs before the fixed hub rows (their !キャラ配置済 sees its result), so the
rows フラグチェック FW_周回 read the value of this hub load.
When the NG+ test holds it also sets 兵種_許可_最上 and 兵種_許可_神将 to 1 (master / divine classes in Part 1; owner 2026-12-02).
It also sets 兵種_表示_最上 / 兵種_表示_神将 to 1: the class-change and exam menus show a rank tab only up to the highest
兵種_表示_* that is set (0x96C600; ClassChangeJobMenu 0x16E8914, tab test 0x16EA8B0).
Owner 2026-12-02 "you can make him roam": Orpheus is no longer blocked; the branch only writes FW_オルフェウス電子 and then
runs the roam-gate stub (his recruit boon + Grand Festival), and his fixed hub row is off (orpheus_hubrow_off.py).
Orpheus branch also writes FW_オルフェウス電子 = 1 / 0 (not / on the player side) for the AssetTable keyword rows.
Owner 2026-12-03 (data-form model, normal talk portrait): when that write changes the value, the stub also clears the AssetTable
resolver's result cache (the game's own clear block in 0x719020), so no look resolved with the old value is reused."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_orproam/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'; HK = BK + 'hook_orig.json'
HOOK = 0xfb6950; OLD = 0xc01be4
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
ra = cover(HOOK); assert ra is not None, 'roam_switch hook record missing'
if os.path.exists(HK): RECS[ra][HOOK + 0x100 - ra:HOOK + 0x104 - ra] = bytes.fromhex(json.load(open(HK)))
else: json.dump(bytes(RECS[ra][HOOK + 0x100 - ra:HOOK + 0x104 - ra]).hex(), open(HK, 'w'))
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *          # memory image now = IPS without this patch's stub
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h or 0xFFFFFFFFFFFFFFFF
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
hw = bytes(RECS[ra][HOOK + 0x100 - ra:HOOK + 0x104 - ra]); i = next(md.disasm(hw, HOOK)); assert (i.mnemonic, i.op_str) == ('bl', '#0x%x' % OLD), (i.mnemonic, i.op_str)
i = next(md.disasm(bytes(mem[HOOK + 4:HOOK + 8]), HOOK + 4)); assert i.mnemonic == 'tbz', i.mnemonic
try:
    G = Gaps(0x1700000, 0x1800000)
finally:
    # Never leave a stripped IPS if allocation or assembly fails.
    open(BP,'wb').write(cur)
items = [('L', 'S'),
 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'str x4,[sp,#0x30]',
 'bl {NG}', 'str w0,[sp,#0x38]', 'ldp x0,x1,[sp,#0x10]', 'ldp x2,x3,[sp,#0x20]', 'ldr x4,[sp,#0x30]',
 'cbz x1,{go}', 'ldr x0,[x1,#8]', 'cbz x0,{go}', 'bl @0x7ac700'] + mov64(9, fnv('PID_オルフェウス')) + [
 'cmp x0,x9', 'b.ne {slq}',
 'mov w8,#0xf1', 'str w8,[sp,#0x40]', 'add x0,sp,#0x18', 'add x1,sp,#0x40', 'bl @0x6ec820',
 'cmp x0,#0', 'cset w0,eq', 'bl {WV}', 'b {go}',   # owner 2026-12-02 "you can make him roam": no longer blocked
 ('L', 'go'), 'ldp x0,x1,[sp,#0x10]', 'ldp x2,x3,[sp,#0x20]', 'ldr x4,[sp,#0x30]', 'ldp x29,x30,[sp],#0x50', 'b @%#x' % OLD]
LV, ST = fnv('因果報酬_レベル_3章以降'), fnv('因果報酬_状態_3章以降')
E = [('L', 'E'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Eno}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Eno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Eno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Ecd}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Eno}',
     ('L', 'Ecd'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{Eno}', 'mov w15,#1',
     ('L', 'Ecl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {Eyes}',
     'add w15,w15,#1', 'cmp w15,#9', 'b.ls {Ecl}',
     ('L', 'Eno'), 'mov w0,#0', 'b {Eout}', ('L', 'Eyes'), 'mov w0,#1', ('L', 'Eout'), 'ldp x29,x30,[sp],#0x20', 'ret']
# owner 2026-12-02 "both should be on": FW_周回 also needs the Clear Data Carry-Over boon (因果報酬_レベル_4章以降 >= 1,
# 因果報酬_状態_4章以降 != 1; the same test cleardata_carry.py's 'cdata' uses). Test E itself (Elite features) unchanged.
CLV, CST = fnv('因果報酬_レベル_4章以降'), fnv('因果報酬_状態_4章以降')
C = [('L', 'C'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Cno}'] + mov64(9, CLV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Cno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Cno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, CST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Cyes}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Cno}',
     ('L', 'Cyes'), 'mov w0,#1', 'b {Cout}', ('L', 'Cno'), 'mov w0,#0', ('L', 'Cout'), 'ldp x29,x30,[sp],#0x20', 'ret']
def _lv_defaults():
    from isfile import IsFile
    from isschema import Schema
    from dump import cell
    K = IsFile(open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin', 'rb').read()); Sc = Schema(K)
    i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']
    assert [f[0] for f in Fd[:2]] == ['変数名', '初期値']
    v = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): cell(K, i['rows'] + tt['rs'] * r, Fd[1]) for r in range(i['count'])}
    out = [(n, v[n]) for n in ('兵種_レベル_下級', '兵種_レベル_中級', '兵種_レベル_上級', '兵種_レベル_最上', '兵種_レベル_神将')]
    assert all(0 <= d < 0x10000 for n, d in out), out
    return out
for _p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33'):
    if _p not in sys.path: sys.path.append(_p)
LV = _lv_defaults(); print('level defaults', LV)
# the rank table the readers use: rank 1..5 -> registry 0x23..0x27, whose names are these variables (0x9B0C6C-0x9B0CE4)
assert struct.unpack_from('<5I', mem, 0x1b70cc0) == (0x23, 0x24, 0x25, 0x26, 0x27)
NG = [('L', 'NG'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl {E}', 'cbz w0,{NGs}', 'bl {C}', ('L', 'NGs'), 'str w0,[sp,#0x18]',
      'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{NGo}'] + mov64(9, fnv('FW_周回')) + ['str x9,[sp,#0x10]',
      'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{NGo}', 'ldr w8,[sp,#0x18]', 'str w8,[x0,#0x20]',
      ('L', 'NGo'), 'ldr w0,[sp,#0x18]', 'eor w0,w0,#1'] + mov64(1, fnv('FW_非周回')) + ['bl {WN}',
      # owner 2026-12-03 "In NG+, remove the level requirements for all class certification exams": every reader of the
      # exam / class level requirement takes the value of 兵種_レベル_下級..神将 (rank table 0x1B70CC0 -> registry 0x9B0840 ->
      # variable +0x20; 0x676B50, 0x6E68A0, 0x15BBBF4). NG+ -> 1, otherwise the Variable.bin 初期値, written at every hub load.
      ] + sum([['ldr w8,[sp,#0x18]', 'mov w0,#%d' % d, 'mov w9,#%d' % min(d, 1), 'cmp w8,#0', 'csel w0,w0,w9,eq'] + mov64(1, fnv(n)) + ['bl {WN}']
               for n, d in LV], []) + [
      # owner 2026-12-02: with NG+ active, master and divine classes open in Part 1: 兵種_許可_最上 / 兵種_許可_神将 = 1
      # (the game's own permission variables; 兵種_表示_最上 / 神将 follow them through their Variable.bin 条件). Never cleared.
      'ldr w0,[sp,#0x18]', 'cbz w0,{NGr}', 'mov w0,#1'] + mov64(1, fnv('兵種_許可_最上')) + ['bl {WN}', 'mov w0,#1'] + mov64(1, fnv('兵種_許可_神将')) + ['bl {WN}',
      # owner 2026-12-02 (tabs still missing): the class menu's tabs read 兵種_表示_* (0x96C600), so set those too
      'mov w0,#1'] + mov64(1, fnv('兵種_表示_最上')) + ['bl {WN}', 'mov w0,#1'] + mov64(1, fnv('兵種_表示_神将')) + ['bl {WN}',
      ('L', 'NGr'), 'ldr w0,[sp,#0x18]', 'ldp x29,x30,[sp],#0x20', 'ret']
# owner 2026-12-02: FW_オルフェウス電子 = 1 while Orpheus is not on the player side (AssetTable keyword rows, orpheus_keyword.py)
WV = [('L', 'WV'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w0,[sp,#0x18]',
      'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{WVo}'] + mov64(9, fnv('FW_オルフェウス電子')) + ['str x9,[sp,#0x10]',
      'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{WVo}', 'ldr w8,[sp,#0x18]',
      'ldr w9,[x0,#0x20]', 'str w8,[x0,#0x20]', 'cmp w8,w9', 'b.eq {WVo}', 'bl {CLR}',
      ('L', 'WVo'), 'ldp x29,x30,[sp],#0x20', 'ret']
# owner 2026-12-03 (data-form model but normal talk portrait): the AssetTable resolver 0x7ECE40 caches the matched row list per
# key set (FNV-1 of the sorted keys, map 0x2219E30); variable conditions are only tested when an entry is built. The game
# clears that cache in 0x719020 (game-mode change, block 0x7191C8-0x719314) and on AssetTable load. CLR = that block, entered
# with 0x719020's own frame (same prologue) and w20 = 0, so it returns through 0x719020's epilogue (0x71904C) to the caller.
assert [(lambda i: (i.mnemonic + ' ' + i.op_str).strip())(next(md.disasm(bytes(mem[a:a + 4]), a))) for a in (0x719020, 0x7191c8, 0x71904c, 0x719060, 0x719314)] == \
    ['pacibsp', 'adrp x21, #0x2219000', 'ldp x20, x19, [sp, #0x40]', 'retab', 'str xzr, [x21, #0xe48]']
CLR = [('L', 'CLR'), 'pacibsp', 'stp x29,x30,[sp,#-0x50]!', 'str x25,[sp,#0x10]', 'stp x24,x23,[sp,#0x20]', 'stp x22,x21,[sp,#0x30]',
       'stp x20,x19,[sp,#0x40]', 'mov x29,sp', 'mov w20,#0', 'b @0x7191c8']
# owner 2026-12-02: Solel / Lyrah are not placed by the random free-roam placement unless FW_周回 is set (or they are in the army)
# Before recruitment Lind may only use the gated Part 3 fixed placement.
# After recruitment keep his normal army activities even if a boon is toggled.
SL = [('L', 'slq')] + mov64(9, fnv('PID_FW_リンド')) + [
      'cmp x0,x9', 'b.ne {sls}', 'mov w8,#0xf1', 'str w8,[sp,#0x40]',
      'add x0,sp,#0x18', 'add x1,sp,#0x40', 'bl @0x6ec820', 'cbnz x0,{go}', 'b {slno}',
      ('L','sls')] + mov64(9, fnv('PID_ソレル')) + ['cmp x0,x9', 'b.eq {slc}'] + mov64(9, fnv('PID_FW_ライラー')) + ['cmp x0,x9', 'b.ne {go}',
      ('L', 'slc'), 'mov w8,#0xf1', 'str w8,[sp,#0x40]', 'add x0,sp,#0x18', 'add x1,sp,#0x40', 'bl @0x6ec820', 'cbnz x0,{go}',
      'ldr w8,[sp,#0x38]', 'cbnz w8,{go}',
      ('L', 'slno'), 'ldp x29,x30,[sp],#0x50', 'mov w0,#0', 'ret']
# FW_非周回 = 1 - FW_周回 (Reliance スカウト終了フラグ of Solel / Lyrah: set -> Not Recruitable)
WN = [('L', 'WN'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w0,[sp,#0x18]', 'str x1,[sp,#0x10]',
      'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{WNo}',
      'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{WNo}', 'ldr w8,[sp,#0x18]', 'str w8,[x0,#0x20]',
      ('L', 'WNo'), 'ldp x29,x30,[sp],#0x20', 'ret']
items = items + NG + E + C + WV + CLR + SL + WN
labels, code = G.assemble(items)
w = b(HOOK, labels['S'], True)
RECS[ra][HOOK + 0x100 - ra:HOOK + 0x104 - ra] = struct.pack('<I', w)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(x if isinstance(x, bytes) else struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub at', hex(labels['S']), 'words', len(code))
