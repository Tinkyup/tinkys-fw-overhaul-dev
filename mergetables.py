import sys, struct, difflib, hashlib, pickle
sys.path.insert(0, '/home/claude')
from isfile import IsFile
from isschema import Schema
from transplant import Merger
from sheetdiff import canon_rows, h
A = "/home/claude/mods/a/My Fortune's Weave Mod/romfs/GameData/"
B = "/home/claude/mods/b/FEFW_Wing_Knight_Mod/romfs/GameData/"
OUT = "/home/claude/merged/GameData/"
BMARK = ('天翼騎士', '飛燕の一撃', 'HienNoIchigeki', 'WingKnight')
def mentions(c, marks):
    return any(m in repr(c) for m in marks)

def plan(fn):
    a = IsFile(open(A + fn, 'rb').read()); b = IsFile(open(B + fn, 'rb').read())
    sa, sb = Schema(a), Schema(b)
    field_edits = []; inserts = []
    for ia, ib in zip(sa.inst, sb.inst):
        ra = canon_rows(sa, ia); rb = canon_rows(sb, ib)
        rows_a = sa.rows(ia); rows_b = sb.rows(ib)
        ka = [h(c) for l, c in ra]; kb = [h(c) for l, c in rb]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
            if op == 'equal': continue
            if op == 'delete': continue                         # A-only rows: keep
            if op == 'insert':
                after = rows_a[i1 - 1][1] if i1 > 0 else None
                if i1 == len(ra): after = None
                inserts.append((ia['name'], after, [rows_b[j][0] for j in range(j1, j2)], [rows_b[j][1] for j in range(j1, j2)]))
                continue
            pairs = []
            if i2 - i1 == j2 - j1:
                pairs = [(i, j) for i, j in zip(range(i1, i2), range(j1, j2))]
            # rows whose labels differ are different records: B's becomes an insert, A's is kept
            bad = [(i, j) for i, j in pairs if ra[i][0] and rb[j][0] and ra[i][0] != rb[j][0]]
            if bad or not pairs:
                assert not pairs or len(bad) == len(pairs), (fn, ia['name'], 'mixed replace block')
                after = None if i2 == len(ra) else rows_a[i2 - 1][1]
                assert i2 == len(ra) or after, (fn, 'cannot place insert')
                inserts.append((ia['name'], after, [rows_b[j][0] for j in range(j1, j2)], [rows_b[j][1] for j in range(j1, j2)]))
                continue
            for i, j in pairs:
                ca, cb = ra[i][1], rb[j][1]
                for f in ca:
                    if ca[f] == cb[f]: continue
                    take_b = mentions(cb[f], BMARK) and not mentions(ca[f], BMARK)
                    field_edits.append((ia['name'], i, j, f, take_b, ra[i][0] or rb[j][0]))
    return a, b, sa, sb, field_edits, inserts

def apply(fn):
    a, b, sa, sb, edits, inserts = plan(fn)
    print('==', fn)
    for e in edits: print('   field %-6s %s row %s [%s]' % ('B' if e[4] else 'keep A', e[0], e[5], e[3]))
    for ins in inserts: print('   insert into %s after %s: %s' % (ins[0], ins[1] or '(end)', ins[3] if any(ins[3]) else '%d unlabelled rows' % len(ins[2])))
    m = Merger(a, b)
    types_b = {i['name']: sb.types[i['type']] for i in sb.inst}
    # 1) row inserts (shift layout) — done first
    for sheet, after, src_offs, labs in inserts:
        m.insert_rows(sheet, after, src_offs, types_b[sheet]['rs'])
    # 2) field edits taken from B (compute row offsets fresh after inserts)
    sa2 = Schema(a)
    for sheet, i, j, f, take_b, lab in edits:
        if not take_b: continue
        ia = [x for x in sa2.inst if x['name'] == sheet][0]; ib = [x for x in sb.inst if x['name'] == sheet][0]
        t = sa2.types[ia['type']]; fd = [x for x in t['fields'] if x[0] == f][0]
        da = ia['rows'] + t['rs'] * i + fd[3]; db = ib['rows'] + sb.types[ib['type']]['rs'] * j + fd[3]
        m.copy_bytes(db, da, fd[2])
    out = a.encode()
    open(OUT + fn, 'wb').write(out)
    return edits, inserts

def verify(fn, edits, inserts):
    a0 = Schema(IsFile(open(A + fn, 'rb').read())); b0 = Schema(IsFile(open(B + fn, 'rb').read()))
    raw = open(OUT + fn, 'rb').read(); mf = IsFile(raw); m0 = Schema(mf)
    assert mf.encode() == raw, 're-encode mismatch'
    took = {(e[0], e[1], e[3]): e[2] for e in edits if e[4]}
    problems = 0
    for ia, ib, im in zip(a0.inst, b0.inst, m0.inst):
        ra = canon_rows(a0, ia); rb = canon_rows(b0, ib); rm = canon_rows(m0, im)
        bins = [x for x in inserts if x[0] == ia['name']]
        nins = sum(len(x[2]) for x in bins)
        if len(rm) != len(ra) + nins: problems += 1; print('   row count mismatch', ia['name'], len(rm), len(ra), nins)
        # map merged rows: A rows in order, inserted rows at their positions
        ins_pos = {}
        for sheet, after, src_offs, labs in bins:
            k = len(ra) if after is None else [x[0] for x in ra].index(after) + 1
            ins_pos[k] = [rb[[o for o, l in b0.rows(ib)].index(so)][1] for so in src_offs]
        exp = []
        for k in range(len(ra) + 1):
            if k in ins_pos: exp += [('B', c) for c in ins_pos[k]]
            if k < len(ra): exp.append(('A', k))
        for (src, val), (lab, cm) in zip(exp, rm):
            if src == 'B':
                if cm != val: problems += 1; print('   inserted row differs', ia['name'], lab)
                continue
            ca = ra[val][1]
            for f in ca:
                want = rb[took[(ia['name'], val, f)]][1][f] if (ia['name'], val, f) in took else ca[f]
                if cm[f] != want: problems += 1; print('   field mismatch', ia['name'], lab, f)
    print('   verify %s: %d problems; sheets %s' % (fn, problems, [(i['name'], i['count']) for i in m0.inst]))
    return problems

if __name__ == '__main__':
    tot = 0
    for fn in ('Job.bin', 'Skill.bin', 'AssetTable.bin'):
        e, i = apply(fn); tot += verify(fn, e, i)
    print('TOTAL PROBLEMS', tot)
