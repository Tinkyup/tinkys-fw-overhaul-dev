"""(1) Recruited former Underworld Generals looked like underworld units in Part 3: the timeline switches on the look
tokens AID_<name>冥将 and the AssetTable rows 'AID_<name> + AID_<name>冥将' / 'AID_<name> + SID_冥界兵' then apply to
the playable unit too (same cause as Maria's). Those condition groups now also need '!SID_<name>本人', a hidden marker
only the playable person carries: Shenlo, Churness, Chiara, Gilchris, Lechner.
(2) Myson's personal skill Sophist's Gaze is a forced skill now (as Long's Qi is) and no longer a Lv 1 list row."""
import sys, struct
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work33')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
WHO = ['シンラ', 'チルネシュ', 'チェイエン', 'ギルキルス', 'レヒネル']
S = SK(G + 'Skill.bin')
for n in WHO:
    if f'SID_{n}本人' not in S.rows:
        S.clone('SID_ギルキルス本人', f'SID_{n}本人')
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin')
for n in WHO:
    cur = P.get('PID_' + n, 13)
    if f'SID_{n}本人' not in cur: P.strs('PID_' + n, 13, cur + [f'SID_{n}本人'])
cur = P.get('PID_ミュソン', 13)
if 'SID_FW_詭弁' not in cur: P.strs('PID_ミュソン', 13, cur + ['SID_FW_詭弁'])
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin')
for n in WHO + ['ミュソン']: print(n, P.get('PID_' + n, 13))
for fn in ('AssetTable.bin', 'AssetTable_P0.bin'):
    A = SK(G + fn); F0 = A.F[0]; n_ = 0
    for r in range(A.i['count']):
        o = A.i['rows'] + A.t['rs'] * r; c = cell(A.K, o, F0)
        if not c: continue
        new = [list(g) for g in c]; ch = False
        for g in new:
            for n in WHO:
                if 'AID_' + n in g and (f'AID_{n}冥将' in g or 'SID_冥界兵' in g) and f'!SID_{n}本人' not in g: g.append(f'!SID_{n}本人'); ch = True
        if ch:
            a = o + F0[3]; outer = A.K.append(bytes(16 * len(new)))
            for m, cs in enumerate(new):
                inner = A.K.append(bytes(16 * len(cs)))
                for q, x in enumerate(cs): A.K.set_ptr(inner + 16 * q, ('s', x))
                struct.pack_into('<HH', A.K.data, outer + 16 * m, len(cs), 16); A.K.set_ptr(outer + 16 * m + 8, ('d', inner))
            struct.pack_into('<HH', A.K.data, a, len(new), 16); A.K.set_ptr(a + 8, ('d', outer)); n_ += 1; print(fn, r, new)
    A.save(G + fn); print(fn, 'rows changed', n_)
# Growth: LID_ミュソン without the Lv 1 Sophist's Gaze row
K = IsFile(open(G + 'Growth.bin', 'rb').read()); sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; F = sc.types[inst['type']]['fields']
for r in range(inst['count']):
    a = inst['rows'] + 48 * r
    if key(K, a) == 'LID_ミュソン':
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]; b = K.target(a + 0x20)[1]
        rows = [[cell(K, b + 72 * i, f) for f in F] for i in range(c)]
        if rows[-3][3] == 'SID_FW_詭弁':
            for i, (lv, sk) in ((c - 3, (20, 'SID_FW_謎歩')), (c - 2, (35, 'SID_FW_謎歩＋'))):
                o = b + 72 * i; struct.pack_into('<BBB', K.data, o + 32, lv, 0, 0); K.set_ptr(o + 40, ('s', sk))
            o = b + 72 * (c - 1)
            for sl in [x for x in K.ptr if o <= x < o + 72]: K.ptr.pop(sl)
            struct.pack_into('<H', K.data, a + 0x12, c - 1)
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]; print('LID_ミュソン tail', [[cell(K, b + 72 * i, f) for f in F][:4] for i in range(c - 3, c)])
open(G + 'Growth.bin', 'wb').write(K.encode())
