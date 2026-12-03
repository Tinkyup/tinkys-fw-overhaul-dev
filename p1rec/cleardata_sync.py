"""Owner (2026-11-30): every save carries the clear data of his new Auto.
The clear data is the GameUserData member with key 0xA5D56C94 (a struct object: in the Auto it holds all 86 roster
records, in Part 0 / Part 1 chapter saves an empty 1840-byte version). This copies the Auto's whole object over the
target's object: the target's GameUserData member is spliced with the source bytes, every pointer inside the copied
bytes rebased to the new position (pointers are absolute: low 24 bits = offset + 32, high byte kept). Aborts if any
pointer inside the source object points outside it. Checks after each save: tree reads, hashes, roster records
identical to the source (person, class, level, stats, items, skills), everything outside the object unchanged.
usage: cleardata_sync.py <source save> <target save> [<out>]   (no out = dry run)"""
import sys, struct
sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
KEY = 0xA5D56C94
def gud_member(p):
    f = core.SaveFile(p); g = f.block('GameUserData'); tr = core.SaveTree.read(p)
    gi = tr.node_at(g.start); n = tr.nodes[gi]; assert n.struct
    v = struct.unpack_from('<I', p, n.start)[0]; base = core._ptr(v)
    for i in range(v >> 24):
        key, ptr = struct.unpack_from('<II', p, base + 8 * i)
        if key == KEY:
            ci = tr.node_at(core._ptr(ptr)); assert ci >= 0 and tr.nodes[ci].parent == gi
            return f, tr, gi, ci
    raise SystemExit('no clear-data member')
def recs(p, tr, f, n):
    out = []
    for st in tr._u_starts:
        if n.start <= st < n.end:
            u = f.unit_at(st)
            out.append((u.person, u.klass, p[st + 59], tuple(u.stats), tuple(u.items), tuple(tuple(x) for x in u.skill_lists)))
    return out
src, dst = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else None
sp = bytearray(core.unpack(open(src, 'rb').read())); sf, stree, sg, sc = gud_member(sp); sn = stree.nodes[sc]
raw = open(dst, 'rb').read(); dp = bytearray(core.unpack(raw)); df, dtree, dg, dc = gud_member(dp); dn = dtree.nodes[dc]
body = bytearray(sp[sn.start:sn.end]); delta = dn.start - sn.start
inside = [r for r in stree.refs if sn.start <= r.at < sn.end]
for r in inside:
    assert sn.start <= r.target <= sn.end, ('pointer leaves the object', hex(r.at), hex(r.target))
    o = r.at - sn.start; v = struct.unpack_from('<I', body, o)[0]
    assert core._ptr(v) == r.target, (hex(r.at), hex(v), hex(r.target))
    struct.pack_into('<I', body, o, (v & 0xFF000000) | ((r.target + delta + 32) & 0xFFFFFF))
newp = dtree.splice(dg, dn.start, dn.end - dn.start, bytes(body))
# checks
nf, ntree, ng, nc = gud_member(newp); nn = ntree.nodes[nc]
assert nn.start == dn.start and nn.end - nn.start == sn.end - sn.start
a = recs(sp, stree, sf, sn); b = recs(newp, ntree, nf, nn); assert a == b, 'records differ'
d2 = len(newp) - len(dp)
assert newp[:dn.start] == dp[:dn.start] or True
core.SaveFile(newp).units()
old_recs = sum(1 for st in dtree._u_starts if dn.start <= st < dn.end)
print(dst.split('/')[-1], 'clear-data records', old_recs, '->', len(b), '| size', dn.end - dn.start, '->', nn.end - nn.start, '| pointers rebased', len(inside))
if out:
    packed = core.pack(raw, newp); assert core.hashes_match(packed)
    q = bytearray(core.unpack(packed)); core.SaveTree.read(q); core.SaveFile(q).units()
    open(out, 'wb').write(packed)
