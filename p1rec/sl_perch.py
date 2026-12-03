"""Solel / Lyrah perch question rows: GameData/Facility.bin 止まり木質問 (person + ten liked replies), appended to the
current file with bird_build.py's row logic (template row PCHQ_クレオブロス). Replies from sl_text.py BIRD q.
Idempotent. Every other row and pointer is checked unchanged."""
import sys, struct
for p in ('/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/p1rec'): sys.path.insert(0, p)
from isfile import IsFile
from isschema import Schema
from dump import cell
import bird_data as B, sl_text as X
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Facility.bin'
K = IsFile(open(P, 'rb').read()); S = Schema(K); K0 = IsFile(open(P, 'rb').read())
def inst(): return [i for i in S.inst if i['name'] == '止まり木質問'][0]
i = inst(); t = S.types[i['type']]; F = t['fields']; rs = t['rs']; FO = {f[0]: f[3] for f in F}
have = {str(cell(K, i['rows'] + rs * r, F[0])) for r in range(i['count'])}
added = []
for code, pid in (('Sol', 'PID_ソレル'), ('Lyr', 'PID_ライラー')):
    if pid in have: continue
    ans = [B.A[q[0]] for q in X.T[code]['BIRD']['q']]; assert len(ans) == 10
    i = inst(); end = i['rows'] + rs * i['count']
    tmpl = [i['rows'] + rs * r for r in range(i['count']) if K.pstr(K.ptr[i['rows'] + rs * r + 8][1]) == 'PCHQ_クレオブロス'][0]
    gmax = max(struct.unpack_from('<H', K.data, i['rows'] + rs * r + 0x16)[0] for r in range(i['count']))
    K.insert(end, rs); K.data[end:end + rs] = K.data[tmpl:tmpl + rs]
    for sl, v in list(K.ptr.items()):
        if tmpl <= sl < tmpl + rs: K.ptr[end + sl - tmpl] = v; K.slot_order.append(end + sl - tmpl)
    lab = 'PCHQ_' + pid[4:]
    K.set_ptr(end + 8, ('s', lab)); K.labels.append([end, lab]); K.labels.sort(key=lambda l: l[0])
    K.set_ptr(end + FO['個人'], ('s', pid))
    for n, a in enumerate(ans): K.set_ptr(end + FO['正答%d' % (n + 1)], ('s', a))
    at = i['at'] + (rs if i['at'] >= end else 0)
    struct.pack_into('<H', K.data, at + 0x12, i['count'] + 1)
    struct.pack_into('<H', K.data, end + 0x10, i['count']); struct.pack_into('<H', K.data, end + 0x16, gmax + 1)
    K = IsFile(K.encode()); S = Schema(K); added.append(pid)
open(P, 'wb').write(K.encode())
K2 = IsFile(open(P, 'rb').read()); S2 = Schema(K2); S0 = Schema(K0)
i0 = [x for x in S0.inst if x['name'] == '止まり木質問'][0]; END = i0['rows'] + rs * i0['count']; ADD = rs * len(added)
mv = lambda x: x + ADD if x >= END else x
p0 = {mv(a): (k, (mv(v) if k == 'd' else K0.pstr(v))) for a, (k, v) in K0.ptr.items()}
p2 = {a: (k, (v if k == 'd' else K2.pstr(v))) for a, (k, v) in K2.ptr.items() if not (END <= a < END + ADD)}
assert p0 == p2
i2 = [x for x in S2.inst if x['name'] == '止まり木質問'][0]
for r in range(i2['count'] - 2, i2['count']):
    o = i2['rows'] + rs * r; print([str(cell(K2, o, f)) for f in F])
print('rows', i0['count'], '->', i2['count'], 'added', added)
