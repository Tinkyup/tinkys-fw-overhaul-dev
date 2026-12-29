"""Check of nomved_data.py: nomved_check.py <romfs folder> <backup folder> [-v]. Compares every row and every text with the backup: only the
rows named below may differ, then checks the links between Nomved's own rows."""
from nomved_data import *
import re
import msbtx
from nomved_text import attr, SKILL, GIFTS
romfs, backup = Path(sys.argv[1]), Path(sys.argv[2]); verbose = '-v' in sys.argv; G = romfs / 'GameData'
def table(path):
    f = IsFile(path.read_bytes()); out = {}
    sc = Schema(f)
    for i in sc.inst:
        t = sc.types[i['type']]; rows = []
        for r in range(i['count']):
            o = i['rows'] + r * t['rs']
            v = []
            for x in t['fields']:
                if x[2] < 8 and not x[1].endswith(']') and (o + x[3] & ~7) in f.ptr: v.append(None); continue     # bytes of a pointer
                try: v.append(cell(f, o, x))
                except KeyError: v.append('?')
            k = key(f, o); rows.append((k if isinstance(k, str) else None, v))
        out[i['name']] = ([x[0] for x in t['fields']], rows)
    return out
def diff(a, b):
    """changed rows, new rows (old rows keep their order)"""
    ch, new, j = [], [], 0
    for i, x in enumerate(a):
        if j < len(b) and b[j] == x: j += 1; continue
        k = next((k for k in range(1, 10) if j + k < len(b) and b[j + k] == x), 0)
        if k: new += b[j:j + k]; j += k + 1
        else: ch.append((x, b[j])); j += 1
    new += b[j:]
    return ch, new
files = sorted(p.relative_to(backup).as_posix() for p in backup.rglob('*') if p.is_file())
found = {}
for rel in files:
    if not rel.endswith('.bin') or 'Timeline' in rel or 'Growth' in rel or 'Reliance' in rel or 'HubDispos' in rel: continue
    a, b = table(backup / rel), table(romfs / rel); assert list(a) == list(b)
    for name in a:
        assert a[name][0] == b[name][0]; ch, new = diff(a[name][1], b[name][1])
        if ch or new:
            found[rel.split('/')[-1], name] = (len(ch), len(new))
            for x, y in ch:
                d = {f: (p, q) for f, p, q in zip(a[name][0], x[1], y[1]) if p != q}; print(rel, name, 'changed', y[0], {k: v for k, v in d.items() if len(str(v)) < 400})
            if verbose or name != 'スキル':
                for y in new: print(rel, name, 'new', y[0], [v for v in y[1] if v not in (None, 0, [], '')])
print(found)
r0, r1 = table(backup / 'GameData/Reliance.bin'), table(G / 'Reliance.bin')
for name in r0:
    a, b = r0[name][1], r1[name][1]
    if name == '支援一覧':
        assert len(b) == len(a) + 1 and all(x[1][0] == y[1][0][:-1] and x[0] == y[0] for x, y in zip(a, b)) and {len(y[1][0]) for y in b} == {len(b)}
        assert {k: v[0][-1] for k, v in b if v[0][-1] != '01'} == {RID: '00', **{'RID_' + k[4:]: '03' for k in PAIRS}}; print('support list', len(b)); continue
    ch, new = diff(a, b)
    if ch or new: print('Reliance', name, 'changed', [y for x, y in ch], 'new', new if len(new) < 6 else (len(new), new[0], new[-1]))
f = IsFile((G / 'Growth.bin').read_bytes()); h = f.find_label(LID); b = f.target(h + 32)[1]
S_ = SK(str(G / 'Skill.bin')); P = SK(str(G / 'Person.bin')); Q = SK(str(G / 'Profile.bin')); I = SK(str(G / 'Item.bin'))
L = [(*f.data[b + 72 * j + 32:b + 72 * j + 35], f.target(b + 72 * j + 40)[1]) for j in range(struct.unpack_from('<H', f.data, h + 18)[0])]
assert all(k in S_.rows for *_, k in L); print('learnset', len(L), [x for x in L if x[0]], [x[3][4:] for x in L if x[1] in (1, 6)])
def every(path):
    f = IsFile(path.read_bytes()); i = [i for i in Schema(f).inst if i['name'] == '技能習得'][0]
    out = {}
    for h in range(i['rows'], i['rows'] + 48 * i['count'], 48):
        n = struct.unpack_from('<H', f.data, h + 18)[0]; b = f.target(h + 32)[1] if n else 0
        out[key(f, h)] = [(*f.data[q + 32:q + 35], f.target(q + 40)[1]) for q in range(b, b + 72 * n, 72)]
    return out
