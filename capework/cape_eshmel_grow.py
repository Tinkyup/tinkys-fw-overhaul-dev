"""Cape cloth setup of Castor's CD_348a (Eshmel's values, cape_like_eshmel.py) for models whose cape joints have too few
user-data records to rewrite in place. Owner 2026-12-04: capes clipping into mounts on Gilchris (CD_115), Klapka
(CD_138), Majide (CD_095), Nathan (CD_117), Creek (CD_118); method picked: "Eshmel's setup".

Values (as cape_like_eshmel.py writes them on CD_348a):
- first chain root (the cape joint that carries cloth_param): cloth_param [0.6, 0.15, 0.5], cloth_param2 [0, 0.3, 1],
  cloth_use_capsule 1; its cloth_tag and any other non-limit record (Creek's cloth_quiver) are kept.
- every other cape joint: cloth_use_capsule 1 + cloth_radius by depth in its chain. First chain 0.02 / 0.06 / 0.07 ...,
  other chains 0.04 / 0.05 / 0.06 / 0.07 ... (depth 0 = the chain's top joint). Models with no cloth_param root (Nathan)
  use the second scheme on every chain.
- bend limits off: no cloth_y_limited / cloth_y_angle / cloth_z_limited / cloth_z_angle on cape joints.

How (checked on the game's files): a bone's user-data pointer (+0x08) and dictionary pointer (+0x10) are listed in the
relocation table even when they are 0, so a joint with no records can be pointed at new ones. Section 0 ends with the
_STR block (CD_138: 0x9452) and is followed by zero padding up to section 1 (0xA000). New record arrays, dictionaries,
data and missing name strings go into that padding; section 0's size is extended over them and their pointers
(record name + data, dictionary node names) are added to section 0's relocation entries. The relocation table is the
last thing in the file, so only it and the header's file size (+0x1C) change size. Joints with the same record content
share one array + dictionary (read-only data). The old records stay where they are, unreferenced.
If section 0's padding is too small (Majide's CD_095: 0xEE bytes), the block goes at the end of the zero gap between
section 3 (0x120 zero bytes, a runtime placeholder) and section 4; every section pointer is 0 in these files, so all
sections relocate against the file base, and the pointers are listed under section 0 like the others.
--collide R (2026-12-08): collision only. Every cape joint keeps all its own records (cloth_param, limits ...); it gets
cloth_use_capsule 1 and a cloth_radius of at least R. Movement values stay the game's.
--collide R --limit A: also bend limits of +-A degrees (y and z) on every named joint, as the game's sleeves on CD_113 have (30).
--collide R --mount (2026-12-09): also cloth_param2 [0, 0.3, 1] on the joint(s) with cloth_param. Read in the game code: a rider's cloth touches the horse
body's colliders only when cloth_param2's third value is above 0 (0xA67080, 0xA68640, 0xA6B020).
Usage: cape_eshmel_grow.py [--collide R [--limit A] [--mount]] SRC DST CHAIN_TAG...   (CHAIN_TAG e.g. '__Mt_' matched against bone names)"""
import sys, struct, re, os, zstandard
sys.path.insert(0, '/home/claude/capework')
import skl, ud, resdic
COLL = LIMIT = None
if sys.argv[1] == '--collide': COLL = float(sys.argv[2]); del sys.argv[1:3]
if sys.argv[1] == '--limit': assert COLL is not None; LIMIT = float(sys.argv[2]); del sys.argv[1:3]
MOUNT = sys.argv[1] == '--mount'
if MOUNT: assert COLL is not None; del sys.argv[1]
src, dst, pats = sys.argv[1], sys.argv[2], sys.argv[3:]
d = skl.load(src); B, _, _ = skl.bones(d)
assert d[:4] == b'FRES' and struct.unpack_from('<I', d, 0x1C)[0] == len(d)
RLT = struct.unpack_from('<I', d, 0x18)[0]; assert d[RLT:RLT + 4] == b'_RLT' and struct.unpack_from('<I', d, RLT + 4)[0] == RLT
NSEC = struct.unpack_from('<I', d, RLT + 8)[0]
SECS = [list(struct.unpack_from('<QIIII', d, RLT + 0x10 + 0x18 * i)) for i in range(NSEC)]
E0 = RLT + 0x10 + 0x18 * NSEC
ENTS = [struct.unpack_from('<IHBB', d, E0 + 8 * k) for k in range(sum(s[4] for s in SECS))]
assert E0 + 8 * len(ENTS) == len(d)
def ptrset(ents):
    out = set()
    for o, sc, oc, pad in ents:
        for s in range(sc):
            for j in range(oc): out.add(o + s * (oc + pad) * 8 + j * 8)
    return out
