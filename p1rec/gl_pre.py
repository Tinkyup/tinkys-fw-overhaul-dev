# runs inside gl_save.py after the save is unpacked: support tables 79 -> 81, Yanjin's bows removed, army level picked
from dump import key as _key
_R = SK(G + 'Reliance.bin'); _RID = [_key(_R.K, _R.i['rows'] + _R.t['rs'] * r) for r in range(_R.i['count'])]
assert len(_RID) == 81 and _RID[-2:] == ['RID_ギルキルス', 'RID_レヒネル']
def _fnv(b):
    h = 0x811c9dc5
    for c_ in b: h = (h * 0x01000193) & 0xffffffff; h ^= c_
    return h
NEWH = [_fnv(f'{_RID[i]}_{_RID[j]}'.encode()) for i in range(81) for j in range(i + 1, 81)]
OLDH = [_fnv(f'{_RID[i]}_{_RID[j]}'.encode()) for i in range(79) for j in range(i + 1, 79)]
NN, NO = len(NEWH), len(OLDH); assert (NN, NO) == (3240, 3081)
def _copies(p, cnt, ref, tol=40):
    out = []; i = p.find(struct.pack('<H', cnt))
    while i != -1:
        if i + 2 + 12 * cnt <= len(p):
            seq = [struct.unpack_from('<I', p, i + 2 + 12 * k)[0] for k in range(cnt)]
            if sum(1 for a, b in zip(seq, ref) if a != b) <= tol: out.append(i)
        i = p.find(struct.pack('<H', cnt), i + 1)
    return out
_pre = _copies(p, NN, NEWH); _prev = {a: bytes(p[a + 2:a + 2 + 12 * NN]) for a in _pre}
_cs = _copies(p, NO, OLDH); _vals = [{OLDH[k]: struct.unpack_from('<II', p, at + 2 + 4 + 12 * k) for k in range(NO)} for at in _cs]
for at, v in sorted(zip(_cs, _vals), reverse=True):
    body = struct.pack('<H', NN) + b''.join(struct.pack('<III', h, *v.get(h, (3200, 0))) for h in NEWH)
    tr = core.SaveTree.read(p); hi = at + 2 + 12 * NO
    cov = [i for i, x in enumerate(tr.nodes) if x.start < at and hi <= x.end]; own = max(cov, key=lambda i: tr.nodes[i].start)
    try: p = bytearray(tr.splice(own, at, 2 + 12 * NO, body))
    except core.SaveError: p = bytearray(_ns['splice_nocheck'](tr, own, at, 2 + 12 * NO, body)); NOCHECK.append('supports')
_ncs = _copies(p, NN, NEWH); assert len(_ncs) == len(_cs) + len(_pre), (len(_ncs), len(_cs), len(_pre))
_order = sorted([(at, 'old', v) for at, v in zip(_cs, _vals)] + [(at, 'pre', _prev[at]) for at in _pre])
for at, (_, kind, v) in zip(sorted(_ncs), _order):
    if kind == 'old':
        for k, h in enumerate(NEWH): struct.pack_into('<III', p, at + 2 + 12 * k, h, *v.get(h, (3200, 0)))
    else: p[at + 2:at + 2 + 12 * NN] = v
log.append(('support tables converted', len(_cs), 'already 81', len(_pre)))
# Yanjin's bows go to Lechner
BOWS = {H('IID_アガゼの弓'), H('IID_ヘダグの闇弓')}; YAN = H('PID_ガンシン'); _nb = 0
def _strip():
    global p, _nb
    f_ = core.SaveFile(p); targets = [x.start for x in f_.units() if x.person == YAN]
    try:
        r_ = route_lists(p)
        if r_ is not None: targets += [v.start for L_ in r_[4] for v in L_ if v.person == YAN]
    except Exception: pass
    for n_ in range(len(set(targets))):
        f_ = core.SaveFile(p); us_ = [x for x in f_.units() if x.person == YAN]
        try:
            r_ = route_lists(p); us_ += [v for L_ in r_[4] for v in L_ if v.person == YAN] if r_ is not None else []
        except Exception: pass
        seen_ = set(); us_ = [x for x in us_ if not (x.start in seen_ or seen_.add(x.start))]
        if n_ >= len(us_): break
        u_ = core.SaveUnit.read(f_, us_[n_].start); it_ = core.unit_items(f_, u_); keep_ = [x for x in it_ if x.id not in BOWS]
        if len(keep_) != len(it_): p = bytearray(core.with_items(f_, u_, keep_)); _nb += 1
_strip(); log.append(('Yanjin records without bows now', _nb))
_f = core.SaveFile(p); _ref = next((x for x in _f.units() if x.person == YAN), None) or next((x for x in _f.units() if x.person == MARIA), None)
LEVEL = p[_ref.start + 59] if _ref is not None else 50
