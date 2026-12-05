"""Gods out of the random free-roam placement (owner 2026-12-05: "They are currently roaming too ... so remove them from roaming
spots too"; earlier: "they will be absent on the other days and only available on the god day and Sunday").
Checked (hub data, Hub_000.bin): in Part 1 no row of the mod or the game places Jurah / Mars / Smyrnos / Kalla in Dagsion apart
from their audience rows (story-chapter rows aside), so their roaming is the game's random placement (whereabouts 帝都ダグシオン
in Situation.bin). Traced in roam_switch_code.py: the random placement asks 0xFB3D60 per character at 0xFB6950 (`bl`), and
roam_switch_code.py already sends that call to its stub.
Patch (always on, Mods/exefs IPS, in place): 0xFB6950 -> bl to a new stub. If the person's PID (FNV-1 64, the game's hash
0x7AC700) is one of PID_ジュラ / PID_マーズ / PID_スミルノス / PID_カーラ / PID_クレール and the person is not on the player
side (army lookup 0x6EC820, mask 0xF1, as in roam_switch_code.py) -> 0 (not placed). Otherwise it goes on to what 0xFB6950
called before (the roam_switch stub), with all registers as they came. A recruited god roams like any other unit.
Records in bak_godroam/written.json, with the bytes the hook record had before (restored on each run, so re-runs are
stable). Order: run after roam_switch_code.py (which rebuilds the IPS from an older backup) and after any script that does."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_godroam/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
if os.path.exists(WR):
    W = json.load(open(WR))
    for a in W['recs']: recs.pop(a, None)
    for a, h in W['prev'].items(): recs[int(a)] = bytes.fromhex(h)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + rs[a]
    open(P, 'wb').write(bytes(o + b'EEOF'))
wr(recs)
HOOK = 0xFB6950
def dis_w(a, w): i = next(md.disasm(struct.pack('<I', w), a)); return i.mnemonic, i.op_str
assert dis_w(HOOK, struct.unpack_from('<I', mem, HOOK)[0]) == ('bl', '#0xfb3d60')
prev = recs.get(HOOK + 0x100)
assert prev is not None and len(prev) == 4, 'roam_switch_code.py hook missing: run it first'
m_, o_ = dis_w(HOOK, struct.unpack('<I', prev)[0]); assert m_ == 'bl', (m_, o_)
OLD = int(o_[1:], 16)                                    # the roam_switch stub
def fnv1(s):
    h = 0xcbf29ce484222325
    for c in s.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h or 0xFFFFFFFFFFFFFFFF
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
GODS = ['PID_ジュラ', 'PID_マーズ', 'PID_スミルノス', 'PID_カーラ', 'PID_クレール']
# low 32 bits of the hash are enough: checked below that no other PID in Person.bin shares them
import re
ALLPID = {m.decode('utf8') for m in re.findall(rb'PID_[^\x00]+', open('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin', 'rb').read())}
assert set(GODS) <= ALLPID, set(GODS) - ALLPID
LOW = {g: fnv1(g) & 0xffffffff for g in GODS}
clash = [x for x in ALLPID if x not in GODS and (fnv1(x) & 0xffffffff) in LOW.values()]
assert not clash and len(set(LOW.values())) == len(GODS), clash
print('PIDs checked for 32-bit clashes:', len(ALLPID))
G = Gaps(0x16b0000, 0x1700000)            # one cluster (< 1 MiB), so direct b.cond / cbz reach every label
items = ['stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'str x4,[sp,#0x30]',
         'cbz x1,{go}', 'ldr x0,[x1,#8]', 'cbz x0,{go}', 'bl @0x7ac700']
for g in GODS: items += ['movz w9,#%#x' % (LOW[g] & 0xffff), 'movk w9,#%#x,lsl #16' % (LOW[g] >> 16), 'cmp w0,w9', 'b.eq {god}']
items += ['b {go}', ('L', 'god'),
          'mov w8,#0xf1', 'str w8,[sp,#0x40]', 'add x0,sp,#0x18', 'add x1,sp,#0x40', 'bl @0x6ec820', 'cbnz x0,{go}',
          'ldp x29,x30,[sp],#0x50', 'mov w0,#0', 'ret',
          ('L', 'go'), 'ldp x0,x1,[sp,#0x10]', 'ldp x2,x3,[sp,#0x20]', 'ldr x4,[sp,#0x30]', 'ldp x29,x30,[sp],#0x50',
          'b @%#x' % OLD]
labels, stub = G.assemble([('L', 'entry')] + items)
print('gaps used', G.i, 'of', len(G.G), 'in range')
code = dict(stub); code[HOOK] = b(HOOK, labels['entry'], True)
for a in stub: assert a + 0x100 not in recs, hex(a)
for a, w in code.items(): recs[a + 0x100] = struct.pack('<I', w)
wr(recs); json.dump({'recs': sorted(a + 0x100 for a in code), 'prev': {str(HOOK + 0x100): prev.hex()}}, open(WR, 'w'))
print('previous hook target', hex(OLD), '| records', len(code))
print([(g, hex(fnv1(g))) for g in GODS])
show(code, labels['entry'], 30); print('...'); show(code, labels['god'], 30)
