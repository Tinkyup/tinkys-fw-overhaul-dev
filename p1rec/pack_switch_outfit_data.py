"""This merge supplies the per-unit Outfit button. The original global switch is fixed OFF.

Historical implementation notes follow.
One pack, step 4 data (owner 2026-12-03; owner: AssetTable rows OK, class-change list fixed). Package-time merge of the
with-outfits (W) and no-outfits (N, make_exclude.py) looks into one tree, read by pack_switch_outfit_code.py:
  usage: pack_switch_outfit_data.py <W tree> <N tree> <out tree>   (trees = .../04007EF01F8AE000; writes AssetTable.bin and
  Person.bin into <out tree>/Mods/romfs/GameData/; out may be W itself)
Keys from the code: FWSW present while Original Outfits is OFF (mod looks); FWT3 (a per-person key, outfit_cycle_code.py; until
2026-12-03 the global key FWTS) present while it is OFF or Part == 3, or forced per unit by the outfit choice (values 3 / 4).
AssetTable, built from N's file (rows 0..len(W)-1 align one to one with W; N has extra rows at the end):
- equal rows: kept.
- rows whose only difference is 条件 and where N's 条件 with '3部' -> 'FWT3' / '!3部' -> '!FWT3' behaves like W when FWT3 is
  present (alternatives with !FWT3 dropped, FWT3 removed, alternatives holding AID_無効_三部化 never match; compared as sets of
  token sets) -> the converted 条件 (FWT3 is exactly 3部 while the switch is ON, so the row behaves as N).
- any other differing row with a 条件: N's row gets !FWSW in every alternative and W's row is inserted right after it with
  FWSW in every alternative (only one of the two can match; same table position). New rows get new ids (+0x16 = max + 1..).
- rows with no 条件 in either table (used by name only): W's version (logged; cannot be switched by data).
- N's extra rows: !FWSW added to every alternative.
- Row index +0x10 = position afterwards.
Person 前期 / 後期デフォルト兵種 (fields 8 / 9): where W and N differ, W's list + a second copy of W's first entry (the
sentinel; W's first entry must be unique in W's list) + N's list (pack_switch_outfit_code.py scans after the sentinel while
Original Outfits is ON). Every other Person cell = W.
Checks: every merged row, with the keys evaluated, gives W's row (switch OFF) and N's row (switch ON, Part != 3 and == 3);
the Person lists decode back to W / N."""
import sys, os, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
from isfile import IsFile
from isschema import Schema
from transplant import Merger
W, N, O = sys.argv[1:4]
GD = lambda t: t + '/Mods/romfs/GameData/'
DEAD = 'AID_無効_三部化'
# ---------------- AssetTable plan
AW, AN = SK(GD(W) + 'AssetTable.bin'), SK(GD(N) + 'AssetTable.bin')
rs = AW.t['rs']; F = AW.F; assert [f[0] for f in F] == [f[0] for f in AN.F] and F[0][0] == '条件'
rw = lambda Q, r: [cell(Q.K, Q.i['rows'] + rs * r, f) for f in F]
nW, nN = AW.i['count'], AN.i['count']; assert nN >= nW
def norm(cond, fwts):
    out = set()
    for alt in (cond or []):
        if DEAD in alt: continue
        a = list(alt)
        if fwts is True:
            if '!FWT3' in a: continue
            a = [t for t in a if t != 'FWT3']
        out.add(frozenset(a))
    return out
conv = lambda cond: [[{'3部': 'FWT3', '!3部': '!FWT3'}.get(t, t) for t in alt] for alt in (cond or [])]
addtok = lambda cond, tok: [list(alt) + [tok] for alt in cond]
kinds = {}; stats = {'same': 0, 'fwts': 0, 'dup': 0, 'nameonly': 0}
for r in range(nW):
    w, n = rw(AW, r), rw(AN, r)
    assert 'FWT3' not in str(n[0]) + str(w[0]) and 'FWSW' not in str(n[0]) + str(w[0])
    if w == n: kinds[r] = ('same',); stats['same'] += 1; continue
    if not n[0] and not w[0]: kinds[r] = ('nameonly',); stats['nameonly'] += 1; continue
    if w[1:] == n[1:] and norm(conv(n[0]), True) == norm(w[0], None):
        kinds[r] = ('fwts', conv(n[0])); stats['fwts'] += 1; continue
    assert n[0] and w[0], ('row with 条件 in only one table', r)
    kinds[r] = ('dup', addtok(n[0], '!FWSW'), addtok(w[0], 'FWSW')); stats['dup'] += 1
print('AssetTable', stats, 'N extra rows', nN - nW, '| name-only rows kept as W:',
      [r for r in kinds if kinds[r][0] == 'nameonly'], '| dup rows:', [r for r in kinds if kinds[r][0] == 'dup'])
# ---------------- build from N's file
D = IsFile(open(GD(N) + 'AssetTable.bin', 'rb').read()); mg = Merger(D, AW.K)
SHEET = Schema(D).inst[0]['name']
_I = [Schema(D).inst[0]]
def I(refresh=False):
    if refresh: _I[0] = Schema(D).inst[0]
    return _I[0]
ro = lambda row: _I[0]['rows'] + rs * row
cpos = F[0][-1]
def set_cond(row, cond):
    a = ro(row) + cpos
    D.ptr.pop(a + 8, None)
    outer = D.append(bytes(16 * len(cond)))
    for m, alt in enumerate(cond):
        inner = D.append(bytes(8 * len(alt)))
        for q, t in enumerate(alt): D.set_ptr(inner + 8 * q, ('s', t))
        struct.pack_into('<HH', D.data, outer + 16 * m, len(alt), 8); D.set_ptr(outer + 16 * m + 8, ('d', inner))
    struct.pack_into('<HH', D.data, a, len(cond), 16); D.set_ptr(a + 8, ('d', outer))
