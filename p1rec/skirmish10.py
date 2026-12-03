"""Skirmish size 12 -> 10: Gmap.bin 勢力 (種類 1) member count cut from 12 to 10 (the last two repeated members are
dropped; the list data itself is left in place). The encounter maps keep their 12 slots per side."""
import sys, struct, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Gmap.bin'; N = 10
K = IsFile(open(P, 'rb').read()); S = Schema(K)
i = [x for x in S.inst if x['name'] == '勢力'][0]; t = S.types[i['type']]; F = {f[0]: f for f in t['fields']}
ch = collections.Counter()
for r in range(i['count']):
    o = i['rows'] + t['rs'] * r
    if K.data[o + F['種類'][3]] != 1: continue
    a = o + F['メンバー'][3]; n, es = struct.unpack_from('<HH', K.data, a); ch[n] += 1
    if n > N: struct.pack_into('<H', K.data, a, N)
open(P, 'wb').write(K.encode()); print('before', dict(ch))
K = IsFile(open(P, 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '勢力'][0]
print('after', dict(collections.Counter(struct.unpack_from('<H', K.data, i['rows'] + t['rs'] * r + F['メンバー'][3])[0] for r in range(i['count']) if K.data[i['rows'] + t['rs'] * r + F['種類'][3]] == 1)))
