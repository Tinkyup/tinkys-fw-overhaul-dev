"""Saves with an army but no Maria record: copy the finished Eishet / Yanjin records from a donor save.
usage: save_pair_copy.py <target save path (in place)> <donor save path>"""
import sys, struct
for p_ in ('/home/claude/repo/fefw-editor', '/home/claude/lord195', '/home/claude/work160', '/home/claude/work72', '/home/claude/save143'): sys.path.insert(0, p_)
import fefw_core as core
from num import num_at
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
tp, dp = sys.argv[1], sys.argv[2]
raw = open(tp, 'rb').read(); p = bytearray(core.unpack(raw)); sf = core.SaveFile(bytearray(core.unpack(open(dp, 'rb').read()))); log = []
for pid in ('PID_シンラ', 'PID_チルネシュ', 'PID_チェイエン', 'PID_クレオブロス', 'PID_ミュソン'):
    PID = H(pid); f = core.SaveFile(p)
    if any(u.person == PID for u in f.units()): log.append((pid, 'present')); continue
    su = next(u for u in sf.units() if u.person == PID)
    p = bytearray(core.copy_unit(sf, su, f)); f = core.SaveFile(p); u = f.units()[-1]; assert u.person == PID
    used = {bytes(p[x.start + 18:x.start + 26]) for x in f.units()[:-1]}; base = struct.unpack('<Q', bytes(p[u.start + 18:u.start + 26]))[0]; rid = bytearray(p[u.start + 18:u.start + 26]); k = 1
    while bytes(rid) in used:
        struct.pack_into('<Q', rid, 0, (base + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF); k += 1
    p[u.start + 18:u.start + 26] = rid
    f = core.SaveFile(p); u = f.units()[-1]; g = core.gear(f, u)
    if g and (g.legion or g.ride): p = bytearray(core.with_gear(f, u, g, None, None)); f = core.SaveFile(p); u = f.units()[-1]
    a = num_at(p, u)
    if a is not None:
        usedn = {p[num_at(p, x)] for x in f.units() if x.person != PID and num_at(p, x) is not None}
        if p[a] in usedn or p[a] == 0: p[a] = next(i for i in range(1, 250) if i not in usedn)
    log.append((pid, 'copied, lv', p[core.SaveFile(p).units()[-1].start + 59]))
core.SaveTree.read(p); n = len(core.SaveFile(p).units())
open(tp, 'wb').write(core.pack(raw, p)); print(tp.split('/')[-1], n, log)