P = ptrset(ENTS)
s0 = SECS[0]; assert s0[1] == 0 and s0[3] == 0
FREE0 = (s0[2] + 7) & ~7; FREE1 = SECS[1][1]; assert FREE1 > FREE0 and not any(d[s0[2]:FREE1]), 'padding not empty'
GAP3 = ((SECS[3][1] + SECS[3][2] + 0xF) & ~0xF, SECS[4][1]) if NSEC == 5 else None

# ---- cape joints, chains, depth
cape = [b for b in B if any(p in b['name'] for p in pats)]; assert cape
def chain(b):
    m = re.match(r'(.*__[A-Za-z]+_)(\d)(\d)$', b['name']); assert m, b['name']; return m.group(1) + m.group(2), int(m.group(3))
chains = {}
for b in cape: k, n = chain(b); chains.setdefault(k, []).append((n, b))
cur = {b['name']: {n: (t, v) for n, t, v, _ in ud.userdata(d, b['off'])} for b in cape}
roots = [k for k, js in chains.items() if 'cloth_param' in cur[min(js, key=lambda x: x[0])[1]['name']]]
assert len(roots) <= 1 or COLL is not None, roots
assert roots or not MOUNT
first = roots[0] if roots else None
LIM = ('cloth_y_limited', 'cloth_y_angle', 'cloth_z_limited', 'cloth_z_angle')
plan = {}
for k, js in chains.items():
    top = min(n for n, _ in js)
    for n, b in js:
        dep = n - top; old = cur[b['name']]
        if COLL is not None:
            recs = [(nm, t, v) for nm, (t, v) in old.items() if nm not in ('cloth_use_capsule', 'cloth_radius')]
            if LIMIT: recs = [r for r in recs if r[0] not in LIM] + [('cloth_y_limited', 0, [1]), ('cloth_y_angle', 1, [-LIMIT, LIMIT]), ('cloth_z_limited', 0, [1]), ('cloth_z_angle', 1, [-LIMIT, LIMIT])]
            if MOUNT and 'cloth_param' in old: recs = [r for r in recs if r[0] != 'cloth_param2'] + [('cloth_param2', 1, [0.0, 0.3, 1.0])]
            plan[b['name']] = recs + [('cloth_use_capsule', 0, [1]), ('cloth_radius', 1, [max(COLL, old.get('cloth_radius', (1, [0]))[1][0])])]
            continue
        if k == first and dep == 0:
            recs = [('cloth_param', 1, [0.6, 0.15, 0.5]), ('cloth_param2', 1, [0.0, 0.3, 1.0])]
            recs += [(nm, t, v) for nm, (t, v) in old.items() if nm == 'cloth_tag']
            recs += [('cloth_use_capsule', 0, [1])]
            recs += [(nm, t, v) for nm, (t, v) in old.items() if nm not in LIM + ('cloth_param', 'cloth_param2', 'cloth_tag', 'cloth_use_capsule', 'cloth_radius')]
        else:
            r = ([None, 0.02, 0.06] if k == first else [0.04, 0.05, 0.06])[dep] if dep < 3 else 0.07
            extra = [nm for nm in old if nm not in LIM + ('cloth_use_capsule', 'cloth_radius')]
            assert not extra, (b['name'], extra)
            recs = [('cloth_use_capsule', 0, [1]), ('cloth_radius', 1, [r])]
        plan[b['name']] = recs

# ---- build the new block in the padding
def build(base):
    global new, newptr
    new = bytearray(); newptr = []
    at = lambda: base + len(new)
    def align(a):
        while len(new) % a: new.append(0)
    def strptr(s):
        raw = struct.pack('<H', len(s)) + s.encode() + b'\0'
        o = d.find(raw, 0, s0[2])
        if o >= 0: return o
        o = new.find(raw)
        if o >= 0 and (base + o) % 2 == 0: return base + o
        align(2); o = at(); new.extend(raw); return o
    root_name = next(struct.unpack_from('<Q', d, struct.unpack_from('<Q', d, b['off'] + 0x10)[0] + 0x10)[0]
                     for b in B if struct.unpack_from('<Q', d, b['off'] + 0x10)[0])
    assert skl.sstr(d, root_name) == ''
    arrays = {}
    for b in cape:
        recs = plan[b['name']]; key = repr(recs)
        if key in arrays: continue
        names = [strptr(nm) for nm, _, _ in recs]
        blobs = []
        for nm, t, v in recs:
            align(4); o = at(); new.extend(struct.pack('<%d%s' % (len(v), 'i' if t == 0 else 'f'), *v)); blobs.append(o)
        align(8); udp = at()
        for (nm, t, v), np_, dp in zip(recs, names, blobs):
            e = bytearray(0x40); struct.pack_into('<QQI', e, 0, np_, dp, len(v)); e[0x14] = t
            newptr += [at(), at() + 8]; new.extend(e)
        dic = at(); tree = resdic.build([nm for nm, _, _ in recs])
        new.extend(struct.pack('<Ii', 0, len(recs)))
        for k, (ref, l, r) in enumerate(tree):
            newptr.append(at() + 8); new.extend(struct.pack('<IHHQ', ref, l, r, root_name if k == 0 else names[k - 1]))
        arrays[key] = (udp, dic, len(recs))
    return arrays
