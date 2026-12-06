"""Owner 2026-12-06: "why for my save the lv99 army are not being written in part 3 chapter start data?" -> the Lv 99 edit
(cd_lv99.py) changed only the clear-data records; the army in each save is its own copy, and the game copies records into
the army only when it creates a unit in Parts 1-2 (Carry-Over), never into units already in the army. Owner's choice:
"Edit the Part 3 saves", "Whole record".
For every army unit (SaveFile.units()) whose character has a record in the clear roster (cd_lv99.route_lists, the
non-empty slot): the unit object is replaced by a copy of the record object (SaveTree.copy_object relocates its internal
pointers; splice in the unit's parent), as the game's own clear-data join copies a record into a unit (0x8F4740). Kept
from the army unit (live army state, not unit build): unique id (+18..+26), the flags word (+6..+10: squad member /
leader bits and other state), squad number (+70), tail unit number (tail-9; 2 army units have no tail, nothing kept there). Units without a record are not changed.
Checks: every other army unit and every clear record unchanged (snapshot); each replaced unit equals its record except the
kept bytes; output re-reads equal. usage: p3_army_from_cd.py <in dir> <out dir> <file names...> (never writes the input)"""
import sys, os, shutil, struct, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
_a = sys.argv; sys.argv = ['cd_lv99.py', '--none']; spec.loader.exec_module(cd); sys.argv = _a
core = cd.core
def obj(p, u): return bytes(p[u.start:u.end])
def run(src, dst):
    raw = open(src, 'rb').read(); p = bytearray(core.unpack(raw))
    f, T, i, ks, L = cd.route_lists(p); slot = max(range(9), key=lambda j: len(L[j])); assert L[slot]
    recs = {u.person: u for u in L[slot]}
    persons = [u.person for u in f.units() if u.person in recs]
    assert len(persons) == len(set(persons)), 'two army units of one character'
    others0 = [obj(p, u) for u in f.units() if u.person not in recs]
    rec0 = [obj(p, u) for u in L[slot]]
    log = []
    for pid in persons:
        f = core.SaveFile(p); T = core.SaveTree.read(p); u = next(x for x in f.units() if x.person == pid)
        r = next(x for x in cd.route_lists(p)[4][slot] if x.person == pid)
        nu, nr = T.node_at(u.start), T.node_at(r.start); assert nu >= 0 and nr >= 0 and T.nodes[nu].end == u.end and T.nodes[nr].end == r.end
        t0 = core.tail_at(p, u.start, u.end)
        keep = dict(uid=bytes(p[u.start + 18:u.start + 26]), fl=bytes(p[u.start + 6:u.start + 10]), sq=p[u.start + 70],
                    no=p[t0 - 9] if t0 >= 0 else None)
        lv0 = p[u.start + 59]
        p = bytearray(T.splice(T.nodes[nu].parent, u.start, u.end - u.start, T.copy_object(nr, u.start)))
        f = core.SaveFile(p); u = next(x for x in f.units() if x.person == pid)
        p[u.start + 18:u.start + 26] = keep['uid']; p[u.start + 6:u.start + 10] = keep['fl']; p[u.start + 70] = keep['sq']
        t1 = core.tail_at(p, u.start, u.end)
        if keep['no'] is not None and t1 >= 0: p[t1 - 9] = keep['no']
        log.append((cd.PH.get(pid, hex(pid)), lv0, p[u.start + 59]))
    # checks
    f = core.SaveFile(p); core.SaveTree.read(p)
    assert [obj(p, u) for u in f.units() if u.person not in recs] == others0
    L2 = cd.route_lists(p)[4][slot]; assert [obj(p, u) for u in L2] == rec0
    R2 = {u.person: u for u in L2}
    for u in f.units():
        if u.person not in recs: continue
        a, b = bytearray(obj(p, u)), bytearray(obj(p, R2[u.person])); assert len(a) == len(b)
        t1 = core.tail_at(p, u.start, u.end); KK = list(range(6, 10)) + list(range(18, 26)) + [70] + ([t1 - 9 - u.start] if t1 >= 0 else [])
        for k in KK: a[k] = b[k] = 0
        # internal pointers differ by the relocation only: compare through a relocated copy instead
        T = core.SaveTree.read(p); c = bytearray(T.copy_object(T.node_at(R2[u.person].start), u.start))
        for k in KK: c[k] = 0
        assert a == c, cd.PH.get(u.person)
    open(dst, 'wb').write(core.pack(raw, p)); assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return log, len(others0)
if __name__ == '__main__':
    ind, outd, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    assert os.path.abspath(ind) != os.path.abspath(outd); os.makedirs(outd, exist_ok=True)
    for fn in sorted(os.listdir(ind)):
        src, dst = os.path.join(ind, fn), os.path.join(outd, fn)
        if not os.path.isfile(src): continue
        if fn in names:
            log, kept = run(src, dst)
            print(fn, 'units from records', len(log), 'unchanged (no record)', kept, 'levels before', sorted(set(x[1] for x in log)),
                  'after', sorted(set(x[2] for x in log)), flush=True)
        else: shutil.copy2(src, dst)
