"""Part 3 unit shops, hub side: fixed rows in the wealthy district (A30, beside Anna's shop) for ten units, Credna at
her existing fixed spot in A1. Rotating sellers get one row per weekday (曜日指定) pointing at that day's shop list."""
import sys, struct, json, math
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
from dump import cell
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
N2P = json.load(open('/tmp/name2pid.json'))
DAYS = ['月', '火', '水', '木', '金', '土', '日']
ROT = ['Esmeralda', 'Leda', 'Talimun', 'Credna', 'Majide', 'Mu']; ONE = ['Dietrich', 'Fabio', 'Anatolia', 'Tialla']
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def pos(o): return tuple(struct.unpack_from('<f', F.data, o + OFF[k])[0] for k in ('配置座標', 'y', 'z', '角度'))
def has_pos(o): return (o + OFF['配置座標']) not in F.ptr and any(F.data[o + OFF['配置座標']:o + OFF['配置座標'] + 4])
G3 = 'キャラ_A30_3部'
anna = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]; ap = pos(anna)
taken = [pos(o) for o in rows_of(G3) if has_pos(o)]
cand = []
for lo_, n in F.labels:
    if n.startswith('キャラ') and 'A30' in n and '1部' in n:
        for o in rows_of(n):
            if has_pos(o):
                p = pos(o)
                if abs(p[1] - ap[1]) < 6.0 and 6 < math.dist(p[:3], ap[:3]) < 140: cand.append(p)
cand.sort(key=lambda p: math.dist(p[:3], ap[:3]))
picked = []
for p in cand:
    if all(math.dist(p[:3], q[:3]) >= 5.5 for q in picked + taken): picked.append(p)
    if len(picked) == 11: break
assert len(picked) == 11, len(picked)
def add(group, tmpl, pid, label, p, scripts):
    o = append_row(group, rs, tmpl)
    F.set_ptr(o + OFF['個人'], ('s', pid)); F.set_ptr(o + OFF['識別ラベル'], ('s', label))
    for k, v in zip(('配置座標', 'y', 'z', '角度'), p): struct.pack_into('<f', F.data, o + OFF[k], v)
    set_scripts(o, sl, scripts)
def shop(nm, sh): return [('加入中', [nm]), ('施設アクセス可拡張', ['Shop', sh]), ('施設開始拡張', ['月会話', 'Shop', sh])]
existing = {s(o + OFF['識別ラベル']) for g_ in (G3, 'キャラ_A1_3部') for o in rows_of(g_)}
n = 0; spots = {}
units = ['Theodora'] + ONE + ROT
for u, p in zip(units, picked):
    pid = N2P[u]; nm = pid[4:]; spots[u] = [round(x, 1) for x in p[:3]]
    if u == 'Theodora':
        lab = nm + '_FW店'
        if lab not in existing:
            a = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]
            add(G3, a, pid, lab, p, [('加入中', [nm]), ('施設アクセス可', ['LegionShop']), ('施設開始', ['月会話', 'LegionShop'])]); n += 1
    elif u in ONE:
        lab = nm + '_FW店'
        if lab not in existing:
            a = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]
            add(G3, a, pid, lab, p, shop(nm, 'FW_' + u)); n += 1
    else:
        for d in DAYS:
            lab = nm + '_FW店_' + d
            if lab in existing: continue
            a = [o for o in rows_of(G3) if s(o + OFF['識別ラベル']) == 'アンナさんの店'][0]
            add(G3, a, pid, lab, p, [('曜日指定', [d])] + shop(nm, 'FW_%s_%s' % (u, d))); n += 1
open(P, 'wb').write(F.encode())
json.dump(spots, open('/home/claude/p1rec/unit_shop_spots.json', 'w'), ensure_ascii=False)
print('rows added', n, 'anna', [round(x, 1) for x in ap[:3]], spots)
