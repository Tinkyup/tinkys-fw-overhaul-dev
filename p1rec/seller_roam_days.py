"""Hub_000.bin: every seller roams on three weekdays. The seller row of those days is removed, so on them the unit
uses the free-roam spots like any army unit; the wandering talk (Script/hub/HubXml_Character) opens the same shop.
Anatolia and Fabio already have their own three days (anatolia_fabio_hub.py)."""
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル'])
ROAM = {('キャラ_A30_3部', 'カイ_FW店_'): '火木日', ('キャラ_A30_3部', 'セオドラ_FW店_'): '月水土', ('キャラ_A30_3部', 'ディートリヒ_FW店_'): '水金日',
        ('キャラ_A30_3部', 'ティアラ_FW店_'): '火木土', ('キャラ_A30_3部', 'エスメラルダ_FW店_'): '月木日', ('キャラ_A30_3部', 'レダ_FW店_'): '火金土',
        ('キャラ_A30_3部', 'タリムーン_FW店_'): '水土日', ('キャラ_A30_3部', 'マジーデ_FW店_'): '月火金', ('キャラ_A30_3部', 'ムウ_FW店_'): '水木土',
        ('キャラ_A1_3部', 'クレール_FW店A1_'): '月金日'}
n = 0
for (g, pre), days in ROAM.items():
    for d in days:
        r = [o for o in rows_of(g) if lab(o) == pre + d]
        if not r: continue
        assert get_scripts(r[0], sl)[0] == ('曜日指定', [d]), get_scripts(r[0], sl)
        delete_rows(g, rs, [r[0]]); n += 1
open(P, 'wb').write(F.encode())
print('rows removed', n)
