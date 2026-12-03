"""Owner (Cai route, stuck in the desert): "open all the paths".
1. 関所: カイ禁止 1 -> 0 on the six checkpoints still closed to Cai (Kayen was opened in 1.3).
2. Desert (region R_ニュシアデス and the 砂漠 branch nodes): every spot's 到達時開放先 (opened on arrival) also gets its
   限定到達解放先 entries (the maze's conditional openings) and every desert spot that opens it (way back), so reaching
   any desert node opens all its neighbours in both directions. 限定到達解放先 itself is left as it is.
Fezzan Gate (通行禁止 for every route), renown levels and Cai's quest-gated checkpoints are not touched."""
import sys, struct, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Gmap.bin'
def load(p):
    K = IsFile(open(p, 'rb').read()); S = Schema(K); return K, {i['name']: (i, S.types[i['type']]) for i in S.inst}
def scell(K, o, f):
    try: return cell(K, o, f)
    except Exception: return ('raw', bytes(K.data[o + f[3]:o + f[3] + 16]).hex())
def table(K, I, name):
    i, t = I[name]; out = collections.OrderedDict()
    for r in range(i['count']):
        o = i['rows'] + t['rs'] * r; out[(r, key(K, o))] = [scell(K, o, f) for f in t['fields']]
    return out
K, I = load(P); before = {n: table(K, I, n) for n in I}
i, t = I['関所']; fn = [f[0] for f in t['fields']]; f_cai = t['fields'][fn.index('カイ禁止')]; opened = []
assert f_cai[1] in ('u8', 'b8', 'bool'), f_cai
for r in range(i['count']):
    o = i['rows'] + t['rs'] * r
    if K.data[o + f_cai[3]] == 1: K.data[o + f_cai[3]] = 0; opened.append(key(K, o))
i, t = I['スポット']; sf = [f[0] for f in t['fields']]; A, L = sf.index('到達時開放先'), sf.index('限定到達解放先'); fa = t['fields'][A]
assert fa[1] == 'data[]', fa   # 16-byte elements, name string at +0 (as the game's own lists)
spots = collections.OrderedDict()
for r in range(i['count']):
    o = i['rows'] + t['rs'] * r; spots[key(K, o)] = (o, [cell(K, o, f) for f in t['fields']])
desert = [k for k, (o, row) in spots.items() if k and 'ソロモン' not in k and ('砂漠' in k or row[sf.index('地域')] == 'R_ニュシアデス')]
opens = {k: list(dict.fromkeys((spots[k][1][A] or []) + (spots[k][1][L] or []))) for k in desert}
changed = {}
for k in desert:
    new = list(opens[k]) + [x for x in desert if k in opens[x] and x not in opens[k] and x != k]
    if new != (spots[k][1][A] or []):
        a = spots[k][0] + fa[3]; arr = K.append(bytes(16 * len(new)))
        for n, x in enumerate(new): K.set_ptr(arr + 16 * n, ('s', x))
        struct.pack_into('<HH', K.data, a, len(new), 16); K.set_ptr(a + 8, ('d', arr)); changed[k] = new
open(P, 'wb').write(K.encode())
K2, I2 = load(P); after = {n: table(K2, I2, n) for n in I2}
for n in before:
    for kk, row in before[n].items():
        new = after[n][kk]
        if n == '関所' and kk[1] in opened: assert [x for j, x in enumerate(new) if j != fn.index('カイ禁止')] == [x for j, x in enumerate(row) if j != fn.index('カイ禁止')] and new[fn.index('カイ禁止')] == 0
        elif n == 'スポット' and kk[1] in changed: assert new[A] == changed[kk[1]] and [x for j, x in enumerate(new) if j != A] == [x for j, x in enumerate(row) if j != A]
        else: assert new == row, (n, kk)
print('checkpoints opened to Cai:', opened)
print('desert spots', len(desert), 'with new arrival openings', len(changed))
for k in list(changed)[:6]: print('  ', k, '->', changed[k])
