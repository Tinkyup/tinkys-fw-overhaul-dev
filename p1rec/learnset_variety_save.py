"""Saves for learnset_variety.py (owner 2026-12-06: "Approve, update save"). In every record of a person whose learn lists
include one of the ten changed LIDs, each old art of that LID's swaps is replaced by its new art in every skill list of the
record (learned pool and equipped lists); if the new art is already there the old one is just dropped. Nothing else changes.
A list is only rewritten if rebuilding its current ids gives back its exact bytes (same entry format).
usage: learnset_variety_save.py <in dir> <out dir>   (copies the tree; never writes to <in dir>)"""
import sys, os, shutil, json, hashlib
sys.path[:0] = ['/home/claude/repo/fefw-editor', '/home/claude/work72', '/home/claude']
import fefw_core as core
from sk import SK
h = core.id_hash
P = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
D = json.load(open('/home/claude/p1rec/learnset_variety.json'))
MAP = {L: {h(o): h(n) for ty, rk, o, n in ch} for L, ch in D.items()}
PM = {}
for k in P.rows:
    if not k: continue
    m = {}
    for L in P.get(k, 12) or []:
        m.update(MAP.get(L, {}))
    if m: PM[h(k)] = (k, m)
ind, outd = sys.argv[1], sys.argv[2]
assert os.path.abspath(outd) != os.path.abspath(ind)
if os.path.exists(outd): shutil.rmtree(outd)
shutil.copytree(ind, outd)
def body(f, u, i):
    p = f.payload; s = core.sections(f, u)[i]
    n = int.from_bytes(p[s + 5:s + 7], 'little'); return bytes(p[s + 4:s + 7 + 5 * n])
tot = {}
for root, _, files in sorted(os.walk(outd)):
    for fn in sorted(files):
        fp = os.path.join(root, fn)
        try: raw = open(fp, 'rb').read(); p = bytearray(core.unpack(raw)); starts = core.SaveTree.read(p)._u_starts
        except Exception: continue
        recs = lists = 0; exp = {}
        for st in sorted(starts, reverse=True):
            f = core.SaveFile(p); u = f.unit_at(st)
            if u.person not in PM: continue
            k, m = PM[u.person]; recs += 1
            for i in range(1, len(core.sections(f, u))):
                f = core.SaveFile(p); u = f.unit_at(st); ids = core.skill_list(f, u, i)
                if not any(x in m for x in ids): continue
                new = []
                for x in ids:
                    y = m.get(x, x)
                    if y not in new: new.append(y)
                # the rebuilt list must match the stored bytes when unchanged
                chk = bytearray(core.with_skill_list(f, u, i, ids))
                f2 = core.SaveFile(chk); u2 = f2.unit_at(st)
                assert body(f2, u2, i) == body(f, u, i), (fn, k, i)
                p = bytearray(core.with_skill_list(f, u, i, new)); lists += 1
        if lists:
            core.SaveTree.read(p); core.SaveFile(p).units()
            open(fp, 'wb').write(core.pack(raw, p))
            # re-read: no old art left in any affected record, other records' lists unchanged
            q = bytearray(core.unpack(open(fp, 'rb').read())); qs = core.SaveTree.read(q)._u_starts
            for st in qs:
                f = core.SaveFile(q); u = f.unit_at(st)
                if u.person in PM:
                    m = PM[u.person][1]
                    for i in range(1, len(core.sections(f, u))): assert not set(core.skill_list(f, u, i)) & set(m), (fn, i)
        tot[os.path.relpath(fp, outd)] = (recs, lists)
ch = {k: v for k, v in tot.items() if v[1]}
print('saves read', len(tot), 'changed', len(ch), 'lists rewritten', sum(v[1] for v in ch.values()))
same = 0
for root, _, files in os.walk(ind):
    for fn in files:
        a = os.path.join(root, fn); b = os.path.join(outd, os.path.relpath(a, ind))
        if os.path.relpath(a, ind) not in ch: assert open(a, 'rb').read() == open(b, 'rb').read(), a; same += 1
print('files unchanged (byte-identical)', same)
