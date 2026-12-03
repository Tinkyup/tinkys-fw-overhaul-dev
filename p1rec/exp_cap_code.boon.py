"""Always-on code patch (Mods/exefs), owner 2026-12-01: no EXP lock in early chapters.
Found: the EXP gain routine 0x8050D0 reads variable index 0x40 (0x9B0840(0x40) -> registry 0x2234ED0 + 0x40*16, whose
name, set by the static init at 0x9B0F98, is 成長制限_レベル, Variable.bin default 0). When that variable is non-zero, the
gain is cut so the unit's total EXP never passes the total for that level (Growth.bin EID_ユニットレベル table at 0x2219A18):
a unit already above that level gets 0. The story sets it in early chapters, so units carried in above it got no EXP.
v1 patch (always skip) replaced on owner's request (2026-12-01): the cap is lifted by a Boon of Salvation (nolvcap_boon.py,
kind 62, 10000 karma shards). 0x8053B8 'cbz w9' -> 'b stub': cap 0 -> skip (as before); boon level variable
因果報酬_レベル_2章以降 >= 1 and state 因果報酬_状態_2章以降 != 1 (1 = OFF) -> skip; otherwise the game's cap applies.
Variables read like the game does (0x65CD00 on [[0x220AB10]+0x30], FNV-1 64 name hash). w0 / w9 preserved. Records set in
the current base IPS (idempotent). Backup before the first run: p1rec/bak_expcap/base.ips."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_expcap/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
import json
WR = BK + 'written.json'                                # records this script wrote last time (dropped before re-adding)
cur = open(P, 'rb').read(); recs = {}; p = 5          # in place: current IPS minus our own earlier records
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
prev = set(json.load(open(WR))) if os.path.exists(WR) else set()
for a in prev: recs.pop(a, None)
if 0x8053b8 + 0x100 in recs: recs.pop(0x8053b8 + 0x100)   # v1's single-record patch
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + rs[a]
    open(P, 'wb').write(bytes(o + b'EEOF'))
wr(recs)                                               # so used() / Gaps see the IPS without our old stub
chk(0x8053b8, 'cbz w9, #0x805408'); chk(0x8053b0, 'ldr w9, [x0, #0x20]'); chk(0x8053bc, 'adrp x10, #0x2219000')
def fnv1(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
LV, ST = fnv1('因果報酬_レベル_2章以降'), fnv1('因果報酬_状態_2章以降')
G = Gaps(0x900000, 0xc00000)
items = ['cbnz w9,{chk}', 'b @0x805408', ('L', 'chk'),
         'stp x0,x9,[sp,#-0x20]!',
         'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{cap}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
         'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{cap}', 'ldr w8,[x0,#0x20]', 'cbz w8,{cap}',
         'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
         'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{skip}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {cap}',
         ('L', 'skip'), 'ldp x0,x9,[sp],#0x20', 'b @0x805408',
         ('L', 'cap'), 'ldp x0,x9,[sp],#0x20', 'b @0x8053bc']
INV = {'b.eq': 'b.ne', 'b.ne': 'b.eq', 'cbz': 'cbnz', 'cbnz': 'cbz'}
far = []; q = 0
for it in items:
    if isinstance(it, str) and it.split()[0] in INV and '{' in it:
        op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
        far += ['%s %s{s%d}' % (INV[op], head, q), 'b ' + tgt, ('L', 's%d' % q)]; q += 1
    else: far.append(it)
labels, stub = G.assemble(far)
code = dict(stub); code[0x8053b8] = b(0x8053b8, min(stub), False)
U = used(); assert not any((a + k) in U for a in stub for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code), 'overlap with base records'
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w'))
ips = bytearray(b'IPS32')
for a in sorted(recs): ips += struct.pack('>IH', a, len(recs[a])) + recs[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
show(dict(code), min(stub), 60)
print(len(recs), 'records ->', len(ips), 'bytes')
