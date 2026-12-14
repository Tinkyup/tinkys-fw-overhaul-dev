"""Owner 2026-12-14: "duel - still no voiceline like war cry???? it should be simple since you made it for war cry".
Read (main.mem): the combat action start 0x10F77F0 plays the action's motion (hash [action+0x18], jh of the motion name) and then
plays the scene skill's 演出ボイス ([[[info]+8]+0x2D8] -> skill, [+8] data, [+0x350]) through 0x10B0500 only when the motion hash is
jh('BlazeArts1'..'BlazeArts3') (the check 'add w9, w8, #0x3604c1c1; cmp w9, #2' at 0x10F7958..0x10F7964; jh('OverBlaze1') plays
'OverBlaze'). Duel (SID_FW_決闘) has 戦闘モーション '計略', so the voice line ('Strategy', duel_voice.py) was never played in the fight.
War Cry (選択方法 4) does not fight; its voice comes from the map path (not traced).
Patch: 0x10F7964 'b.hi 0x10F7998' -> DV: in range as before; else if the motion hash is jh('計略') and the skill's 選択方法 (data
+105) is 1 (a skill aimed at one unit, as Duel), take the voice path too. Base IPS in place, records bak_duelvoicecode/written.json.
Run after closeup_stance_code.py, then skill_limit_code.py.
2026-12-14 night: NOT in the build any more (run once with --remove; see CHANGES.md)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_duelvoicecode/'; os.makedirs(BK, exist_ok=True)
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
if '--remove' in sys.argv:   # 2026-12-14 night: removed from the build (Duel never fights, so ActionRazeBlaze never runs for it; the voice is
    json.dump([], open(WR, 'w')); print('duel voice code: removed'); sys.exit(0)   # played by duel_code.py's GVC instead)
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

def jh(t):
    h = 0
    for ch in t.encode(): h = (h * 31 + ch) & 0xffffffff
    return h
assert (jh('BlazeArts1') + 0x3604c1c1) & 0xffffffff == 0
K = jh('計略')
chk(0x10f7958, 'add w9, w8, w9'); chk(0x10f7960, 'cmp w9, #2'); chk(0x10f7964, 'b.hi #0x10f7998'); chk(0x10f7968, 'ldr x9, [x8, #8]')
chk(0x10f796c, 'ldr x9, [x9, #0x2d8]'); chk(0x10f7978, 'ldr x1, [x9, #0x350]')
C = [('L', 'DV'), 'b.hi {d1}', 'b @0x10f7968', ('L', 'd1'), 'ldr w9,[x19,#0x18]', 'movz w1,#%#x' % (K & 0xffff), 'movk w1,#%#x,lsl #16' % (K >> 16), 'cmp w9,w1', 'b.ne {dn}',
     'ldr x9,[x8,#8]', 'ldr x9,[x9,#0x2d8]', 'cbz x9,{dn}', 'ldr x9,[x9,#8]', 'cbz x9,{dn}', 'ldrb w9,[x9,#105]', 'cmp w9,#1', 'b.ne {dn}', 'b @0x10f7968', ('L', 'dn'), 'b @0x10f7998']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
code[0x10f7964] = b(0x10f7964, labels['DV'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); print('DV', hex(labels['DV']), 'words', len(code))
