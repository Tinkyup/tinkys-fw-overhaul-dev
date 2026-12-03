# runs inside c5_save.py after the save is unpacked: support tables 81 -> 84, army level picked
from dump import key as _key
_R = SK(G + 'Reliance.bin'); _RID = [_key(_R.K, _R.i['rows'] + _R.t['rs'] * r) for r in range(_R.i['count'])]
assert len(_RID) == 87 and _RID[-3:] == ['RID_ヒョウシ', 'RID_ダヤン', 'RID_オルフェウス']
def _fnv(b):
    h = 0x811c9dc5
    for c_ in b: h = (h * 0x01000193) & 0xffffffff; h ^= c_
    return h
NEWH = [_fnv(f'{_RID[i]}_{_RID[j]}'.encode()) for i in range(87) for j in range(i + 1, 87)]
NN = len(NEWH); assert NN == 3741
def _oldh(n): return [_fnv(f'{_RID[i]}_{_RID[j]}'.encode()) for i in range(n) for j in range(i + 1, n)]
def _copies(p, cnt, ref, tol=40):
    out = []; i = p.find(struct.pack('<H', cnt))
    while i != -1:
        if i + 2 + 12 * cnt <= len(p):
            seq = [struct.unpack_from('<I', p, i + 2 + 12 * k)[0] for k in range(cnt)]
            if sum(1 for a, b in zip(seq, ref) if a != b) <= tol: out.append(i)
        i = p.find(struct.pack('<H', cnt), i + 1)
    return out
_pre = _copies(p, NN, NEWH); _prev = {a: bytes(p[a + 2:a + 2 + 12 * NN]) for a in _pre}
_NOLD = next((n for n in (84, 81, 79, 78, 77, 76, 75) if _copies(p, n * (n - 1) // 2, _oldh(n))), 84)
OLDH = _oldh(_NOLD); NO = len(OLDH)
_cs = _copies(p, NO, OLDH); _vals = [{OLDH[k]: struct.unpack_from('<II', p, at + 2 + 4 + 12 * k) for k in range(NO)} for at in _cs]
for at, v in sorted(zip(_cs, _vals), reverse=True):
    body = struct.pack('<H', NN) + b''.join(struct.pack('<III', h, *v.get(h, (3200, 0))) for h in NEWH)
    tr = core.SaveTree.read(p); hi = at + 2 + 12 * NO
    cov = [i for i, x in enumerate(tr.nodes) if x.start < at and hi <= x.end]; own = max(cov, key=lambda i: tr.nodes[i].start)
    try: p = bytearray(tr.splice(own, at, 2 + 12 * NO, body))
    except core.SaveError: p = bytearray(_ns['splice_nocheck'](tr, own, at, 2 + 12 * NO, body)); NOCHECK.append('supports')
log.append(('old table units', _NOLD))
_ncs = _copies(p, NN, NEWH); assert len(_ncs) == len(_cs) + len(_pre), (len(_ncs), len(_cs), len(_pre))
_order = sorted([(at, 'old', v) for at, v in zip(_cs, _vals)] + [(at, 'pre', _prev[at]) for at in _pre])
for at, (_, kind, v) in zip(sorted(_ncs), _order):
    if kind == 'old':
        for k, h in enumerate(NEWH): struct.pack_into('<III', p, at + 2 + 12 * k, h, *v.get(h, (3200, 0)))
    else: p[at + 2:at + 2 + 12 * NN] = v
log.append(('support tables converted', len(_cs), 'already 87', len(_pre)))
YAN = H('PID_ガンシン')
_f = core.SaveFile(p); _ref = next((x for x in _f.units() if x.person == YAN), None) or next((x for x in _f.units() if x.person == MARIA), None)
LEVEL = p[_ref.start + 59] if _ref is not None else 50
