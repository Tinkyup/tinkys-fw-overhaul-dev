"""Hub_000.bin: the perch Fortuna rows go back to the game's own form. The four twin rows with the army unit
PID_フォトナ are removed and the !加入中 condition is taken off the four facility-person rows (owner: with the twin rows
Fortuna was gone from every perch)."""
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル'])
GP = 'キャラISM_A1_3部'; orig = [('チャプター以後', ['3', '2']), ('Init_PerchFortuna', [])]; n = m = 0
for name in ('フォトナ市街地', 'フォトナ富裕区', 'フォトナ参道', 'フォトナ港'):
    r = [o for o in rows_of(GP) if lab(o) == name + '_FW']
    if r: delete_rows(GP, rs, [r[0]]); n += 1
    a = [o for o in rows_of(GP) if lab(o) == name][0]
    if get_scripts(a, sl) != orig:
        assert get_scripts(a, sl) == [('!加入中', ['フォトナ'])] + orig, get_scripts(a, sl)
        set_scripts(a, sl, orig); m += 1
open(P, 'wb').write(F.encode()); print('twin rows removed', n, 'rows restored', m)