x, y = every(backup / 'GameData/Growth.bin'), every(G / 'Growth.bin'); assert all(y[k] == v for k, v in x.items()) and set(y) - set(x) == {LID}
number = {k: struct.unpack_from('<H', S_.K.data, o + 22)[0] for k, o in S_.rows.items()}
assert len(set(number.values())) == len(number) and max(number.values()) == number[PAD] and all(number[k] < number[PAD] for k in (CLS, LOW, BASE, PRE, HEAL, HEAL2, AURA))
assert P.get(PID, 20) == RID and P.get(PID, 21) == PR and all(k in S_.rows for k in P.get(PID, 13)) and all(k in I.rows for k in P.get(PID, 11) + Q.get(PR, 40))
serial = [P.get(k, 2) for k in P.rows if k and P.get(k, 3) & 1]; print('playable people', len(serial), 'growths', [P.get(PID, j) for j in range(87, 96)], 'total', sum(P.get(PID, j) for j in range(87, 96)))
# hub
src = (ROOT / 'p1rec/build_hub2.py').read_text().split('log=[]')[0]; line, = [x for x in src.splitlines() if x.startswith("P='")]
def hubrows(p):
    ns = {}; exec(src.replace(line, 'P=%r' % str(p)), ns); F, (rs, slots) = ns['F'], ns['CH']; out = {}
    for o, n in F.labels:
        if not n.startswith('キャラ'): continue
        try: lo, c, b = ns['grp'](n)
        except Exception: continue
        out[n] = [(ns['s'](b + rs * r + 32), ns['s'](b + rs * r + 40), struct.unpack_from('<4f', F.data, b + rs * r + 80), ns['get_scripts'](b + rs * r, slots)) for r in range(c)]
    return out
x, y = hubrows(backup / 'GameData/HubDispos/Hub_000.bin'), hubrows(G / 'HubDispos/Hub_000.bin'); assert list(x) == list(y)
for n in x:
    ch, new = diff(x[n], y[n])
    if ch or new: print(n, 'changed', [q for p, q in ch], 'new', new, 'at', [y[n].index(q) for q in new])
# texts
voices = set()
for lang in ('USen', 'CNzh'):
    count = 0
    for rel in files:
        if not rel.startswith('Msg/' + lang): continue
        a, b = msbtx.load(str(backup / rel))[0], msbtx.load(str(romfs / rel))[0]; fn = rel.split('/')[-1].split('.')[0]
        sig = lambda m, i: (m.texts[i], [attr(m, i, z) for z in range(len(m.atr_pos))] if m.atr else [])
        for k, i in a.labels.items():
            if sig(a, i) != sig(b, b.labels[k]): assert not a.texts[i].strip(b'\0') and '_Nom' in k, (fn, k)
        for k, i in b.labels.items():
            if k in a.labels and sig(a, a.labels[k]) == sig(b, i): continue
            t = b.texts[i].split(b'\0')[0].decode(); assert t, k; count += 1; at = [attr(b, i, z) for z in range(len(b.atr_pos))]
            assert not any(re.search('シンラ|リンド|Shi|Lin', v) for v in at) or fn == 'Achievement', (k, at); assert not at[14] and not at[15]
            assert '_Nom' in k or 'Recruit_7' in k or k in SKILL or k == GIFTS[0], k
            if at[3]:
                assert at[3] == NM
                if not k.startswith('MID_LGA_') and fn != 'Die': n = b.atr_recs[i][53]; assert 1 <= n <= 40, (k, n); voices.add(n)
            if lang == 'CNzh': assert not re.search('[A-Za-z]', re.sub('<TH>|<BLN>|HP|OFF', '', t)), (k, t)
            wide = {'Ending': (46, 22), 'Skill': (55, 24), 'Achievement': (55, 24)}.get(fn, (46, 22))[lang == 'CNzh']
            assert max(map(len, t.replace('<BLN>', '').split('\n'))) <= wide and (len(t.split('\n')) <= 3 or fn == 'Ending'), (k, t)
            if verbose: print(lang, fn, k, repr(t), at[3], b.atr_recs[i][53])
        missing = {k.replace('_Shi', '_Nom') for k in b.labels if re.search('_Shi0?(?:_|$)', k) and not re.search('MID_EV_|_Career_', k)} - set(b.labels); assert fn == 'Skill' or not missing, missing
    print(lang, count, 'new or filled texts, every other text unchanged')
print('voice reactions used', sorted(voices)); print('OK')
