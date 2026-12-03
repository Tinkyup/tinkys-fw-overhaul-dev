"""Gilchris -> Great Knight in a save (every record): class, Armored Move+ -> Cavalry Move+ in the equipped abilities.
Gilchris and Eshmel (The Cavalier): battalion taken off, as the game does for mounted classes (146 mounted records in
the saves, none holds one); the army's copy goes back to stock (owner 0). No mount record is written: a mounted
class without one rides the class default until the owner assigns one in the stable.
usage: gil_gk_save.py <save file>"""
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
GIL, ESH = H('PID_ギルキルス'), H('PID_イシュマール'); GK, CK, CAV = H('JID_グレートナイト'), H('JID_フォートレス'), H('JID_ザ・キャバリアー')
AM, CM = H('SID_重装移動術＋'), H('SID_騎兵移動術＋')
def entries(f, at):
    p = f.payload; end = f.ptr(at); n = struct.unpack_from('<H', p, at + 5)[0]; i = at + 7; k = 0; out = []
    while k < n and i < end:
        if p[i] == 0: i += 1; k += 1; continue
        out.append(i); i += 17; k += 1
    return out
path = sys.argv[1]; fn = os.path.basename(path)
raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); log = []
f0 = core.SaveFile(p); army = {x.start for x in f0.units()}
starts = [st for st in sorted(core.SaveTree.read(p)._u_starts, reverse=True) if f0.unit_at(st).person in (GIL, ESH)]
for st in starts:
    def U():
        f = core.SaveFile(p); return f, f.unit_at(st)
    f, u = U()
    if u.person == GIL and u.klass != GK:
        cl = list(u.classes)
        if GK not in {x[0] for x in cl}:
            u2 = core.SaveUnit.read(f, st); p = bytearray(core.with_lists(f, u2, u2.masteries, cl + [(GK, 254, 4)])); log.append('class entry added')
        struct.pack_into('<I', p, st + 14, GK)
        f, u = U(); ab = list(core.skill_list(f, u, 2)); learned = list(core.skill_list(f, u, 6))
        if AM in ab:
            ab = [CM if x == AM else x for x in ab] if CM not in ab else [x for x in ab if x != AM]
            if CM not in learned: f, u = U(); p = bytearray(core.with_skill_list(f, u, 6, learned + [CM]))
            f, u = U(); p = bytearray(core.with_skill_list(f, u, 2, ab)); log.append('Cavalry Move+ equipped')
        log.append(('Gilchris -> Great Knight', hex(st)))
    f, u = U()
    if u.klass not in (GK, CAV): continue
    g = core.gear(f, u)
    if g and g.legion:
        row, num = g.legion.row, g.unit_number
        p = bytearray(core.with_gear(f, u, g, g.ride, None)); how = 'store'
        if st in army:
            f = core.SaveFile(p); ps = core.party_store(f); how = 'army, no list entry'
            if ps:
                for o in entries(f, ps[2]):
                    if p[o + 1] == row and p[o + 2] == num: p[o + 2] = 0; how = 'army, back to stock'; break
        log.append(('battalion off', hex(st), row, how))
core.SaveTree.read(p); core.SaveFile(p).units()
open(path, 'wb').write(core.pack(raw, p))
print(fn, len(starts), log, 'nocheck' if NOCHECK else '', flush=True)
