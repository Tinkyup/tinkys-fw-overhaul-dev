"""Owner 2026-12-06: "max out gilchris bond with the ferghanan horse that is assigned to him in my auto, and apply this to
every chapter start save and the clear data". Same rules as eshmel_monoceros.py (bond = companion entries, rider roster
number = Person 通し番号 (Gilchris 81), points & 0xFFF, max 140 = cumulative EID_乗り物レベル 0/20/30/40/50).
In the owner's slot 000 Auto he rides Ferghanan Horse serial 24 (owner = his unit number 7; companions (0, 0x108B),
(81, 17)). Per save: army Gilchris gets the party list's Ferghanan with serial 24 (else one he owns, else an unowned
one, else a new copy of the Auto horse with an unused serial); owner = his unit number, his entry (81, 140), other
entries kept; written to his record and to every party mount list (clear data lists excluded). His other records
(clear data etc.) get the same horse (owner 0 copy when he is not in the army). Saves with no party list only get the
unit records. usage: gil_ferghanan.py <in dir> <out dir>  (never writes the input; Global / copies / .bak copied as is)"""
import sys, os, struct, json, shutil
sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
J = json.load(open('/home/claude/repo/fefw-editor/job_ids.json'))
RIDES = {core.fnv1_64(r[0].encode()) for r in json.load(open('/home/claude/p1rec/rides.json'))}
ESH = core.id_hash('PID_ギルキルス'); MONO = None  # RID_汗血馬, taken from the Auto horse
ROSTER, MAXB = 81, 140
AUTO_SERIAL = 24
def bonded(allies):
    ent = [allies[i:i + 3] for i in range(0, len(allies), 3) if allies[i] != ROSTER]
    return bytes([ROSTER]) + struct.pack('<H', MAXB) + b''.join(ent)
def cd_range(p):
    f = core.SaveFile(p); g = f.block('GameUserData'); tr = core.SaveTree.read(p)
    n = tr.nodes[tr.node_at(g.start)]; v = struct.unpack_from('<I', p, n.start)[0]; base = core._ptr(v)
    for i in range(v >> 24):
        k, ptr = struct.unpack_from('<II', p, base + 8 * i)
        if k == 0xA5D56C94:
            c = tr.nodes[tr.node_at(core._ptr(ptr))]; return c.start, c.end
    return 0, 0
def lists(f, cd):
    p = f.payload; out = []; hd = b'\x00' + struct.pack('<H', core.RIDE_CAPACITY); j = p.find(hd)
    while j != -1:
        at = j - 4
        if at > 0 and not (cd[0] <= at < cd[1]):
            try:
                end = f.ptr(at)
                if at < end <= len(p) and end - at < 8000:
                    rs = core.rides(f, at)
                    if all(r.id in RIDES for r in rs): out.append(at)
            except Exception: pass
        j = p.find(hd, j + 1)
    return out
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); f = core.SaveFile(p)
    except Exception as e: shutil.copy2(src, dst); return 'not a readable save (%s), copied as is' % type(e).__name__
    recs = [st for st in core.SaveTree.read(p)._u_starts if f.unit_at(st).person == ESH]
    if not recs: shutil.copy2(src, dst); return 'no Eshmel record, copied as is'
    army = {x.start for x in f.units()}; cd = cd_range(p); log = []
    ps = core.party_store(f); main = ps[1] if ps else None
    A = [st for st in recs if st in army]
    skipped = []
    used = set()
    for at in (lists(f, cd) if main else []): used |= {r.serial for r in core.rides(f, at)}
    for st in recs:
        g = core.gear(f, f.unit_at(st))
        if g and g.ride: used.add(g.ride.serial)
    R = None; old = None
    if A and main:
        u = f.unit_at(A[0]); g = core.gear(f, u); num = g.unit_number; mrs = core.rides(f, main)
        if g.ride and g.ride.id == MONO: old = g.ride
        else:
            own = sorted([r for r in mrs if r.id == MONO and r.owner == num], key=lambda r: r.serial != AUTO_SERIAL)
            free = sorted([r for r in mrs if r.id == MONO and r.owner == 0], key=lambda r: r.serial != AUTO_SERIAL)
            old = own[0] if own else (free[0] if free else None)
        if old: R = core.Ride(MONO, num, old.serial, old.flag, old.date, old.name, bonded(old.allies), old.last)
        else:
            s = min(set(range(256)) - used); R = core.Ride(MONO, num, s, TPL.flag, TPL.date, TPL.name, bonded(TPL.allies), TPL.last); used.add(s)
        for at in sorted(lists(f, cd), reverse=True):
            f = core.SaveFile(p); rs = core.rides(f, at)
            hit = [i for i, r in enumerate(rs) if old and r.id == MONO and r.serial == old.serial and r.owner in (old.owner, 0, num)]
            if hit: rs[hit[0]] = R
            else: rs.append(R)
            p = bytearray(core.with_rides(f, at, rs)); log.append(('list', hex(at), 'replaced' if hit else 'added'))
    else:
        s = min(set(range(256)) - used); R0 = core.Ride(MONO, 0, s, TPL.flag, TPL.date, TPL.name, bonded(TPL.allies), TPL.last)
    for st in sorted(recs, reverse=True):
        if st in skipped: continue
        f = core.SaveFile(p); u = f.unit_at(st); g = core.gear(f, u)
        if g is None: log.append(('no gear blob', hex(st))); continue
        ride = R if R else R0
        p = bytearray(core.with_gear(f, u, g, ride, g.legion)); log.append(('record', 'army' if st in army else ('clear data' if cd[0] <= st < cd[1] else 'other')))
    core.SaveTree.read(p); f = core.SaveFile(p); f.units()
    open(dst, 'wb').write(core.pack(raw, p))
    return log + ([('Guardian record skipped', len(skipped))] if skipped else [])
if __name__ == '__main__':
    IN, OUT = sys.argv[1], sys.argv[2]; assert os.path.abspath(IN) != os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True)
    p0 = bytearray(core.unpack(open(os.path.join(IN, 'Auto'), 'rb').read())); f0 = core.SaveFile(p0)
    u0 = next(x for x in f0.units() if x.person == ESH); TPL = core.gear(f0, u0).ride
    assert TPL and TPL.serial == AUTO_SERIAL and TPL.owner == core.gear(f0, u0).unit_number, TPL
    MONO = TPL.id; print('horse', hex(MONO), 'template', TPL)
    for fn in sorted(os.listdir(IN)):
        s_, t = os.path.join(IN, fn), os.path.join(OUT, fn)
        if not os.path.isfile(s_): continue
        if fn == 'Global' or ' ' in fn or fn.endswith('.bak'): shutil.copy2(s_, t); print(fn, 'copied as is'); continue
        print(fn, run(s_, t), flush=True)