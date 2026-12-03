"""Owner 2026-11-30: in all his saves and clear data, Eshmel gets a Monoceros at max bond.
Verified rules (game code / data):
- Bond: a mount's companion list holds 3-byte entries (rider roster number = Person 通し番号, u16 points; the game uses
  points & 0xFFF, Ride bond lookup 0x93DE40 keyed by person +0x30). Levels = cumulative Growth.bin EID_乗り物レベル
  必要経験 (0, 20, 30, 40, 50) -> thresholds 0 / 20 / 50 / 90 / 140; max = 140 points. Eshmel's roster number is 39.
- A unit carries its mount in its record's tail (core.gear); the party mount list holds the same record with owner =
  the unit's number and the same serial (checked on the saves: e.g. unit 98 / serial 30 in both).
What this does, per save (folders 000 / 001 / 002; the .bak folders are left as uploaded):
- army Eshmel in a mounted class (The Cavalier): his Monoceros = the one he already rides, else the party's Monoceros
  already owned by his unit number, else an unowned party Monoceros (owner 0), else a new one (new serial, last 0);
  companion entry (39, 140) set; written to his record and to every party-style mount list in the save (the party
  list and its snapshot copies; lists inside the clear data excluded).
- his other records (clear data, stores): the same mount record when he has one in the army, else a Monoceros with
  owner 0 and a serial unused in the save, companion (39, 140); not added to any party list.
- Guardian records (prologue) are not given a mount.
usage: eshmel_monoceros.py <in root> <out root>"""
import sys, os, struct, json, shutil
sys.path.insert(0, '/home/claude/repo/fefw-editor')
import fefw_core as core
J = json.load(open('/home/claude/repo/fefw-editor/job_ids.json'))
RIDES = {core.fnv1_64(r[0].encode()) for r in json.load(open('/home/claude/p1rec/rides.json'))}
ESH = core.id_hash('PID_イシュマール'); MONO = core.fnv1_64('RID_ユニコーン'.encode()); CAV = 'JID_ザ・キャバリアー'
ROSTER, MAXB = 39, 140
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
    A = [st for st in recs if st in army and J.get('%08x' % (f.unit_at(st).klass & 0xffffffff), {}).get('jp') == CAV]
    skipped = [st for st in recs if J.get('%08x' % (f.unit_at(st).klass & 0xffffffff), {}).get('jp') != CAV]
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
            own = [r for r in mrs if r.id == MONO and r.owner == num]
            free = [r for r in mrs if r.id == MONO and r.owner == 0]
            old = own[0] if own else (free[0] if free else None)
        if old: R = core.Ride(MONO, num, old.serial, old.flag, old.date, old.name, bonded(old.allies), old.last)
        else:
            s = min(set(range(256)) - used); R = core.Ride(MONO, num, s, 1, 0, '', bonded(b''), 0); used.add(s)
        for at in sorted(lists(f, cd), reverse=True):
            f = core.SaveFile(p); rs = core.rides(f, at)
            hit = [i for i, r in enumerate(rs) if old and r.id == MONO and r.serial == old.serial and r.owner in (old.owner, 0, num)]
            if hit: rs[hit[0]] = R
            else: rs.append(R)
            p = bytearray(core.with_rides(f, at, rs)); log.append(('list', hex(at), 'replaced' if hit else 'added'))
    else:
        s = min(set(range(256)) - used); R0 = core.Ride(MONO, 0, s, 1, 0, '', bonded(b''), 0)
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
    IN, OUT = sys.argv[1], sys.argv[2]
    for d in ('000', '001', '002'):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
        for fn in sorted(os.listdir(os.path.join(IN, d))):
            s, t = os.path.join(IN, d, fn), os.path.join(OUT, d, fn)
            if fn == 'Global': shutil.copy2(os.path.join(IN, '000', 'Global'), t); print(d, fn, 'from 000'); continue
            print(d, fn, run(s, t), flush=True)