arrays = build(FREE0); base = FREE0; SPOT = 'section 0 padding'
if FREE0 + len(new) > FREE1:
    assert GAP3 and not any(d[SECS[3][1] + SECS[3][2]:GAP3[1]]), 'gap after section 3 not empty'
    n = len(build(GAP3[0]) and new); base = (GAP3[1] - n - 0x10) & ~0xF; assert base >= GAP3[0] + 0x400
    arrays = build(base); SPOT = 'end of the gap after section 3 (pointers listed under section 0)'
end = base + len(new); assert end <= (FREE1 if base == FREE0 else GAP3[1]), (hex(end), SPOT)
d[base:end] = new
for b in cape:
    udp, dic, n = arrays[repr(plan[b['name']])]; o = b['off']
    assert o + 8 in P and o + 0x10 in P, b['name']
    struct.pack_into('<QQ', d, o + 8, udp, dic); struct.pack_into('<H', d, o + 0x32, n)

# ---- relocation table: new entries at the end of section 0's list, section 0 extended
newptr = sorted(newptr); assert len(set(newptr)) == len(newptr) and newptr[0] >= s0[2]
add = []; i = 0
while i < len(newptr):
    j = i
    while j + 1 < len(newptr) and newptr[j + 1] == newptr[j] + 8 and j + 1 - i < 255: j += 1
    add.append((newptr[i], 1, j - i + 1, 0)); i = j + 1
n0 = s0[4]; ENTS2 = ENTS[:n0] + add + ENTS[n0:]
if base == FREE0: SECS[0][2] = end
SECS[0][4] += len(add)
for s in SECS[1:]: s[3] += len(add) if s[3] >= n0 else 0
out = bytearray(d[:RLT]) + struct.pack('<4sIII', b'_RLT', RLT, NSEC, 0)
for s in SECS: out += struct.pack('<QIIII', *s)
for e in ENTS2: out += struct.pack('<IHBB', *e)
struct.pack_into('<I', out, 0x1C, len(out))

# ---- checks: old pointers unchanged and still listed, new ones listed, records read back, dictionaries valid
P2 = ptrset(ENTS2); assert P | set(newptr) == P2
B2, _, _ = skl.bones(out)
for b in B2:
    if b['name'] in plan:
        ents = ud.userdata(out, b['off']); want = plan[b['name']]
        assert [(n, t) for n, t, v, _ in ents] == [(n, t) for n, t, v in want], b['name']
        assert all(abs(x - y) < 1e-6 for (_, _, v, _), (_, _, w) in zip(ents, want) for x, y in zip(v, w))
        nodes = resdic.read(out, struct.unpack_from('<Q', out, b['off'] + 0x10)[0])
        assert [x[3] for x in nodes[1:]] == [e[0] for e in ents] and [x[:3] for x in nodes] == resdic.build([e[0] for e in ents])
        print('%-26s %s' % (b['name'], [(e[0], e[2]) for e in ents]))
    else:
        ob = next(x for x in B if x['name'] == b['name'])
        assert out[b['off']:b['off'] + 0x60] == d[ob['off']:ob['off'] + 0x60]
orig = skl.load(src)
diff = [i for i in range(RLT) if out[i] != orig[i]]
assert all(base <= i < end or any(b['off'] + 8 <= i < b['off'] + 0x34 for b in cape) or i in range(0x1C, 0x20) for i in diff)
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(out)))
print(SPOT); print('joints', len(cape), 'arrays', len(arrays), 'new bytes', hex(base), '-', hex(end), 'reloc entries +%d' % len(add),
      'size', len(orig), '->', len(out))
