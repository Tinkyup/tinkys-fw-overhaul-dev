"""Hub_000.bin: Credna's seller rows move from her city spot (キャラ_A1_3部) to the Summit (キャラ_A30_3部) and use Anna's
spot on the days Anna is away: Credna Mon / Wed / Fri / Sun, Anna Tue / Thu / Sat, same position and facing."""
import struct
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル', '配置座標', 'y', 'z', '角度')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル']) or ''
G1 = 'キャラ_A1_3部'; G3 = 'キャラ_A30_3部'
old = [o for o in rows_of(G1) if lab(o).startswith('クレール_FW店A1_')]
if old: delete_rows(G1, rs, old)
anna = [o for o in rows_of(G3) if lab(o) == 'アンナさんの店']; assert sorted(get_scripts(o, sl)[0][1][0] for o in anna) == sorted('火木土')
ap = bytes(F.data[anna[0] + OFF['配置座標']:anna[0] + OFF['配置座標'] + 4]), [bytes(F.data[anna[0] + OFF[k]:anna[0] + OFF[k] + 4]) for k in ('y', 'z', '角度')]
n = 0
for d in '月水金日':
    if 'クレール_FW店_' + d in {lab(o) for o in rows_of(G3)}: continue
    a = [o for o in rows_of(G3) if lab(o).startswith('ティアラ_FW店_')][0]
    o = append_row(G3, rs, a)
    anna0 = [x for x in rows_of(G3) if lab(x) == 'アンナさんの店'][0]
    for k in ('配置座標', 'y', 'z', '角度'): F.data[o + OFF[k]:o + OFF[k] + 4] = F.data[anna0 + OFF[k]:anna0 + OFF[k] + 4]
    F.set_ptr(o + OFF['個人'], ('s', 'PID_クレール')); F.set_ptr(o + OFF['識別ラベル'], ('s', 'クレール_FW店_' + d))
    set_scripts(o, sl, [('曜日指定', [d]), ('!キャラ配置済', ['クレール']), ('施設アクセス可拡張', ['Shop', 'FW_Credna_' + d]), ('施設開始拡張', ['月会話', 'Shop', 'FW_Credna_' + d])]); n += 1
open(P, 'wb').write(F.encode()); print('city rows removed', len(old), 'summit rows', n)
