"""Owner 2026-12-12: "war cry is showing miss on enemies".
Measured in Eden (miss_log.py, a logging build, the owner's own War Cry on four foes): the fight simulation 0x7962C0 is run once
per foe in the area. For the selected foe the hit value (0x7A7020) is 100; for the other three it was -33, -43 and -18 (the raw
value, not forced), their log entry got flag bit 0 and the map display (0x7B4888) showed MISS for each. So SID_必中攻撃 on the
command only makes the selected target a sure hit. NOT traced: where the forced value comes from for the selected target.
Patch: 'mov w22, w0' at 0x79722C (right after 'bl 0x7A7020', w22 = the strike's hit value) -> when the attacking side's action
skill ([x27+0x38], row +0x10 = its index, row +0x73 = タイミング 17) is SID_FW_鬨の声, w22 = 100. Skill word by name 0x849560.
Only this command is touched; the game's own area songs are left as they are.
Base IPS in place, records bak_warcryhit/written.json. Run after the other in-place code scripts, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_warcryhit/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x797228, 'bl #0x7a7020'), (0x79722c, 'mov w22, w0'), (0x797230, 'mov x0, x27'), (0x797234, 'bl #0x7a7130'),
             (0x797248, 'ldr x8, [x27, #0x38]'), (0x797250, 'ldrb w9, [x8, #0x68]'), (0x797978, 'ldrh w8, [x8, #0x10]'), (0x849560, 'ldr x8, [x1]')):
    chk(a, t)
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from sk import SK
_S = SK(R + 'Mods/romfs/GameData/Skill.bin'); _f = [f[0] for f in _S.F]
assert _S.F[_f.index('タイミング')][3] == 0x73 and _S.get('SID_FW_鬨の声', _f.index('タイミング')) == 17
E_ = 'SID_FW_鬨の声'
# HK (w0 = hit value; x27 = attacking side; just after a call, so the caller-saved registers are free) -> w22
C = [('L', 'HK'), 'mov w22,w0', 'ldr x8,[x27,#0x38]', 'cbz x8,{out}', 'ldrb w9,[x8,#0x73]', 'cmp w9,#17', 'b.ne {out}',
     'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp'] + mov64(8, fnv(E_)) + [
     'str x8,[sp,#0x10]', 'str wzr,[sp,#0x18]', 'add x0,sp,#0x18', 'add x1,sp,#0x10', 'bl @0x849560', 'ldr w9,[sp,#0x18]',
     'ldp x29,x30,[sp],#0x30', 'and w9,w9,#0x7fff', 'cbz w9,{out}', 'ldr x8,[x27,#0x38]', 'ldrh w10,[x8,#0x10]', 'and w10,w10,#0x7fff',
     'cmp w9,w10', 'b.ne {out}', 'mov w22,#100',
     ('L', 'out'), 'b @0x797230']
G = fwsw.make_gaps2(gapasm)(0x700000, 0x7ff000); labels, code = G.assemble(C)
for a, l in ((0x79722c, 'HK'),):
    assert cover(a) is None, hex(a); code[a] = b(a, labels[l], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK',)}, 'words', len(code))
