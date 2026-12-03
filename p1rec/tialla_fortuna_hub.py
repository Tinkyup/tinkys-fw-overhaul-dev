"""Hub_000.bin: (1) Tialla's exchange row becomes seven weekday rows (曜日指定), the form Dietrich / Cai / Theodora
have - the sellers with weekday rows are the ones that show the exchange icon and sit in the top rows, the one seller
with a plain row (Tialla) did not. Same spot, same list FW_Tialla every day.
(2) The perch attendant in Part 3 is the facility person PID_拠点_止まり木フォトナ (a copy of Fortuna that is not an army
unit, so no gifts and no status). Each of her four rows gets a twin with the army unit PID_フォトナ, used while Fortuna
is in the army (加入中); the facility-person row is kept for when she is not (!加入中)."""
import struct
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル'])
DAYS = ['月', '火', '水', '木', '金', '土', '日']; n = 0
G3 = 'キャラ_A30_3部'
base = [('加入中', ['ティアラ']), ('施設アクセス可拡張', ['Firm', 'FW_Tialla']), ('施設開始拡張', ['月会話', 'Firm', 'FW_Tialla'])]
r = [o for o in rows_of(G3) if lab(o) == 'ティアラ_FW店']
if r:
    assert get_scripts(r[0], sl) == base, get_scripts(r[0], sl)
    F.set_ptr(r[0] + OFF['識別ラベル'], ('s', 'ティアラ_FW店_月')); set_scripts(r[0], sl, [('曜日指定', ['月'])] + base); n += 1
for d in DAYS[1:]:
    if 'ティアラ_FW店_' + d in {lab(o) for o in rows_of(G3)}: continue
    a = [o for o in rows_of(G3) if lab(o) == 'ティアラ_FW店_月'][0]
    o = append_row(G3, rs, a); F.set_ptr(o + OFF['識別ラベル'], ('s', 'ティアラ_FW店_' + d)); set_scripts(o, sl, [('曜日指定', [d])] + base); n += 1
GP = 'キャラISM_A1_3部'; m = 0
orig = [('チャプター以後', ['3', '2']), ('Init_PerchFortuna', [])]
for name in ('フォトナ市街地', 'フォトナ富裕区', 'フォトナ参道', 'フォトナ港'):
    if name + '_FW' in {lab(o) for o in rows_of(GP)}: continue
    a = [o for o in rows_of(GP) if lab(o) == name][0]
    assert s(a + OFF['個人']) == 'PID_拠点_止まり木フォトナ' and get_scripts(a, sl) == orig, get_scripts(a, sl)
    set_scripts(a, sl, [('!加入中', ['フォトナ'])] + orig)
    a = [o for o in rows_of(GP) if lab(o) == name][0]
    o = append_row(GP, rs, a)
    F.set_ptr(o + OFF['個人'], ('s', 'PID_フォトナ')); F.set_ptr(o + OFF['識別ラベル'], ('s', name + '_FW'))
    set_scripts(o, sl, [('加入中', ['フォトナ'])] + orig); m += 1
open(P, 'wb').write(F.encode())
print('tialla rows', n, 'fortuna twins', m)
