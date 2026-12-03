"""Hub_000.bin: the sellers alternate at their spots. Group A stands at the spot Mon / Wed / Fri / Sun, group B on
Tue / Thu / Sat; on the other days a seller has no seller row and roams (the wandering talk opens the shop).
A: Cai, Dietrich, Esmeralda, Talimun, Mu, Anatolia, Orchel. B: Theodora, Tialla, Leda, Majide, Credna, Fabio.
Each seller's rows are rebuilt from one of its existing rows: the weekday condition and any '_<weekday>' list name
in the arguments are rewritten, everything else (spot, person, scripts, slots) is kept."""
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
OFF = {f[0]: f[3] for f in FL if f[0] in ('個人', '識別ラベル')}
def rows_of(name):
    lo, c, b = grp(name); return [b + rs * k for k in range(c)]
def lab(o): return s(o + OFF['識別ラベル']) or ''
A = '月水金日'; B = '火木土'
PLAN = [('キャラ_A30_3部', 'カイ_FW店_', A), ('キャラ_A30_3部', 'ディートリヒ_FW店_', A), ('キャラ_A30_3部', 'エスメラルダ_FW店_', A), ('キャラ_A30_3部', 'タリムーン_FW店_', A),
        ('キャラ_A30_3部', 'ムウ_FW店_', A), ('キャラ_A30_3部', 'アナトリア_FW店_', A), ('キャラ_A30_3部', 'オルヘル_FW店_', A),
        ('キャラ_A30_3部', 'セオドラ_FW店_', B), ('キャラ_A30_3部', 'ティアラ_FW店_', B), ('キャラ_A30_3部', 'レダ_FW店_', B), ('キャラ_A30_3部', 'マジーデ_FW店_', B),
        ('キャラ_A1_3部', 'クレール_FW店A1_', B), ('キャラ_A30_3部', 'ファビオ_FW店_', B)]
def conv(sc, old, new):
    out = []
    for name, args in sc:
        if name == '曜日指定': out.append((name, [new]))
        else: out.append((name, [a[:-1] + new if a.endswith('_' + old) else a for a in args]))
    return out
for g, pre, days in PLAN:
    rows = [o for o in rows_of(g) if lab(o).startswith(pre)]; assert rows, pre
    have = ''.join(lab(o)[-1] for o in rows)
    if sorted(have) == sorted(days): continue
    keep = rows[0]; old = lab(keep)[-1]; sc = get_scripts(keep, sl)
    assert len(sc) == 4 and sc[0] == ('曜日指定', [old]) and sc[3][0] == '施設開始拡張' and sc[2][0] == '施設アクセス可拡張', sc
    delete_rows(g, rs, rows[1:])
    keep = [o for o in rows_of(g) if lab(o).startswith(pre)]; assert len(keep) == 1; keep = keep[0]
    F.set_ptr(keep + OFF['識別ラベル'], ('s', pre + days[0])); set_scripts(keep, sl, conv(sc, old, days[0]))
    for d in days[1:]:
        a = [o for o in rows_of(g) if lab(o) == pre + days[0]][0]
        o = append_row(g, rs, a); F.set_ptr(o + OFF['識別ラベル'], ('s', pre + d)); set_scripts(o, sl, conv(sc, old, d))
open(P, 'wb').write(F.encode())
