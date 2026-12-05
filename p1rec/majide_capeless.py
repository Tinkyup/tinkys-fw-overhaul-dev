"""Owner 2026-12-05: "majide: make the cape-less the default look for both part 1 and part 3".
Base game: his own outfit row (AID_マジーデ + JID_無職 / デフォルト衣装 / デモ / 拠点) has the cape-less body CD_095(-A); the
caped CD_095 comes only with the variant AID_マジーデマント有り (outfit button value 5, outfit_alt_data.py 'alt'). The mod's
AssetTable (Nov 2026, "Majide always wears his caped outfit") had set CD_095 on that row and on the four preview rows that
are CD_095(-A) in the base game. He has no Part 3-only outfit row (not in P3_PIDS), so that one row is his own-outfit look
in every Part.
Change: those rows go back to CD_095(-A), matched against the base game's AssetTable (gd/x) by every other cell; the
variant row stays CD_095. Both AssetTables; backups p1rec/bak_majidecapeless/; idempotent; diffed against the backup."""
import sys, os, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72'): sys.path.insert(0, q)
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_majidecapeless/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
OLD, NEW = 'CD_095', 'CD_095(-A)'
V = IsFile(open('/home/claude/gd/x/GameData/AssetTable.bin', 'rb').read()); VS = Schema(V); vi = VS.inst[0]; vt = VS.types[vi['type']]
VN = [f[0] for f in vt['fields']]; VB = VN.index('体モデル')
vrows = [[cell(V, vi['rows'] + vt['rs'] * r, f) for f in vt['fields']] for r in range(vi['count'])]
targets = [(r, v) for r, v in enumerate(vrows) if v[VB] == NEW]
assert len(targets) == 5, len(targets)
os.makedirs(BK, exist_ok=True)
for n, path in enumerate(FILES):
    bk = BK + 'asset%d.bin' % n
    if not os.path.exists(bk): shutil.copy(path, bk)
    K = IsFile(open(path, 'rb').read()); S = Schema(K); inst = S.inst[0]; t = S.types[inst['type']]; rs = t['rs']
    FN = [f[0] for f in t['fields']]; assert FN == VN; FB = t['fields'][VB]
    rows = [[cell(K, inst['rows'] + rs * r, f) for f in t['fields']] for r in range(inst['count'])]
    hit, used = [], set()
    for vr, v in targets:   # identical rows exist (preview copies): take the nearest row at or after the base row's index
        want = v[:VB] + [OLD] + v[VB + 1:]; done = v
        c = sorted((r for r in range(vr, len(rows)) if r not in used and rows[r] in (want, done)), key=lambda r: r - vr)
        assert c and c[0] - vr <= 8, ('no row for', vr, c[:3]); r = c[0]; used.add(r); hit.append(r)
    ch = 0
    for r in hit:
        if rows[r][VB] == OLD: K.set_ptr(inst['rows'] + rs * r + FB[-1], ('s', NEW)); ch += 1
    if ch:
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
        open(path, 'wb').write(K.encode())
    K0 = IsFile(open(bk, 'rb').read()); i0 = Schema(K0).inst[0]
    K1 = IsFile(open(path, 'rb').read()); i1 = Schema(K1).inst[0]
    assert i0['count'] == i1['count']; diff = []
    for r in range(i1['count']):
        a = [cell(K0, i0['rows'] + rs * r, f) for f in t['fields']]; b = [cell(K1, i1['rows'] + rs * r, f) for f in t['fields']]
        if a != b:
            assert r in hit and a[VB] == OLD and b[VB] == NEW and a[:VB] + a[VB + 1:] == b[:VB] + b[VB + 1:], r; diff.append(r)
    var = [r for r in range(i1['count']) if ['AID_マジーデ', 'AID_マジーデマント有り'] in (cell(K1, i1['rows'] + rs * r, t['fields'][0]) or [])]
    assert len(var) == 1 and cell(K1, i1['rows'] + rs * var[0], FB) == OLD, var
    print(os.path.relpath(path, R), 'rows', hit, 'changed now', ch, '| differ from backup', diff, '| variant row', var[0], OLD)