maxid = max(struct.unpack_from('<H', D.data, ro(r) + 0x16)[0] for r in range(I()['count']))
shift = 0; srcW = lambda r: AW.i['rows'] + rs * r; where = {}
for r in range(nW):
    k = kinds[r]; d = r + shift; where[r] = d
    if k[0] == 'nameonly':
        keep = struct.unpack_from('<H', D.data, ro(d) + 0x16)[0]
        mg.copy_bytes(srcW(r), ro(d), rs); struct.pack_into('<H', D.data, ro(d) + 0x16, keep)
    elif k[0] == 'fwts': set_cond(d, k[1])
    elif k[0] == 'dup':
        set_cond(d, k[1])
        mg.insert_rows(SHEET, None, [srcW(r)], rs, at_index=d + 1); shift += 1; I(True)
        set_cond(d + 1, k[2]); maxid += 1; struct.pack_into('<H', D.data, ro(d + 1) + 0x16, maxid)
for r in range(nW, nN):
    d = r + shift; where[r] = d; set_cond(d, addtok(rw(AN, r)[0], '!FWSW'))
cnt = I(True)['count']
for row in range(cnt): struct.pack_into('<H', D.data, ro(row) + 0x10, row)
os.makedirs(GD(O), exist_ok=True)
# The reference tree predates the three detailed aura bindings. Only
# append the three model keys, preserving all preexisting reference rows.
sc = Schema(AW.K)
info = sc.inst[1]
info_size = sc.types[info['type']]['rs']
dest_info = Schema(D).inst[1]
assert info['count'] == 310 and dest_info['count'] == 307
models = ('CD_010x', 'CD_002x', 'CD_005x')
offsets = [AW.K.find_label(model) for model in models]
assert offsets == [info['rows'] + i * info_size for i in range(307,310)]
mg.insert_rows(info['name'], None, offsets, info_size)
open(GD(O) + 'AssetTable.bin', 'wb').write(D.encode())
# ---------------- verify AssetTable
X = SK(GD(O) + 'AssetTable.bin'); assert X.i['count'] == nN + stats['dup']
def ev(cond, fwsw, fwts):   # -> set of matchable alternatives (token sets) with FWSW / FWT3 evaluated (fwts None = 3部 itself)
    out = set()
    for alt in (cond or []):
        a = list(alt)
        if ('FWSW' in a and not fwsw) or ('!FWSW' in a and fwsw): continue
        a = [t for t in a if t not in ('FWSW', '!FWSW')]
        a = [{'FWT3': '3部', '!FWT3': '!3部'}.get(t, t) for t in a] if fwts is None else a
        if fwts is True:
            if '!FWT3' in a: continue
            a = [t for t in a if t != 'FWT3']
        if DEAD in a: continue
        out.add(frozenset(a))
    return out
xr = lambda r: [cell(X.K, X.i['rows'] + rs * r, f) for f in F]
ids = [struct.unpack_from('<H', X.K.data, X.i['rows'] + rs * r + 0x16)[0] for r in range(X.i['count'])]
assert len(set(ids)) == len(ids), 'row ids not unique'
for r in range(nW):
    w, n, k, d = rw(AW, r), rw(AN, r), kinds[r], where[r]
    x = xr(d)
    if k[0] == 'nameonly': assert x == w, r; continue
    if k[0] == 'same': assert x == n, r; continue
    if k[0] == 'fwts':
        assert x[1:] == w[1:] == n[1:], r
        assert ev(x[0], True, True) == norm(w[0], None) and ev(x[0], False, None) == norm(n[0], None), ('fwts', r)
        continue
    y = xr(d + 1)       # dup: N's version at d, W's version at d + 1
    assert x[1:] == n[1:] and y[1:] == w[1:], ('dup fields', r)
    assert not ev(x[0], True, True) and ev(x[0], False, None) == norm(n[0], None), ('dup N', r)
    assert ev(y[0], True, True) == norm(w[0], None) and not ev(y[0], False, None), ('dup W', r)
for r in range(nW, nN):
    x = xr(where[r]); n = rw(AN, r)
    assert x[1:] == n[1:] and not ev(x[0], True, True) and ev(x[0], False, None) == norm(n[0], None), ('extra', r)
print('AssetTable written:', X.i['count'], 'rows; checked against W (switch off) and N (switch on)')
# ---------------- Person
PW, PN = SK(GD(W) + 'Person.bin'), SK(GD(N) + 'Person.bin')
assert [PW.F[j][0] for j in (8, 9)] == ['前期デフォルト兵種', '後期デフォルト兵種']
assert [k for k in PW.rows if k] == [k for k in PN.rows if k]
P = SK(GD(W) + 'Person.bin'); n_ch = 0
for k in [k for k in PW.rows if k]:
    for j in (8, 9):
        w, nn = list(PW.get(k, j) or []), list(PN.get(k, j) or [])
        if w == nn: continue
        assert w and w.count(w[0]) == 1, (k, j)
        P.strs(k, j, w + [w[0]] + nn); n_ch += 1
P.save(GD(O) + 'Person.bin')
Q = SK(GD(O) + 'Person.bin')
for k in [k for k in PW.rows if k]:
    for j in range(len(PW.F)):
        if j not in (8, 9): assert Q.get(k, j) == PW.get(k, j), (k, j)
    for j in (8, 9):
        q, w, nn = list(Q.get(k, j) or []), list(PW.get(k, j) or []), list(PN.get(k, j) or [])
        if w == nn: assert q == w; continue
        s = q.index(q[0], 1); assert q[:s] == w and q[s + 1:] == nn, (k, j)
print('Person lists with sentinel + base list:', n_ch)
