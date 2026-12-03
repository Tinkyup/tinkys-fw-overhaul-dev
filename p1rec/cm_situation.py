"""Situation.bin, Cleobulus and Myson. The hub and the People tab only show units whose current place is Dagsion.
The game keeps Cleobulus 'whereabouts unknown' except for his village stays (Ribeira from Oct 1, Fina from Nov 1,
Kassite from Dec 1), with Myson as his companion, and gives neither a place in Parts 2 / 3.
Now: the 'whereabouts unknown' periods of Part 1 (Jan 1 - Sep 30, and from Dec 31) are Dagsion; the village stays are
kept as the game has them; Myson stays his companion, so he is wherever Cleobulus is; in Part 3 both are in Dagsion."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Situation.bin'
F = IsFile(open(P, 'rb').read()); S = Schema(F); i = S.inst[0]; t = S.types[i['type']]; rs = t['rs']; base = i['rows']
off = {f[0]: f[3] for f in t['fields']}
lab = {lo: n for lo, n in F.labels}; cur = None; rows = {}
for k in range(i['count']):
    o = base + rs * k
    if o in lab: cur = lab[o]
    rows.setdefault(cur, []).append(o)
def get(o): return [cell(F, o, f) for f in t['fields']]
src = next(o for o in rows['PID_カストール'] if get(o)[5] == '帝都ダグシオン')
def copy_field(dst, name, n=16):
    a, b = src + off[name], dst + off[name]
    F.data[b:b + n] = F.data[a:a + n]
    for r in range(0, n, 8):
        F.ptr.pop(b + r, None)
        if a + r in F.ptr: F.ptr[b + r] = F.ptr[a + r]
def clear_field(dst, name, n=16):
    b = dst + off[name]; F.data[b:b + n] = bytes(n)
    for r in range(0, n, 8): F.ptr.pop(b + r, None)
for pid in ('PID_クレオブロス', 'PID_ミュソン'):
    for o in rows[pid][1:]:
        r = get(o)
        if r[5] == '行方不明' or r[0] == [['3部']]:
            copy_field(o, '滞在場所'); print(pid, r[:8], '->', get(o)[:8])
open(P, 'wb').write(F.encode())
