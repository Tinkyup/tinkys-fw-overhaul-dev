"""Owner 2026-12-08: "when unit uses defensive stances, they should enter guarding idle animation until the effect is over".
Statuses: Aim (2026-12-13: "aim also does not keep the bow draw stance": GambitLoop, the drawn-bow loop filled by aim_stance.py), Dual Wield (2026-12-13: "the stance is the magic idle with one hand holding the weapon": ProvokeLoop, filled by dw_stance.py), Defense Stance, Resist Stance, Bulwark Stance, Riposte Stance (2026-12-10, owner: "I want the stance visible when attacked by enemy";
previous stance_idle_code.before_riposte.py), and Channel (2026-12-13, owner: the R3 close-up "should be like sword classes with the guard
stance in riposte", then "I don't want guard stance, I want a different stance that is fitting": its own clip CHCLIP, a Tai Chi loop, previous version in git e32e7b7) (SID_[e]...[効果]; period 03, life 1 = until the unit's next phase starts). The arts need SID_歩兵
(Riposte: only on the four sword classes, all foot), so only foot sets: every W0..W6 has a GuardLoop clip.
  0x81F600 (map idle choice 0x81F560: OmenLoop, BreakLoop, IdleDLoop, IdleLoop): after Omen / Break, before the low-HP idle: a unit with one of the statuses (+0x6D0) gets GuardLoop (the battle set's slot).
  0x820128 (idle refresh 0x81FFB0 only replaces a running idle loop): GuardLoop counts as an idle loop too, so the unit can leave it.
  0x6E0F64 (phase-start status tick 0x6E0DC0, after a status ran out; the game refreshes the idle only in the phase-end tick 0x6E10C0): refresh 0x81FFB0; if GuardLoop still plays without a stance, play the normal idle.
Base IPS in place, records bak_stanceidle/written.json. Run after summon_match_code.py, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_stanceidle/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
GUARD = ['movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16']
h = 0
for ch in b'GuardLoop': h = (h * 31 + ch) & 0xffffffff
assert h == 0x6c4e9ec9
def jh(t):
    h = 0
    for ch in t.encode(): h = (h * 31 + ch) & 0xffffffff
    return h
CHCLIP = 'StrokeLoop'   # Channel's stance (2026-12-13): an on-foot-free AnimSet column holding the Tai Chi loop (channel_stance.py); GuardLoop for the other stances
CH = jh(CHCLIP); CHW = ['movz w9,#%#x' % (CH & 0xffff), 'movk w9,#%#x,lsl #16' % (CH >> 16)]
DWCLIP = 'ProvokeLoop'   # Dual Wield's stance (2026-12-13): a column empty on every human set (dw_stance.py fills it with the set's tome idle)
DWH = jh(DWCLIP); DWW = ['movz w9,#%#x' % (DWH & 0xffff), 'movk w9,#%#x,lsl #16' % (DWH >> 16)]
AMCLIP = 'GambitLoop'   # Aim's stance (2026-12-13, owner: "aim also does not keep the bow draw stance"): empty on every W4 row; aim_stance.py fills it with the drawn-bow loop (animtool/aim_draw.py)
AMH = jh(AMCLIP); AMW = ['movz w9,#%#x' % (AMH & 0xffff), 'movk w9,#%#x,lsl #16' % (AMH >> 16)]
chk(0x81f600, 'ldr w8, [x20, #0x1c4]'); chk(0x81f604, 'add x0, x19, #0x6d0'); chk(0x81f630, 'ldp x20, x19, [sp, #0x20]'); chk(0x820128, 'b.ne #0x81ffcc'); chk(0x82012c, 'ldr x0, [x19, #8]')
chk(0x6e0f60, 'mov x0, x19'); chk(0x6e0f64, 'bl #0x6cf3b0'); chk(0x8200c4 - 0x4c, 'ldr w8, [x8, #0x78]')
C = [('L', 'GI')]                                  # frame of 0x81F560: sp+0..0xB free; x19 unit, x20 table
for n, (k, tgt) in enumerate((('SID_[e]守備の構え[効果]', 'g'), ('SID_[e]魔盾の構え[効果]', 'g'), ('SID_[e]FW_城壁の構え[効果]', 'g'), ('SID_[e]FW_リポストの構え[効果]', 'g'),
                               ('SID_[e]FW_双持[効果]', 'p'), ('SID_[e]FW_狙い[効果]', 'a'))):   # Channel removed 2026-12-14 (owner: "reset the animation stance, just normal idle is fine")
    C += mov64(8, fnv(k)) + ['str x8,[sp]', 'str wzr,[sp,#8]', 'add x0,sp,#8', 'mov x1,sp', 'bl @0x849560', 'ldr w8,[sp,#8]', 'and w8,w8,#0x7fff', 'cbz w8,{n%d}' % n, 'str w8,[sp,#8]',
          'add x0,x19,#0x6d0', 'add x1,sp,#8', 'bl @0x8534f0', 'and w0,w0,#1', 'cbnz w0,{%s}' % tgt, ('L', 'n%d' % n)]
C += ['ldr w8,[x20,#0x1c4]', 'b @0x81f604', ('L', 'g'), 'movz w0,#0x9ec9', 'movk w0,#0x6c4e,lsl #16', 'b @0x81f630',
      ('L', 'c'), 'movz w0,#%#x' % (CH & 0xffff), 'movk w0,#%#x,lsl #16' % (CH >> 16), 'b @0x81f630']
C += [('L', 'p'), 'movz w0,#%#x' % (DWH & 0xffff), 'movk w0,#%#x,lsl #16' % (DWH >> 16), 'b @0x81f630']
C += [('L', 'a'), 'movz w0,#%#x' % (AMH & 0xffff), 'movk w0,#%#x,lsl #16' % (AMH >> 16), 'b @0x81f630']
C += [('L', 'GL'), 'b.eq {y}'] + GUARD + ['cmp w8,w9', 'b.eq {y}'] + CHW + ['cmp w8,w9', 'b.eq {y}'] + DWW + ['cmp w8,w9', 'b.eq {y}'] + AMW + ['cmp w8,w9', 'b.eq {y}', 'b @0x81ffcc', ('L', 'y'), 'b @0x82012c']
C += [('L', 'GE'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl @0x6cf3b0', 'mov x0,x19', 'bl @0x81ffb0', 'ldr x8,[x19,#0x108]', 'cbz x8,{e}', 'ldr x8,[x8,#0x48]', 'cbz x8,{e}', 'ldr w8,[x8,#0x78]'] + GUARD + [
      'cmp w8,w9', 'b.eq {ge}'] + CHW + ['cmp w8,w9', 'b.eq {ge}'] + DWW + ['cmp w8,w9', 'b.eq {ge}'] + AMW + ['cmp w8,w9', 'b.ne {e}', ('L', 'ge'), 'str w9,[sp,#0x10]', 'ldr x0,[x19,#8]', 'bl @0x81f560', 'ldr w10,[sp,#0x10]', 'cmp w0,w10', 'b.eq {e}', 'mov w1,w0', 'mov x0,x19', 'adrp x2,0x1b7e000', 'add x2,x2,#0xc94', 'bl @0x81fb60', ('L', 'e'), 'ldp x29,x30,[sp],#0x20', 'ret']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
code[0x81f600] = b(0x81f600, labels['GI'], False); code[0x820128] = b(0x820128, labels['GL'], False); code[0x6e0f64] = b(0x6e0f64, labels['GE'], True); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('GI', 'GL', 'GE')}, 'words', len(code))
