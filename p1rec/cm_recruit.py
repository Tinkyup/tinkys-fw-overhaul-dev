"""Cleobulus / Myson recruit setup, brought in line with every other added recruit (owner: "check they are set up the
same as other units added in terms of recruiting"). They had a Dagsion row, profile, scout info, bond row and
fast-travel variable, but no scout rows, no recruit-allow row and no recruit talk, so talking to them never offered
recruitment. Same method as build_c5_data.py used for Shenlo / Churness / Chiara:
- Reliance.bin スカウト: Anna's nine rows (routes 1-9, Renown 10, 同期_日付_スカウト可能_メインPC) copied per unit.
- Timeline_Com.bin メインスカウト許可: a row per unit cloned from Long's (sets 勧誘_<name> when the story allows recruiting).
- Talk: hubfill/run_cm_scout.py (Scout.msbt EN / CN, 12 entries each)."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work33')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
K = IsFile(open(G + 'Reliance.bin', 'rb').read())
for pid in ('PID_クレオブロス', 'PID_ミュソン'):
    sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]; rs = st['rs']
    cur = None; anna = []; have = False; ids = []
    for r in range(si['count']):
        o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
        ids.append(struct.unpack_from('<H', K.data, o + 0x16)[0])
        if cur == 'PID_アンナ': anna.append(o)
        if cur == pid: have = True
    if have: print('already', pid); continue
    n = si['count']; end = si['rows'] + rs * n; K.insert(end, rs * len(anna)); mg = Merger(K, K)
    sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]
    anna = [si['rows'] + (a - si['rows']) for a in anna]
    for j, so in enumerate(anna):
        o = end + rs * j; mg.copy_bytes(so, o, rs); K.ptr.pop(o + 8, None)
        K.ptr.pop(o + 0x40, None); struct.pack_into('<HHI', K.data, o + 0x38, 0, 8, 0); K.data[o + 0x40:o + 0x48] = bytes(8)   # Anna's recruit-switch flag (スカウト終了フラグ) is not copied
        if j == 0: K.set_ptr(o + 8, ('s', pid)); K.labels.append([o, pid])
        struct.pack_into('<H', K.data, o + 0x10, n + j); struct.pack_into('<H', K.data, o + 0x16, max(ids) + 1 + j)
    K.labels.sort(key=lambda l: l[0])
    sc = Schema(K); si2 = [i for i in sc.inst if i['name'] == 'スカウト'][0]; struct.pack_into('<H', K.data, si2['at'] + 0x12, n + len(anna))
    print('scout rows', pid, len(anna))
open(G + 'Reliance.bin', 'wb').write(K.encode())
# check: rows equal Shenlo's (apart from the boon flag the switch builder writes later)
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]
per = {}; cur = None
for r in range(si['count']):
    o = si['rows'] + st['rs'] * r; k = key(K, o); cur = k or cur
    per.setdefault(cur, []).append([cell(K, o, f) for j, f in enumerate(st['fields']) if f[0] != 'スカウト終了フラグ'])
for p in ('PID_クレオブロス', 'PID_ミュソン'):
    print(p, len(per[p]), 'same as Shenlo:', per[p] == per['PID_シンラ'], 'as Anna:', per[p] == per['PID_アンナ'])
# Timeline_Com.bin メインスカウト許可
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; RS = 216
h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
def args(o):
    n = struct.unpack_from('<H', K.data, o + 40)[0]; a = K.target(o + 48)[1]; return [K.target(a + 8 * q)[1] for q in range(n)]
names = [args(b + RS * q)[0] for q in range(c)]
add = [n for n in ('クレオブロス', 'ミュソン') if n not in names]
if add:
    mid = max(struct.unpack_from('<H', K.data, b + RS * q + 0x16)[0] for q in range(c)); allids = set()
    for l, n in K.labels:
        try:
            cc = struct.unpack_from('<H', K.data, l + 0x12)[0]; bb = K.target(l + 0x20)[1]
            allids |= {struct.unpack_from('<H', K.data, bb + RS * q + 0x16)[0] for q in range(cc)}
        except Exception: pass
    old = [(bytes(K.data[b + RS * q:b + RS * (q + 1)]), {r: K.ptr[b + RS * q + r] for r in range(0, RS, 8) if (b + RS * q + r) in K.ptr}) for q in range(c)]
    lq = names.index('ロン'); blob = K.append(bytes(RS * (c + len(add))))
    for q, (raw, ptrs) in enumerate(old + [old[lq]] * len(add)):
        o = blob + RS * q; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    nid = max(allids | {mid})
    for j, nm in enumerate(add):
        o = blob + RS * (c + j); nid += 1; struct.pack_into('<H', K.data, o + 0x10, c + j); struct.pack_into('<H', K.data, o + 0x16, nid)
        arr = K.append(bytes(8)); K.set_ptr(arr, ('s', nm)); K.set_ptr(o + 48, ('d', arr))
    struct.pack_into('<H', K.data, h + 0x12, c + len(add)); K.set_ptr(h + 0x20, ('d', blob))
    open(G + 'Timeline_Com.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
rows = [(args(b + RS * q), bytes(K.data[b + RS * q + 0x18:b + RS * q + 40])) for q in range(c)]
lon = [r for r in rows if r[0] == ['ロン']][0]
print('allow rows', c, [(r[0], r[1] == lon[1]) for r in rows[-3:]])
