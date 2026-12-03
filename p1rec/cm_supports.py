"""Cleobulus / Myson (cm_supports.py, from c5_supports.py): special support bonuses (Reliance.bin 特殊支援, the per-pair combat bonus) and matching bond values
(支援一覧). Rows are inserted after the last row of the first unit's group, as Long's were; Eishet-Yanjin goes last."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
OFF = {'物攻': 64, '魔攻': 66, '物防': 68, '魔防': 70, '命中': 72, '回避': 74, '必殺': 76, '必避': 78, '攻速': 80}
PAIRS = [('PID_クレオブロス', 'PID_ミュソン', '命中', 10, 3),          # the two Agarthans sent together (Master and Rival)
         ('PID_イシュマール', 'PID_クレオブロス', '魔攻', 1, 4),        # they throw in with Eshmel's army (game bond 4)
         ('PID_イシュマール', 'PID_ミュソン', '回避', 5, 4),
         ('PID_ファビオ', 'PID_クレオブロス', '必殺', 5, 2),            # game pairs: bath (Fabio / Cleobulus), training (Fabio / Myson), bond 2
         ('PID_ファビオ', 'PID_ミュソン', '命中', 5, 2),
         ('PID_アレキサンドラ', 'PID_クレオブロス', '必避', 5, 2),      # game bond 2
         ('PID_ピーテル', 'PID_ミュソン', '攻速', 1, 2)]                 # game bond 2
EXTRA = {('PID_クレオブロス', 'PID_ミュソン'): ('必殺', 5)}
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); RS = 88
def st():
    S = Schema(K); i = [x for x in S.inst if x['name'] == '特殊支援'][0]; return i
def rows():
    i = st(); return i, [(K.target(i['rows'] + RS * r + 32)[1], K.target(i['rows'] + RS * r + 48)[1]) for r in range(i['count'])]
added = 0
for a, b, stat, val, bond in PAIRS:
    i, rw = rows()
    if (a, b) in rw: continue
    grp = [r for r, x in enumerate(rw) if x[0] == a]; at_r = (grp[-1] + 1) if grp else i['count']
    tm = i['rows'] + RS * (grp[-1] if grp else i['count'] - 1); at = i['rows'] + RS * at_r
    raw = bytes(K.data[tm:tm + RS]); gmax = max(struct.unpack_from('<H', K.data, i['rows'] + RS * r + 0x16)[0] for r in range(i['count']))
    K.insert(at, RS); K.data[at:at + RS] = raw
    for q in range(64, 82, 2): struct.pack_into('<h', K.data, at + q, 0)
    struct.pack_into('<h', K.data, at + OFF[stat], val); K.data[at + 82] = 0
    if (a, b) in EXTRA: struct.pack_into('<h', K.data, at + OFF[EXTRA[(a, b)][0]], EXTRA[(a, b)][1])
    K.set_ptr(at + 32, ('s', a)); K.set_ptr(at + 48, ('s', b)); struct.pack_into('<H', K.data, at + 0x16, gmax + 1)
    i2 = st(); n = i['count'] + 1; struct.pack_into('<H', K.data, i2['at'] + 0x12, n)
    for r in range(n): struct.pack_into('<H', K.data, i2['rows'] + RS * r + 0x10, r)
    added += 1
open(G + 'Reliance.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '特殊支援'][0]; F = S.types[i['type']]['fields']
print('special support rows added', added, 'total', i['count'])
for r in range(i['count']):
    o = i['rows'] + RS * r; row = [(f[0], cell(K, o, f)) for f in F]
    if any(v in ('PID_クレオブロス', 'PID_ミュソン') for _, v in row): print('  ', r, [(n, v) for n, v in row if v not in (0, None, [], '')], struct.unpack_from('<HHHH', K.data, o + 0x10))
assert [struct.unpack_from('<H', K.data, i['rows'] + RS * r + 0x10)[0] for r in range(i['count'])] == list(range(i['count']))
# bond values
R = SK(G + 'Reliance.bin'); t = R.t
keys = [key(R.K, R.i['rows'] + t['rs'] * r) for r in range(R.i['count'])]
def get(k): return [int(x, 16) for x in cell(R.K, R.rows[k], t['fields'][0])]
def put(k, vals):
    a = R.rows[k] + t['fields'][0][3]; arr = R.K.append(bytes(vals)); struct.pack_into('<HH', R.K.data, a, len(vals), 1); R.K.set_ptr(a + 8, ('d', arr))
for a, b, stat, val, bond in PAIRS:
    ra, rb = 'RID_' + a[4:], 'RID_' + b[4:]; ia, ib = keys.index(ra), keys.index(rb); lo, hi = (ra, ib) if ia < ib else (rb, ia)
    v = get(lo); v[hi] = max(v[hi], bond); put(lo, v)          # never lower the game's own value
R.save(G + 'Reliance.bin'); R = SK(G + 'Reliance.bin')
for a, b, stat, val, bond in PAIRS:
    ra, rb = 'RID_' + a[4:], 'RID_' + b[4:]; ia, ib = keys.index(ra), keys.index(rb); lo, hi = (ra, ib) if ia < ib else (rb, ia)
    print('bond', ra, rb, get(lo)[hi])
