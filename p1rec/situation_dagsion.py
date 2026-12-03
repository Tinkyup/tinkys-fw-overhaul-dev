"""GameData/Situation.bin (the per-character whereabouts table; new file in the mod, built from the game's).
The facility lists (dining, theatre) grey out a character whose whereabouts entry has no place or a place other than
where the player is (0x148E480: entry location null / different -> flag bit 1). The gods have 帝都ダグシオン from
1449/1/1 and can be invited; the town characters the mod places in Part 1 Dagsion had no place at all, so they could
not be invited although they stand in the city. Each of them gets 1449/1/1 帝都ダグシオン, the gods' own row."""
import sys, struct, bisect
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
SRC = '/home/claude/gd/x/GameData/Situation.bin'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Situation.bin'
INSERT = ['PID_クラプカ', 'PID_アウロラ', 'PID_カストール', 'PID_ロン', 'PID_コウカ', 'PID_ガンシン', 'PID_シンラ', 'PID_ヒョウシ', 'PID_オルフェウス']          # only the undated first row
SETROW = ['PID_タホウニア', 'PID_トロイア', 'PID_ファビオ']                                  # have 1449/1/1 with no place
NEWGRP = ['PID_フォトナ', 'PID_マーナ', 'PID_イシュマール', 'PID_イシエト', 'PID_レヒネル', 'PID_チルネシュ', 'PID_チェイエン', 'PID_ダヤン', 'PID_ライラー']                                  # not in the table
K = IsFile(open(SRC, 'rb').read()); S = Schema(K); i = S.inst[0]; t = S.types[i['type']]; F = t['fields']; RS = 96
assert i['name'] == '状況' and t['rs'] == RS and i['rows'] + RS * i['count'] <= i['at']
N0 = i['count']; lab = {n: l for l, n in K.labels}
j0 = lab['PID_ジュラ']; assert [cell(K, j0 + RS, f) for f in F][1:6] == [1449, 1, 1, 0, '帝都ダグシオン']
TR = bytes(K.data[j0 + RS:j0 + 2 * RS]); TPTR = K.ptr[j0 + RS + 56]; TH = bytes(K.data[j0:j0 + RS])
assert [r for r in range(0, RS, 8) if (j0 + RS + r) in K.ptr] == [56] and [r for r in range(0, RS, 8) if (j0 + r) in K.ptr] == [8]
ids = [struct.unpack_from('<H', K.data, i['rows'] + RS * r + 0x16)[0] for r in range(N0)]; nid = max(ids)
added = 0
def end_of_rows(): return i['rows'] + RS * (N0 + added)
def put_row(at, key=None):
    global added, nid
    K.insert(at, RS); added += 1; nid += 1
    K.data[at:at + RS] = TH if key else TR
    if key: K.set_ptr(at + 8, ('s', key))
    else: K.ptr[at + 56] = TPTR
    struct.pack_into('<H', K.data, at + 0x16, nid)
for p in INSERT:
    a = {n: l for l, n in K.labels}[p]
    rows = [cell(K, a, f) for f in F]; assert rows[1:4] == [1449, 0, 0] and rows[5] is None, (p, rows)
    nxt = [cell(K, a + RS, f) for f in F]
    assert (a + RS + 8) in K.ptr or nxt[1] >= 1450, (p, nxt)          # nothing dated in Part 1 follows
    put_row(a + RS)
for p in SETROW:
    a = {n: l for l, n in K.labels}[p] + RS
    row = [cell(K, a, f) for f in F]; assert row[1:4] == [1449, 1, 1] and row[5] is None and (a + 8) not in K.ptr, (p, row)
    K.ptr[a + 56] = TPTR
REPLACE = ['PID_ギルキルス']                                                                  # dated rows say 'missing': all point at Dagsion
for p in REPLACE:
    a = {n: l for l, n in K.labels}[p]
    for r in (1, 3):
        row = [cell(K, a + RS * r, f) for f in F]; assert row[5] == '行方不明' and (a + RS * r + 8) not in K.ptr, (p, row)
        K.ptr[a + RS * r + 56] = TPTR
REPLACE_ALL = ['PID_ソレル']                    # recruited (NG+): every 'missing' row of the game points at Dagsion (as Gilchris)
for p in REPLACE_ALL:
    a = {n: l for l, n in K.labels}[p]; nrep = 0
    labs_ = sorted(l for l, n in K.labels)
    nxt = min([l for l in labs_ if l > a] + [end_of_rows()])
    for o in range(a, nxt, RS):
        row = [cell(K, o, f) for f in F]
        if row[5] == '行方不明' and (o + 8) not in K.ptr: K.ptr[o + 56] = TPTR; nrep += 1
    assert nrep == 3, (p, nrep)
for p in NEWGRP:
    assert p not in {n for l, n in K.labels}
    at = end_of_rows(); put_row(at, key=p); K.labels.append([at, p]); K.labels.sort(key=lambda l: l[0])
    put_row(end_of_rows())
hdr = i['at'] + RS * added
assert struct.unpack_from('<H', K.data, hdr + 0x12)[0] == N0, struct.unpack_from('<H', K.data, hdr + 0x12)
struct.pack_into('<H', K.data, hdr + 0x12, N0 + added)
base = struct.unpack_from('<H', K.data, i['rows'] + 0x10)[0]
for r in range(N0 + added): struct.pack_into('<H', K.data, i['rows'] + RS * r + 0x10, base + r)
open(OUT, 'wb').write(K.encode())
# verify
K2 = IsFile(open(OUT, 'rb').read()); S2 = Schema(K2); i2 = S2.inst[0]; assert i2['count'] == N0 + added and i2['rows'] == i['rows']
labs = sorted(K2.labels); los = [l for l, n in labs]; g = {}
for r in range(i2['count']):
    a = i2['rows'] + RS * r; g.setdefault(labs[bisect.bisect_right(los, a) - 1][1], []).append([cell(K2, a, f) for f in F])
K0 = IsFile(open(SRC, 'rb').read()); S0 = Schema(K0); labs0 = sorted(K0.labels); los0 = [l for l, n in labs0]; g0 = {}
for r in range(N0):
    a = S0.inst[0]['rows'] + RS * r; g0.setdefault(labs0[bisect.bisect_right(los0, a) - 1][1], []).append([cell(K0, a, f) for f in F])
changed = [p for p in g if g[p] != g0.get(p)]
assert sorted(changed) == sorted(INSERT + SETROW + NEWGRP + REPLACE + REPLACE_ALL), changed
assert all(g[p] == g0[p] for p in g0 if p not in changed) and len(set(struct.unpack_from('<H', K2.data, i2['rows'] + RS * r + 0x16)[0] for r in range(i2['count']))) == i2['count']
print('rows', N0, '->', i2['count'], 'groups', len(g0), '->', len(g))
for p in changed: print(p, [(r[1], r[2], r[3], r[5]) for r in g[p]])
