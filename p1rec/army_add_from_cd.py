"""Owner 2026-12-06: "can you make solel join my army in my 000 auto save".
Adds a character to the army (UnitPool) as a copy of their clear-roster record (cd_lv99.route_lists, largest slot):
core.copy_unit appends the record object (SaveTree.copy_object relocates its pointers), as the game's clear-data join
copies a record into a unit (0x8F4740; p3_army_from_cd.py showed a record object equals its army unit except the
unique id +18..+26, flags +6..+10, squad +70 and tail unit number). Set on the new unit: a unique id (not used by any
army unit or record), flags 0 (as most army units; record value is also 0), squad 0xFF, tail unit number = lowest free.
Checks: every other army unit and every clear record unchanged; the new unit equals its record except those bytes;
output re-reads equal. usage: army_add_from_cd.py <in file> <out file> PID_... [PID_...]  (never writes the input)"""
import sys, os, struct, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
_a = sys.argv; sys.argv = ['cd_lv99.py', '--none']; spec.loader.exec_module(cd); sys.argv = _a
core = cd.core; H = core.id_hash
sys.path.insert(0, '/home/claude/work160'); from num import num_at
def obj(p, u): return bytes(p[u.start:u.end])
src, dst, pids = sys.argv[1], sys.argv[2], sys.argv[3:]
assert os.path.abspath(src) != os.path.abspath(dst) and not os.path.exists(dst)
raw = open(src, 'rb').read(); p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
f = core.SaveFile(p); L = cd.route_lists(p)[4]; slot = max(range(9), key=lambda j: len(L[j]))
army0 = [obj(p, u) for u in f.units()]; rec0 = [obj(p, u) for u in L[slot]]
for pid in pids:
    P = H(pid); f = core.SaveFile(p)
    assert all(u.person != P for u in f.units()), (pid, 'already in the army')
    r = next(u for u in cd.route_lists(p)[4][slot] if u.person == P)
    p = bytearray(core.copy_unit(f, r, f)); f = core.SaveFile(p); u = f.units()[-1]; assert u.person == P
    used = {bytes(p[x.start + 18:x.start + 26]) for x in f.units()[:-1]} | {bytes(p[x.start + 18:x.start + 26]) for l in cd.route_lists(p)[4] for x in l}
    rid = bytearray(p[u.start + 18:u.start + 26]); base = struct.unpack('<Q', rid)[0]; k = 1
    while bytes(rid) in used: struct.pack_into('<Q', rid, 0, (base + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF); k += 1
    p[u.start + 18:u.start + 26] = rid; p[u.start + 6:u.start + 10] = bytes(4); p[u.start + 70] = 0xFF
    a = num_at(p, u); nums = {p[num_at(p, x)] for x in f.units()[:-1] if num_at(p, x) is not None}
    if a is not None: p[a] = next(i for i in range(1, 250) if i not in nums)
    print(pid, 'added: lv', p[u.start + 59], 'unit number', p[a] if a is not None else None, 'uid changed', k > 1, 'army now', len(f.units()))
f = core.SaveFile(p); T = core.SaveTree.read(p); us = f.units()
assert [obj(p, u) for u in us[:len(army0)]] == army0
assert [obj(p, u) for u in cd.route_lists(p)[4][slot]] == rec0
for u in us[len(army0):]:
    r = next(x for x in cd.route_lists(p)[4][slot] if x.person == u.person)
    c = bytearray(T.copy_object(T.node_at(r.start), u.start)); a = bytearray(obj(p, u)); assert len(a) == len(c)
    KK = list(range(6, 10)) + list(range(18, 26)) + [70] + ([num_at(p, u) - u.start] if num_at(p, u) is not None else [])
    for k in KK: a[k] = c[k] = 0
    assert a == c
open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
print('ok', dst)
