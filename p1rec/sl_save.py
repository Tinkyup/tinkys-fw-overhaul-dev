"""Saves (owner 2026-12-02, Solel / Lyrah NG+ recruits): every support table copy 87 -> 89 units (values kept by pair,
new pairs at max 3200, the rule used since 81 -> 84). Units are NOT added to any army: the two are recruited in NG+.
usage: sl_save.py <save file> [...]  (in place)"""
import sys, struct, os
for q in ('/home/claude/repo/fefw-editor', '/home/claude/work72', '/home/claude', '/home/claude/gd'): sys.path.insert(0, q)
import fefw_core as core
from sk import SK
from dump import key as _key
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
_R = SK(G + 'Reliance.bin'); RID = [_key(_R.K, _R.i['rows'] + _R.t['rs'] * r) for r in range(_R.i['count'])]
assert len(RID) == 89 and RID[-2:] == ['RID_ソレル', 'RID_ライラー']
def fnv(b):
    h = 0x811c9dc5
    for c_ in b: h = (h * 0x01000193) & 0xffffffff; h ^= c_
    return h
def hashes(n): return [fnv(f'{RID[i]}_{RID[j]}'.encode()) for i in range(n) for j in range(i + 1, n)]
NEWH = hashes(89); NN = len(NEWH); assert NN == 3916
def copies(p, cnt, ref, tol=40):
    out = []; i = p.find(struct.pack('<H', cnt))
    while i != -1:
        if i + 2 + 12 * cnt <= len(p):
            seq = [struct.unpack_from('<I', p, i + 2 + 12 * k)[0] for k in range(cnt)]
            if sum(1 for a, b in zip(seq, ref) if a != b) <= tol: out.append(i)
        i = p.find(struct.pack('<H', cnt), i + 1)
    return out
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception as e: print(os.path.basename(path), 'not a save:', e); continue
    nocheck = []
    pre = copies(p, NN, NEWH); prev = {a: bytes(p[a + 2:a + 2 + 12 * NN]) for a in pre}
    nold = next((n for n in (87, 84, 81, 79, 77) if copies(p, n * (n - 1) // 2, hashes(n))), None)
    if nold is None:
        print(os.path.basename(path), 'no support table found; already 89:', len(pre)); continue
    OLDH = hashes(nold); NO = len(OLDH)
    cs = copies(p, NO, OLDH); vals = [{OLDH[k]: struct.unpack_from('<II', p, at + 2 + 4 + 12 * k) for k in range(NO)} for at in cs]
    for at, v in sorted(zip(cs, vals), reverse=True):
        body = struct.pack('<H', NN) + b''.join(struct.pack('<III', h, *v.get(h, (3200, 0))) for h in NEWH)
        tr = core.SaveTree.read(p); hi = at + 2 + 12 * NO
        cov = [i for i, x in enumerate(tr.nodes) if x.start < at and hi <= x.end]; own = max(cov, key=lambda i: tr.nodes[i].start)
        try: p = bytearray(tr.splice(own, at, 2 + 12 * NO, body))
        except core.SaveError: p = bytearray(_ns['splice_nocheck'](tr, own, at, 2 + 12 * NO, body)); nocheck.append('nocheck')
    ncs = copies(p, NN, NEWH); assert len(ncs) == len(cs) + len(pre), (len(ncs), len(cs), len(pre))
    order = sorted([(at, 'old', v) for at, v in zip(cs, vals)] + [(at, 'pre', prev[at]) for at in pre])
    for at, (_, kind, v) in zip(sorted(ncs), order):
        if kind == 'old':
            for k, h in enumerate(NEWH): struct.pack_into('<III', p, at + 2 + 12 * k, h, *v.get(h, (3200, 0)))
        else: p[at + 2:at + 2 + 12 * NN] = v
    core.SaveTree.read(p); core.SaveFile(p).units()
    exact = [all(struct.unpack_from('<I', p, at + 2 + 12 * k)[0] == NEWH[k] for k in range(NN)) for at in copies(p, NN, NEWH)]
    open(path, 'wb').write(core.pack(raw, p))
    print(os.path.basename(path), 'old', nold, 'tables', len(cs), 'exact', all(exact), nocheck, flush=True)
