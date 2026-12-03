"""Hub_000.bin, perch Fortuna, second try with the scripts in the right slot kinds. For each of the four perch rows:
the row in its original place becomes the army unit (PID_フォトナ; conditions 加入中 フォトナ + チャプター以後 3-2; action
Init_PerchFortuna in the first action slot) and a copy appended after it stays the game's facility person with the
extra condition !キャラ配置済 <unit row label>. Rows are taken in file order (the game's own bird rows rely on that),
so the facility Fortuna stands in whenever the unit row does not place her - she cannot go missing.
Also Credna's four seller rows: 加入中 dropped so 施設アクセス可拡張 fits in a condition slot (three at most)."""
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル'])
GP = 'キャラISM_A1_3部'; n = 0
for name in ('フォトナ市街地', 'フォトナ富裕区', 'フォトナ参道', 'フォトナ港'):
    if name + '_FW' in {lab(o) for o in rows_of(GP)}: continue
    a = [o for o in rows_of(GP) if lab(o) == name]; assert len(a) == 1 and s(a[0] + OFF['個人']) == 'PID_拠点_止まり木フォトナ'
    o = append_row(GP, rs, a[0])
    set_scripts(o, sl, [('チャプター以後', ['3', '2']), ('!キャラ配置済', [name + '_FW']), None, ('Init_PerchFortuna', [])])
    a = [o for o in rows_of(GP) if lab(o) == name][0]
    F.set_ptr(a + OFF['個人'], ('s', 'PID_フォトナ')); F.set_ptr(a + OFF['識別ラベル'], ('s', name + '_FW'))
    set_scripts(a, sl, [('加入中', ['フォトナ']), ('チャプター以後', ['3', '2']), None, ('Init_PerchFortuna', [])]); n += 1
m = 0
for o in rows_of('キャラ_A1_3部'):
    if (lab(o) or '').startswith('クレール_FW店A1_'):
        sc = get_scripts(o, sl)
        if [x[0] for x in sc] == ['曜日指定', '加入中', '!キャラ配置済', '施設アクセス可拡張', '施設開始拡張']:
            set_scripts(o, sl, [sc[0], sc[2], sc[3], sc[4]]); m += 1
open(P, 'wb').write(F.encode()); print('fortuna rows', n, 'credna rows', m)
