"""Owner's changes 2026-11-29: Gilchris joins as Soldier, Lechner as Hunter; Eishet's scout rows need Renown 12 and
support level 3; Yanjin shows up in Dagsion (hub row) and in the scout list only once Eishet is in the army."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P = SK(G + 'Person.bin'); P.sptr('PID_ギルキルス', 7, 'JID_兵士'); P.sptr('PID_レヒネル', 7, 'JID_猟兵'); P.save(G + 'Person.bin')
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]; F = st['fields']; rs = st['rs']
fn = [f[0].split('\n')[0] for f in F]; oS, oR, oF = F[fn.index('支援レベル')][3], F[fn.index('名声レベル')][3], F[fn.index('必要フラグ')][3]
cur = None; n = [0, 0]
for r in range(si['count']):
    o = si['rows'] + rs * r; cur = key(K, o) or cur
    if cur == 'PID_イシエト':
        K.data[o + oS] = 3; struct.pack_into('<H', K.data, o + oR, 12); n[0] += 1
    if cur == 'PID_ガンシン':
        fl = cell(K, o, F[fn.index('必要フラグ')])
        if '加入_イシエト' not in fl:
            fl = fl + ['加入_イシエト']; arr = K.append(bytes(8 * len(fl)))
            for i, x in enumerate(fl): K.set_ptr(arr + 8 * i, ('s', x))
            struct.pack_into('<H', K.data, o + oF, len(fl)); K.set_ptr(o + oF + 8, ('d', arr)); n[1] += 1
open(G + 'Reliance.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]
cur = None
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    if k in ('PID_イシエト', 'PID_ガンシン'): print(k, [cell(K, o, f) for f in F][:5])
print('scout rows changed', n)
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]
exec(src)
rs2, sl = CH
o = find_rows('キャラ_A1_1部', rs2, 'ガンシン_FW')[0]; cur = get_scripts(o, sl)
new = [('加入中', ['イシエト'])] + [x for x in cur if x[0] != '加入中']
set_scripts(o, sl, new); open(P, 'wb').write(F.encode())      # P is the hub file path after the exec above
print(get_scripts(o, sl))
