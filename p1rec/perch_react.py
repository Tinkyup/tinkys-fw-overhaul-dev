"""Perch 'observe' reactions for the army units that had none: GameData/FacilityScene.bin table 施設_キャラ反応
(person, condition, expression; a unit without a row uses the shared row キャラ反応_共通 = ニコ). 14 rows added,
cloned from Klapka's row, expression chosen from the three the game uses (喜び / 期待 / ニコ)."""
import sys, struct
for p in ('/home/claude', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile
from isschema import Schema
from dump import cell
VAN = '/home/claude/gd/x/GameData/FacilityScene.bin'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/FacilityScene.bin'
NEW = [('PID_カストール', '喜び'), ('PID_マーナ', '期待'), ('PID_アンナ', '喜び'), ('PID_アウロラ', '喜び'), ('PID_ロン', 'ニコ'), ('PID_フォトナ', '喜び'),
       ('PID_カーラ', '期待'), ('PID_ジュラ', 'ニコ'), ('PID_スミルノス', '期待'), ('PID_クレール', '喜び'), ('PID_マーズ', '喜び'), ('PID_グラディウス', 'ニコ'),
       ('PID_クレオブロス', '期待'), ('PID_ミュソン', '期待'), ('PID_イシエト', '喜び'), ('PID_ガンシン', 'ニコ'), ('PID_ギルキルス', '期待'), ('PID_レヒネル', '喜び'), ('PID_シンラ', 'ニコ'), ('PID_チルネシュ', '喜び'), ('PID_チェイエン', '期待'), ('PID_ヒョウシ', '喜び'), ('PID_ダヤン', '期待'), ('PID_オルフェウス', 'ニコ'), ('PID_ソレル', '期待'), ('PID_ライラー', 'ニコ')]
TN = '施設_キャラ反応'
K = IsFile(open(VAN, 'rb').read()); S = Schema(K)
def inst(): return [i for i in S.inst if i['name'] == TN][0]
i = inst(); t = S.types[i['type']]; F = t['fields']; rs = t['rs']; FO = {f[0]: f[3] for f in F}
have = {str(cell(K, i['rows'] + rs * r, F[0])) for r in range(i['count'])}
used = {str(cell(K, i['rows'] + rs * r, F[2])) for r in range(i['count'])}
assert all(e in used for _, e in NEW) and not any(p in have for p, _ in NEW)
for pid, expr in NEW:
    i = inst(); end = i['rows'] + rs * i['count']
    tmpl = [i['rows'] + rs * r for r in range(i['count']) if K.pstr(K.ptr[i['rows'] + rs * r + 8][1]) == 'キャラ反応_クラプカ'][0]
    assert str(cell(K, tmpl, F[1])) == '[]' and K.data[tmpl + FO['パートボイス']] == 0
    gmax = max(struct.unpack_from('<H', K.data, i['rows'] + rs * r + 0x16)[0] for r in range(i['count']))
    K.insert(end, rs); K.data[end:end + rs] = K.data[tmpl:tmpl + rs]
    for sl, v in list(K.ptr.items()):
        if tmpl <= sl < tmpl + rs: K.ptr[end + sl - tmpl] = v; K.slot_order.append(end + sl - tmpl)
    lab = 'キャラ反応_' + pid[4:]
    K.set_ptr(end + 8, ('s', lab)); K.labels.append([end, lab]); K.labels.sort(key=lambda l: l[0])
    K.set_ptr(end + FO['個人'], ('s', pid)); K.set_ptr(end + FO['表情'], ('s', expr))
    at = i['at'] + (rs if i['at'] >= end else 0)
    struct.pack_into('<H', K.data, at + 0x12, i['count'] + 1)
    struct.pack_into('<H', K.data, end + 0x10, i['count']); struct.pack_into('<H', K.data, end + 0x16, gmax + 1)
    K = IsFile(K.encode()); S = Schema(K)
open(OUT, 'wb').write(K.encode())
K2 = IsFile(open(OUT, 'rb').read()); S2 = Schema(K2); K0 = IsFile(open(VAN, 'rb').read()); S0 = Schema(K0)
i0 = [x for x in S0.inst if x['name'] == TN][0]; END = i0['rows'] + rs * i0['count']; ADD = rs * len(NEW)
mv = lambda x: x + ADD if x >= END else x
p0 = {mv(a): (k, (mv(v) if k == 'd' else K0.pstr(v))) for a, (k, v) in K0.ptr.items()}
p2 = {a: (k, (v if k == 'd' else K2.pstr(v))) for a, (k, v) in K2.ptr.items() if not (END <= a < END + ADD)}
assert p0 == p2
d0 = bytes(K0.data); d2 = bytes(K2.data[:END]) + bytes(K2.data[END + ADD:]); assert len(d0) == len(d2)
slots = {a + k for a in K0.ptr for k in range(8)}
diff = [x for x in range(len(d0)) if d0[x] != d2[x] and x not in slots]
assert diff == [i0['at'] + 0x12], diff
i2 = [x for x in S2.inst if x['name'] == TN][0]
rows = [[K2.pstr(K2.ptr[i2['rows'] + rs * r + 8][1])] + [str(cell(K2, i2['rows'] + rs * r, f)) for f in F] for r in range(i2['count'])]
assert [r[1:4] for r in rows[-len(NEW):]] == [[p, '[]', e] for p, e in NEW]
print('rows', i0['count'], '->', i2['count'], rows[-2:])
