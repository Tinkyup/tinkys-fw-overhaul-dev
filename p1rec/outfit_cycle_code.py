"""For current part selection, see the later updates below and the FT routine.

Historical implementation notes follow.
Owner 2026-12-03 (per-unit outfit choice; design/outfit_toggle_design.md; owner: class / exam screen button, cutscenes keep
the game's looks, build the cycle now, alternate looks later from the owner's list). The game's saved per-person variable
衣装_<name> (hash at person ext+0x570, built by the Person loader 0x687A30) selects: 0 auto, 1 class outfit (兵種優先, no
デフォルト衣装), 2 own outfit (固有優先 + デフォルト衣装) (person look keys 0x7EFF6C-0x7F0160). New values:
  3 = own outfit, Part 1-2 look;  4 = own outfit, Part 3 (timeskip) look.
(1) 0x7EFFB8 'ldrb w8, [x0, #0x20]' -> b MV: values 3 / 4 take the value-2 path (w8 = 2), then 0x7EFFBC.
(2) Per-unit timeskip key: 0x7F0164 'ldr w8, [x22, #0xe2c]' (reached on every path through the block) -> b FT: v = the
    person's 衣装 value (0 when the person has none, the variable is missing, or 衣装_着せ替え無効 (registry 0x28) is set, as
    the game's block does); while an event runs ([0x2273900] != 0, the game's own test before adding デモ in 0x114DAA0)
    v 3 / 4 count as 2 (cutscenes keep the game's looks; inferred that 3D cutscenes set it). The person key FWT3 is added
    when v == 4, or v != 3 and (Original Outfits OFF or Part == 3), with the game's insertion sequence (copy of AK,
    pack_switch_outfit_code.py). The merged AssetTable (pack_switch_outfit_data.py) tests FWT3 where the no-outfits table
    tests 3部 (was the global FWTS), so v = 0 / 1 / 2 behave exactly as before.
(3) Button (ProcClassExaminerScene, class change and exam): 0x14962F4 (the enable query that sets +0xF2) and 0x149D828 (the
    toggle's gate) no longer need the availability bits (avail & 3 != 0, avail & 0xC == 0): a person with a 衣装 variable
    is enough. 0x149D858 (after 'value == 1 -> write 2'): 2 -> 3, 3 -> 4, 4 -> 1, other values keep the game's first step
    (0x149D868: 1 or 2 from the availability bit).
Owner 2026-12-03 (alternate looks): value 5 = the character's picked alternate look (outfit_alt_data.py adds the row
alternatives keyed by the per-person key FWALT): MV maps 5 to the value-2 path too; FT adds FWALT when v == 5 (not during
events: v 3-5 count as 2 there); the button goes 4 -> 5 only for the persons in outfit_alt_data.PIDS (their 衣装 hash
compared at [person ext]+0x570; name = 衣装_ + the PID after its first '_', as the Person loader builds it), else 4 -> 1;
5 -> 1. x19 = the person row there (0x149D7F8). Previous version outfit_cycle_code.before_alt.py.
Owner 2026-12-03 (button order): class outfit -> own Part 1-2 look -> own Part 3 look (skipped when the person is not in
outfit_alt_data.P3_PIDS) -> alternate (skipped when not in PIDS) -> class. 0x149D850 ('cmp w8, #1', the game's 1 -> 2) -> b UC:
1 -> 3, 3 -> 4 / 5 / 1, 4 -> 5 / 1, any other value (0, the old 2, 5) -> 1. 0x149D868 (the game's first step when the person
has no stored value: 1 or 2 from the availability bit; reached from 0x149D838 / 0x149D848) -> mov w1, #1. The 0x149D858 hook
is gone (game code again, now unreachable). The person lists are compared on the low 32 bits of the 衣装 hash (asserted
unique over every Person row). Value 2 stays valid (MV / FT unchanged); the button no longer selects it. Previous version
outfit_cycle_code.before_order.py.
Registers: MV uses w8 only. FT runs where x0-x18 are dead (0x7F0164 reloads w8, 0x7F016C reloads x9 from x21 (the 0x220A000
page, set at 0x7EFF70)); it keeps x19-x28 and its own frame. The UI stubs use x8 / x9 / w1 as the replaced code does.
Owner 2026-12-03: the Original Outfits switch is removed; SWO is fwsw.sw_off (always OFF), so the mod's looks always apply
(previous version outfit_cycle_code.before_nooutfit.py).
Owner 2026-12-04 ("the class switch option is greyed out but you can still press it"): the button's look comes from
0x1496230 (called at 0x16E9AB8, which sets the UI state "Default" when it returns 1, else "Disable"). It tested the same
availability bits as the enable query (avail & 3 != 0, avail & 4 == 0, then returns avail & 8 == 0). Patched like the enable
query: after its person / 衣装-hash tests, 0x1496284 'b.eq #0x1496290' -> b 0x1496290, 0x1496290 'tst w8, #8' -> mov w0, #1,
0x1496294 'cset w0, eq' -> nop (0x1496298 ret). Nothing else branches to 0x1496290 / 0x1496294 (checked 0x1400000-0x1800000).
Previous version outfit_cycle_code.before_grey.py.
Owner 2026-12-05 ("for the outfit switch, it should show default part 1/2 look in part 1/2, and default part 3 look in
part 3"): FWT3 = v == 4 or v == 5, or v != 3 and Part == 3 (the always-OFF Original Outfits test is gone, so v 0 / 1 / 2
follow the Part; 3 / 4 stay the forced Part 1-2 / Part 3 looks; 5 (alternate looks, built with FWT3 on) unchanged). While
an event runs FWT3 is added as before (always), so cutscene looks do not change. Previous version
outfit_cycle_code.before_partdefault.py.
Owner 2026-12-05 follow-up: "Cutscenes should follow part" - while an event runs v 3-5 count as 2 again (as before), and
2 now follows the Part, so cutscenes show Part 1-2 looks in Parts 1-2 and Part 3 looks in Part 3. "Lyrah - still Lyrah
default regardless of part": PID_FW_ライラー (衣装 hash, low 32 bits) gets FWT3 whenever v != 3 (3 = Raksha), in every
Part and in cutscenes.
Owner 2026-12-06 (Bertrand: "defaults: part 1 look in part 1, part 2 look in part 2, part 3 look in part 3", and his
Part 1 look missing from the button): value 3 outside events also adds the per-person key FWP12 (FTp). Only rows that
test FWP12 see it: outfit_alt_data.py gives the vanilla Part 2 king alternative [AID_ベルトラン, 2部, 進行_変化_第二部_
ベルトランの姿を視認した] (row 1722) a !FWP12, so value 3 shows his Part 1 look in Part 2 too. During events v 3 counts
as 2, so FWP12 is never added in cutscenes. Previous version outfit_cycle_code.before_bertp1.py.
Base IPS, in place, records in p1rec/bak_ocycle/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_ocycle/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from fwsw import sw_sub, sw_off, OUTFIT, fnv, mov64, make_gaps2
from outfit_alt_data import PIDS, P3_PIDS
from sk import SK
_PN = ['衣装_' + k.split('_', 1)[1] for k in SK(R + 'Mods/romfs/GameData/Person.bin').rows if isinstance(k, str) and k.startswith('PID_')]
_lo = [fnv(n) & 0xffffffff for n in _PN]; assert len(set(_lo)) == len(_lo), 'low-32 衣装 hash collision'
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
for a, t in ((0x7eff6c, 'ldr x24, [x19, #0x18]'), (0x7eff70, 'adrp x21, #0x220a000'), (0x7eff74, 'ldr x8, [x24, #0x570]'),
             (0x7eff7c, 'mov w0, #0x28'), (0x7eff80, 'bl #0x9b0840'), (0x7effa0, 'ldr w8, [x0, #0x20]'), (0x7effa4, 'cbnz w8, #0x7f0164'),
             (0x7effa8, 'add x1, x24, #0x570'), (0x7effb8, 'ldrb w8, [x0, #0x20]'), (0x7effbc, 'cmp w8, #2'),
             (0x7f0164, 'ldr w8, [x22, #0xe2c]'), (0x7f0168, 'tbnz w8, #8, #0x7f02c0'), (0x7f016c, 'ldr x9, [x21, #0xb10]'),
             (0x114dd88, 'adrp x8, #0x2273000'), (0x114dd8c, 'add x8, x8, #0x900'), (0x114dd94, 'cbz x8, #0x114ddb8'),
             (0x14962d4, 'cbz x9, #0x14962f8'), (0x14962f4, 'b.eq #0x1496300'), (0x1496300, 'adrp x8, #0x2289000'),
             (0x149d814, 'ldr x9, [x8, #0x570]'), (0x149d828, 'b.ne #0x149d88c'), (0x149d82c, 'adrp x9, #0x220a000'),
             (0x149d838, 'cbz x9, #0x149d868'), (0x149d848, 'cbz x0, #0x149d868'), (0x149d850, 'cmp w8, #1'), (0x149d854, 'b.eq #0x149de0c'), (0x149d858, 'cmp w8, #2'), (0x149d85c, 'b.ne #0x149d868'),
             (0x149d860, 'mov w1, #1'), (0x149d864, 'b #0x149d874'), (0x149d868, 'tst w21, #1'), (0x149d86c, 'mov w8, #1'), (0x149d870, 'cinc w1, w8, ne'), (0x149d874, 'ldr x8, [x19, #0x18]'),
             (0x149de0c, 'mov w1, #2'),
             (0x1496254, 'ldr x9, [x9, #0x188]'), (0x149625c, 'ldr x9, [x9, #0x18]'), (0x1496260, 'ldr x9, [x9, #0x570]'),
             (0x1496264, 'cbz x9, #0x1496288'), (0x1496284, 'b.eq #0x1496290'), (0x1496288, 'mov w0, wzr'),
             (0x1496290, 'tst w8, #8'), (0x1496294, 'cset w0, eq'), (0x1496298, 'ret '),
             (0x16e9ab8, 'bl #0x1496230')):
    chk(a, t)
for a in (0x7effb8, 0x7f0164, 0x14962f4, 0x149d828, 0x149d850, 0x149d868, 0x1496284, 0x1496290, 0x1496294): assert cover(a) is None, hex(a)
AK = [('L', 'AK'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
      'adrp x19,0x2219000', 'add x19,x19,#0xd98', 'mov x20,x1', 'ldr x8,[x19,#0x18]', 'and x22,x20,#0xfff',
      'ldr x9,[x8,x22,lsl #3]', 'cbz x9,{AKe}', 'mov x10,x9',
      ('L', 'AK1'), 'ldr x11,[x10]', 'cmp x11,x20', 'b.eq {AKd}', 'ldr x10,[x10,#8]', 'cbnz x10,{AK1}',
      'mov x21,x9', ('L', 'AK2'), 'ldr x10,[x21,#8]', 'cbz x10,{AK3}', 'mov x21,x10', 'b {AK2}',
      ('L', 'AK3'), 'mov x0,x19', 'mov x1,x20', 'bl @0x7f7d00', 'str x0,[x21,#8]', 'b {AKd}',
      ('L', 'AKe'), 'mov x0,x19', 'mov x1,x20', 'bl @0x7f7d00', 'ldr x8,[x19,#0x18]', 'str x0,[x8,x22,lsl #3]',
      'str w22,[sp,#0x30]', 'add x0,x19,#0x30', 'add x1,sp,#0x30', 'bl @0x7da440',
      ('L', 'AKd'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
MV = [('L', 'MV'), 'ldrb w8,[x0,#0x20]', 'cmp w8,#3', 'b.lo {MVo}', 'cmp w8,#5', 'b.hi {MVo}', 'mov w8,#2', ('L', 'MVo'), 'b @0x7effbc']
def chain(pids, lab):   # x9 = the person's 衣装 hash; low 32 bits compared (unique over every Person row, checked below)
    out = []
    for pid in pids:
        h = fnv('衣装_' + pid.split('_', 1)[1]) & 0xffffffff
        out += ['movz w10,#%#x' % (h & 0xffff), 'movk w10,#%#x,lsl #16' % (h >> 16), 'cmp w9,w10', 'b.eq {%s}' % lab]
    return out
LYR = chain(['PID_FW_ライラー'], 'FTa')   # Lyrah: always her Lyrah look unless 3 (Raksha)
FT = [('L', 'FT'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str wzr,[sp,#0x10]',
      'ldr x10,[x19,#0x18]', 'ldr x11,[x10,#0x570]', 'cbz x11,{FTv}',
      'mov w0,#0x28', 'bl @0x9b0840', 'mov x1,x0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{FTv}', 'ldr x0,[x8,#0x30]',
      'bl @0x65cd00', 'cbz x0,{FT1}', 'ldr w8,[x0,#0x20]', 'cbnz w8,{FTv}',
      ('L', 'FT1'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{FTv}', 'ldr x0,[x8,#0x30]', 'ldr x10,[x19,#0x18]',
      'add x1,x10,#0x570', 'bl @0x65cd00', 'cbz x0,{FTv}', 'ldrb w9,[x0,#0x20]', 'str w9,[sp,#0x10]',
      ('L', 'FTv'), 'adrp x8,0x2273000', 'ldr x8,[x8,#0x900]', 'cbz x8,{FTd}', 'ldr w9,[sp,#0x10]', 'cmp w9,#3', 'b.lo {FTd}',
      'mov w9,#2', 'str w9,[sp,#0x10]',
      ('L', 'FTd'), 'ldr w9,[sp,#0x10]', 'cmp w9,#5', 'b.ne {FTe}'] + mov64(1, fnv('FWALT')) + ['bl {AK}',
      ('L', 'FTe'), 'ldr w9,[sp,#0x10]', 'cmp w9,#4', 'b.eq {FTa}', 'cmp w9,#5', 'b.eq {FTa}', 'cmp w9,#3', 'b.eq {FTp}',
      'ldr x9,[x19,#0x18]', 'ldr x9,[x9,#0x570]'] + LYR + [
      'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{FTo}', 'ldr w9,[x8,#0x3c]', 'cmp w9,#3',
      'b.ne {FTo}',
      ('L', 'FTa')] + mov64(1, fnv('FWT3')) + ['bl {AK}',
      ('L', 'FTo'), 'ldp x29,x30,[sp],#0x20', 'ldr w8,[x22,#0xe2c]', 'b @0x7f0168',
      ('L', 'FTp')] + mov64(1, fnv('FWP12')) + ['bl {AK}', 'b {FTo}']   # value 3 outside events: forced Part 1-2 look key
UI = [('L', 'UG'), 'ldr x9,[x8,#0x570]', 'cbz x9,{UGn}', 'b @0x149d82c', ('L', 'UGn'), 'b @0x149d88c',
      ('L', 'UC'), 'cmp w8,#1', 'b.eq {UC3}', 'cmp w8,#3', 'b.eq {UCp}', 'cmp w8,#4', 'b.eq {UCq}', 'b {UC1}',
      ('L', 'UCp'), 'ldr x9,[x19,#0x18]', 'ldr x9,[x9,#0x570]'] + chain(P3_PIDS, 'UC4') + [
      ('L', 'UCq'), 'ldr x9,[x19,#0x18]', 'ldr x9,[x9,#0x570]'] + chain(PIDS, 'UC5') + [
      ('L', 'UC1'), 'mov w1,#1', 'b @0x149d874', ('L', 'UC5'), 'mov w1,#5', 'b @0x149d874',
      ('L', 'UC3'), 'mov w1,#3', 'b @0x149d874', ('L', 'UC4'), 'mov w1,#4', 'b @0x149d874']
G = make_gaps2(gapasm)(0x1300000, 0x1400000)
labels, code = G.assemble(MV + FT + AK + UI + sw_off('SWO'))
code[0x7effb8] = b(0x7effb8, labels['MV'], False)
code[0x7f0164] = b(0x7f0164, labels['FT'], False)
code[0x14962f4] = b(0x14962f4, 0x1496300, False)
code[0x149d828] = b(0x149d828, labels['UG'], False)
code[0x149d850] = b(0x149d850, labels['UC'], False)
code[0x149d868] = b(0x149d868, labels['UC1'], False)
code[0x1496284] = b(0x1496284, 0x1496290, False)   # display query 0x1496230: no availability bits (as 0x14962F4)
code[0x1496290] = 0x52800020                       # mov w0, #1
code[0x1496294] = 0xd503201f                       # nop
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('P3', len(P3_PIDS), 'ALT', len(PIDS), 'MV', hex(labels['MV']), 'FT', hex(labels['FT']), 'UG', hex(labels['UG']), 'UC', hex(labels['UC']), 'words', len(new))
