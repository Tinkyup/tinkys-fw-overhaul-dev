"""Dyan -> Shadow Seeker in a save: every Dyan record (army and clear rosters) gets class JID_シャドーシーカー.
usage: dyan_seeker_save.py <save file>"""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
JOB = 'JID_シャドーシーカー'; PID = H('PID_ダヤン')
path = sys.argv[1]; fn = os.path.basename(path)
raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
starts = [st for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True) if core.SaveFile(p).unit_at(st).person == PID]
for st in starts:
    f = core.SaveFile(p); u = f.unit_at(st); cl = list(u.classes)
    if H(JOB) not in {x[0] for x in cl}:
        u2 = core.SaveUnit.read(f, st); p = bytearray(core.with_lists(f, u2, u2.masteries, cl + [(H(JOB), 254, 4)])); log.append('class entry added')
    struct.pack_into('<I', p, st + 14, H(JOB))
    f = core.SaveFile(p); u = f.unit_at(st); g = core.gear(f, u)
    log.append((hex(st), 'class ok', u.klass == H(JOB), 'ride', bool(g and g.ride), 'items', len(core.unit_items(f, u))))
core.SaveTree.read(p); core.SaveFile(p).units()
open(path, 'wb').write(core.pack(raw, p))
print(fn, len(starts), log, 'nocheck' if NOCHECK else '', flush=True)
