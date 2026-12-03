"""New units: a fitting battalion and two accessories each, in every record of a save (owner's request).
Army (UnitPool): takes a spare copy (owner 0) of the battalion from the party's battalion list; if there is none, uses
the clear-data store's entry for that row, or adds a new one. Clear-data roster records: point at the store's entry for
that row (added to the store if missing), owner 0 - the way the pack's other roster battalions are stored.
Accessories are added to the unit's items if not already there (never past 6 ordinary items).
usage: newunit_gear_save.py <save file>"""
import sys, struct, os, random
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
import fefw_core as core
from sk import SK
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
I = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'); L = SK('/home/claude/gd/x/GameData/Legion.bin'); LR = list(L.rows)
PLAN = {  # person: (battalion row, accessories)
 'PID_イシエト':     (None, ['IID_巨人の指輪', 'IID_竜鱗のお守り＋３']),
 'PID_ガンシン':     (None, ['IID_魔導の杖', 'IID_黒翼のお守り＋３']),
 'PID_ギルキルス':   (None, ['IID_銀の盾', 'IID_巨人の指輪']),
 'PID_レヒネル':     (None, ['IID_狩人の指輪', 'IID_射手の指輪']),
 'PID_シンラ':       (None, ['IID_魔導の杖', 'IID_黒羽のお守り＋３']),
 'PID_チルネシュ':   (None, ['IID_狩人の指輪', 'IID_陽炎の勲章']),
 'PID_チェイエン':   (None, ['IID_幻影の指輪', 'IID_射手の指輪']),
 'PID_クレオブロス': (None, ['IID_魔導の杖', 'IID_黒翼のお守り＋３']),
 'PID_ミュソン':     (None, ['IID_女神の指輪', 'IID_幻影の指輪']),
 'PID_ヒョウシ':     (None, ['IID_女神の指輪', 'IID_癒しの杖']),
 'PID_ダヤン':       (None, ['IID_狩人の指輪', 'IID_絶風の宝珠']),
 'PID_オルフェウス': (None, ['IID_癒しの杖', 'IID_女神の指輪'])}
ROW = {'PID_イシエト': 83, 'PID_ガンシン': 98, 'PID_ギルキルス': 61, 'PID_レヒネル': 92, 'PID_シンラ': 68, 'PID_チルネシュ': 63,
       'PID_チェイエン': 91, 'PID_クレオブロス': 78, 'PID_ミュソン': 85, 'PID_ヒョウシ': 89, 'PID_ダヤン': 97, 'PID_オルフェウス': 90}
for k, (_, acc) in PLAN.items():
    for a in acc: assert a in I.rows and I.get(a, 4) == 13, a
    assert 31 <= ROW[k] < 100
LID_ID = lambda r: core.fnv1_64(LR[r].encode('utf-8'))
BY = {H(k): (ROW[k], [H(a) for a in PLAN[k][1]]) for k in PLAN}
def entries(f, at):
    p = f.payload; end = f.ptr(at); n = struct.unpack_from('<H', p, at + 5)[0]; i = at + 7; k = 0; out = []
    while k < n and i < end:
        if p[i] == 0: i += 1; k += 1; continue
        out.append(i); i += 17; k += 1
    return out
path = sys.argv[1]; fn = os.path.basename(path); raw = open(path, 'rb').read()
f = core.SaveFile(core.unpack(raw)); log = []
def recs(f, blk):
    T = core.SaveTree.read(f.payload); b = f.block(blk)
    return [] if b is None else [s for s in T._u_starts if b.start <= s < b.end and f.unit_at(s).person in BY]
def find(f, blk, person):
    T = core.SaveTree.read(f.payload); b = f.block(blk)
    return next(f.unit_at(s) for s in T._u_starts if b.start <= s < b.end and f.unit_at(s).person == person)
# ---- accessories, every record
T = core.SaveTree.read(f.payload)
for st in sorted([s for s in T._u_starts if f.unit_at(s).person in BY], reverse=True):
    u = f.unit_at(st); row, acc = BY[u.person]; its = list(core.unit_items(f, u)); have = {i.id for i in its}
    plain = [i for i in its if not i.magic]; magic = [i for i in its if i.magic]; add = [a for a in acc if a not in have][:max(0, 6 - len(plain))]
    if add:
        f = core.SaveFile(core.with_items(f, u, plain + [core.Item(a) for a in add] + magic)); log.append(('acc', hex(st), len(add)))
# ---- battalions: army
ps = core.party_store(f)
if ps:
    for person in [f.unit_at(s).person for s in recs(f, 'UnitPool')]:
        u = find(f, 'UnitPool', person); row = BY[person][0]; g = core.gear(f, u)
        if g is None or g.unit_number is None: log.append(('army no gear', hex(person))); continue
        if g.ride: log.append(('army mounted, no battalion', hex(person))); continue
        if g.legion and g.legion.row == row: continue
        if g.legion: log.append(('army already has another battalion, kept', hex(person), g.legion.row)); continue
        p = f.payload; ent = entries(f, core.party_store(f)[2])
        spare = next((o for o in ent if p[o + 1] == row and p[o + 2] == 0), None)
        if spare is None:
            sid = LID_ID(row)   # a battalion's id is the 64-bit hash of its row name; every copy of a type shares it
            PL = core.legions(f, core.party_store(f)[2]); PL.append(core.Legion(row, g.unit_number, sid))
            f = core.SaveFile(core.with_legions(f, core.party_store(f)[2], PL)); u = find(f, 'UnitPool', person); g = core.gear(f, u); lid = sid; how = 'added to list'
        else:
            p[spare + 2] = g.unit_number; lid = struct.unpack_from('<Q', p, spare + 9)[0]; assert lid == LID_ID(row); how = 'spare copy'
        f = core.SaveFile(core.with_gear(f, u, g, g.ride, core.Legion(row, g.unit_number, lid))); log.append(('army', hex(person), row, how))
# ---- battalions: clear-data roster
rs = core.reliquary_store(f)
if rs:
    need = sorted({BY[f.unit_at(s).person][0] for s in recs(f, 'GameUserData')}); R = core.legions(f, rs[2]); byrow = {}
    for l in R: byrow.setdefault(l.row, l.id)
    addc = [r for r in need if r not in byrow]
    if addc:
        for r in addc: byrow[r] = LID_ID(r); R.append(core.Legion(r, 0, byrow[r]))
        f = core.SaveFile(core.with_legions(f, core.reliquary_store(f)[2], R)); log.append(('store rows added', addc))
    for person in [f.unit_at(s).person for s in recs(f, 'GameUserData')]:
        for nth in range(8):
            T = core.SaveTree.read(f.payload); b = f.block('GameUserData')
            us = [f.unit_at(s) for s in T._u_starts if b.start <= s < b.end and f.unit_at(s).person == person]
            if nth >= len(us): break
            u = us[nth]; row = BY[person][0]; g = core.gear(f, u)
            if g is None: log.append(('roster no gear', hex(person))); continue
            if g.ride or (g.legion and g.legion.row == row): continue
            f = core.SaveFile(core.with_gear(f, u, g, None, core.Legion(row, 0, byrow[row]))); log.append(('roster', hex(person), row))
core.SaveTree.read(f.payload); core.SaveFile(f.payload).units()
out = core.pack(raw, f.payload); open(path, 'wb').write(out)
from collections import Counter
print(fn, 'hash', core.hashes_match(out), dict(Counter(x[0] for x in log)), [x for x in log if x[0] not in ('acc', 'army', 'roster')], 'nocheck' if NOCHECK else '', flush=True)
