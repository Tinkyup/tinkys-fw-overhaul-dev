"""Always-on code patch (Mods/exefs), owner 2026-11-30 ("3. Code patch"): the recruit switches and the Grand Festival
start also apply to the game's random free-roam placement in Dagsion, not only to the units' own hub rows.
Traced: the random placement 0xFB15C0 builds a std::function (vtable 0x20365A0, built at 0xFB270C) whose call operator
0xFB6900 is run per character and asks 0xFB3D60(manager, person, ...) whether that character may be placed; false ->
skipped (0xFB6954 tbz -> 0xFB6E34). 0xFB3D60 is also used elsewhere (JoinPersonCreate 0xFB39C0, the hub's character
query 0xFB4A40), so only this one call (0xFB6950 'bl 0xfb3d60') is redirected.
Stub: person = x1 (runtime Person row: +8 = its PID string, as in the data file). If the PID is one of the 29 units with
a recruit switch (FNV-1 64 hash of the PID, the game's own string hash 0x7AC700, compared with constants) and the
character is not on the player side (army lookup 0x6EC820 with mask 0xF1, as ClearData::Join's check 0x8F4550 does):
  - its switch variable 因果報酬_状態_<suffix> is non-zero (OFF) -> not placed;
  - 進行_開始_ダグシオン大剣闘祭_開催 (date flag, ON from 1449/3/1 11:59) is 0 -> not placed.
Variables are read like the game does (0x65CD00 on [[0x220AB10]+0x30] with the name's hash; value at +0x20).
Otherwise the game's own check runs unchanged. Characters already in the army are never affected.
Builds on the current base IPS; backup before the first run in p1rec/bak_roamgate (re-runs start from it). NOTE: if
eshmel_look_code.py / recruit_level_code.py are re-run, re-run this script after them."""
import os, sys, struct, shutil, json
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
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
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_roamgate/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
old = open(BK + 'base.ips', 'rb').read(); recs = {}; p = 5
while old[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', old, p); p += 6; recs[a] = old[p:p + n]; p += n
open(P, 'wb').write(old)
VAR = json.load(open('/home/claude/p1rec/recruit_boons_map.json'))['var']; assert len(VAR) == 29
FEST = '進行_開始_ダグシオン大剣闘祭_開催'
HOOK = 0xfb6950
chk(HOOK, 'bl #0xfb3d60'); chk(0xfb6954, 'tbz w0, #0, #0xfb6e34'); chk(0xfb3d60, 'pacibsp ')
G = Gaps(0xc00000, 0xe00000)
items = ['stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'str x4,[sp,#0x30]',
         'cbz x1,{go}', 'ldr x0,[x1,#8]', 'cbz x0,{go}', 'bl @0x7ac700']
names = sorted(VAR)
for k, pid in enumerate(names):
    items += mov64(9, fnv1('PID_' + pid)) + ['cmp x0,x9', 'b.eq {p%d}' % k]
items += ['b {go}']
for k, pid in enumerate(names):
    items += [('L', 'p%d' % k)] + mov64(9, fnv1(VAR[pid])) + ['b {chk}']
items += [('L', 'chk'), 'str x9,[sp,#0x38]',
          'mov w8,#0xf1', 'str w8,[sp,#0x40]', 'add x0,sp,#0x18', 'add x1,sp,#0x40', 'bl @0x6ec820', 'cbnz x0,{go}',
          'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{go}', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0x38', 'bl @0x65cd00',
          'cbz x0,{fest}', 'ldr w8,[x0,#0x20]', 'cbnz w8,{block}',
          ('L', 'fest')] + mov64(9, fnv1(FEST)) + ['str x9,[sp,#0x38]',
          'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{go}', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0x38', 'bl @0x65cd00',
          'cbz x0,{block}', 'ldr w8,[x0,#0x20]', 'cbz w8,{block}',
          ('L', 'go'), 'ldp x0,x1,[sp,#0x10]', 'ldp x2,x3,[sp,#0x20]', 'ldr x4,[sp,#0x30]', 'ldp x29,x30,[sp],#0x50',
          'b @0xfb3d60',
          ('L', 'block'), 'ldp x29,x30,[sp],#0x50', 'mov w0,#0', 'ret']
INV = {'b.eq': 'b.ne', 'b.ne': 'b.eq', 'cbz': 'cbnz', 'cbnz': 'cbz'}
far = []; q = 0
for it in items:            # every conditional branch becomes 'inverse skip + b' so gap distance never matters
    if isinstance(it, str) and it.split()[0] in INV and '{' in it:
        op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
        far += ['%s %s{s%d}' % (INV[op], head, q), 'b ' + tgt, ('L', 's%d' % q)]; q += 1
    else: far.append(it)
items = far
labels, stub = G.assemble(items)
code = dict(stub); code[HOOK] = b(HOOK, min(stub), True)
rec_addrs = {a - 0x100 for a in recs}
U = used(); assert not any((a + k) in U for a in stub for k in range(4)), 'overlap'
assert not any(a in rec_addrs for a in code), 'overlap with base records'
ips = bytearray(b'IPS32')
allrec = dict(recs); allrec.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
for a in sorted(allrec): ips += struct.pack('>IH', a, len(allrec[a])) + allrec[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
show(dict(code), min(stub), 40)
print('...'); show(dict(code), labels['chk'], 60)
print(len(recs), 'old records +', len(code), 'new ->', len(ips), 'bytes; hashes check:', hex(fnv1('PID_ヒョウシ')), hex(fnv1(VAR['ヒョウシ'])), VAR['ヒョウシ'])
