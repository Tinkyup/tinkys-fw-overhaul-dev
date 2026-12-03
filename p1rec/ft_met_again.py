"""Map / People markers of the nine added units switched from 面識_<name> (met; only ever set by story scenes, which the
added recruits don't have) to 加入_<name> (joined; the game sets it itself on recruiting)."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
K = IsFile(open(P, 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '変数'][0]; t = S.types[i['type']]; F = t['fields']; fn = [f[0] for f in F]; fd = F[fn.index('条件')]
n = 0
for r in range(i['count']):
    o = i['rows'] + t['rs'] * r; nm = cell(K, o, F[0])
    for u in ('イシエト', 'ガンシン', 'ギルキルス', 'レヒネル', 'シンラ', 'チルネシュ', 'チェイエン', 'クレオブロス', 'ミュソン'):
        if nm == 'ファストトラベル_' + {'イシエト': 'イリアナ'}.get(u, u):
            c = cell(K, o, fd)
            if c == [['面識_' + u]]: continue
            assert c == [['加入_' + u]], c
            outer = K.target(o + fd[3] + 8)[1]; inner = K.target(outer + 8)[1]; K.set_ptr(inner, ('s', '面識_' + u)); n += 1
open(P, 'wb').write(K.encode())
K = IsFile(open(P, 'rb').read()); S = Schema(K); i = [x for x in S.inst if x['name'] == '変数'][0]
print(n, [(cell(K, i['rows'] + t['rs'] * r, F[0]), cell(K, i['rows'] + t['rs'] * r, fd)) for r in range(i['count']) if cell(K, i['rows'] + t['rs'] * r, F[0]).startswith('ファストトラベル_') and any(x in cell(K, i['rows'] + t['rs'] * r, F[0]) for x in ('イリアナ','ガンシン','ギルキルス','レヒネル','シンラ','チルネシュ','チェイエン','クレオブロス','ミュソン'))])
raw = open(P, 'rb').read(); s_, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
