"""Hub_000.bin: Anatolia's and Fabio's seller rows become weekday rows (曜日指定) like the other sellers, but only on four
weekdays each; on the other three they have no seller row and roam the city like any army unit (their wandering talk
still opens the shop). Anatolia at her spot Mon / Tue / Thu / Sat, Fabio at his Tue / Wed / Fri / Sun."""
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル'])
G3 = 'キャラ_A30_3部'; n = 0
PLAN = {'アナトリア': (['月', '火', '木', '土'], 'Firm', 'FW_Anatolia'), 'ファビオ': (['火', '水', '金', '日'], 'Shop', 'FW_Fabio')}
for who, (days, ft, shop) in PLAN.items():
    base = [('加入中', [who]), ('施設アクセス可拡張', [ft, shop]), ('施設開始拡張', ['月会話', ft, shop])]
    r = [o for o in rows_of(G3) if lab(o) == who + '_FW店']
    if r:
        assert get_scripts(r[0], sl) == base, get_scripts(r[0], sl)
        F.set_ptr(r[0] + OFF['識別ラベル'], ('s', who + '_FW店_' + days[0])); set_scripts(r[0], sl, [('曜日指定', [days[0]])] + base); n += 1
    for d in days[1:]:
        if who + '_FW店_' + d in {lab(o) for o in rows_of(G3)}: continue
        a = [o for o in rows_of(G3) if lab(o) == who + '_FW店_' + days[0]][0]
        o = append_row(G3, rs, a); F.set_ptr(o + OFF['識別ラベル'], ('s', who + '_FW店_' + d)); set_scripts(o, sl, [('曜日指定', [d])] + base); n += 1
open(P, 'wb').write(F.encode())
print('rows', n)
