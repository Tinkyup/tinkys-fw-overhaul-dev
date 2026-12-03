"""Hub_000.bin: every character row has six script slots, and the game's own file is strict about them: the first three
hold conditions (曜日指定, 加入中, 自由行動, 施設アクセス可拡張, ...), the last three hold what the row does (月会話,
施設開始拡張, Init_*, 接触アクセス, ...). Rows written by the mod's builders packed their scripts from the first slot
on, so some rows had an action in a condition slot (the row then never applies: the perch Fortuna vanished, Tialla's
plain seller row had no icon) or a condition in an action slot (never checked). This pass re-lays each such row:
conditions in order into slots 1-3, actions in order into slots 4-6. Classes are taken from the game's file."""
import sys, struct, collections
exec(open('/tmp/hb.py').read())
V = '/home/claude/gd/x/GameData/HubDispos/Hub_000.bin'
v, names = dump(V)
si = [i for i, n in enumerate(names) if n == 'スクリプト']
cls = collections.defaultdict(set)
for g in v:
    for r in v[g]:
        for k, i in enumerate(si):
            if r[i] not in ('None', '0', ''): cls[r[i].lstrip('!')].add('cond' if k < 3 else 'act')
mixed = [n for n, c in cls.items() if len(c) > 1]; assert not mixed, mixed
src = open('/home/claude/p1rec/build_hub2.py').read().split("log=[]")[0]
exec(src)
t = [S.types[i['type']] for i in S.inst if i['name'] == '配置'][0]; FL = t['fields']; rs, sl = CH
LAB = [f[3] for f in FL if f[0] == '識別ラベル'][0]
APPLY = 'apply' in sys.argv; fixed = []; manual = []
def slots_of(o):
    out = []
    for so, ao in sl:
        if (o + so) not in F.ptr: out.append(None); continue
        name = s(o + so); n, es = struct.unpack_from('<HH', F.data, o + ao)
        args = [s(F.target(o + ao + 8)[1] + 8 * q) for q in range(n)] if n else []
        out.append((name, args))
    return out
for lo, gname in list(F.labels):
    if not gname.startswith('キャラ'): continue
    try: lo2, c, b = grp(gname)
    except Exception: continue
    for k in range(c):
        o = b + rs * k; cur = slots_of(o)
        kinds = [None if x is None else cls.get(x[0].lstrip('!')) for x in cur]
        if any(x is not None and not kk for x, kk in zip(cur, kinds)): manual.append((gname, s(o + LAB), 'unknown script', cur)); continue
        wrong = [j for j, (x, kk) in enumerate(zip(cur, kinds)) if x is not None and ('cond' if j < 3 else 'act') not in kk]
        if not wrong: continue
        conds = [x for x, kk in zip(cur, kinds) if x is not None and 'cond' in kk]; acts = [x for x, kk in zip(cur, kinds) if x is not None and 'act' in kk]
        if len(conds) > 3 or len(acts) > 3: manual.append((gname, s(o + LAB), 'too many', cur)); continue
        new = conds + [None] * (3 - len(conds)) + acts
        fixed.append((gname, s(o + LAB), [x[0] for x in cur if x], [None if x is None else x[0] for x in new]))
        if APPLY:
            set_scripts(o, sl, new); assert slots_of(o) == new + [None] * (6 - len(new)), (slots_of(o), new)
if APPLY: open(P, 'wb').write(F.encode())
print('rows re-laid', len(fixed), 'need a decision', len(manual))
for x in manual: print('MANUAL', x[0], x[1], x[2], [(a[0], a[1]) for a in x[3] if a])
c = collections.Counter((tuple(x[2]), tuple(x[3])) for x in fixed)
for (a, b2), n in c.most_common(): print(n, a, '->', b2, [x[1] for x in fixed if tuple(x[2]) == a][:4])
