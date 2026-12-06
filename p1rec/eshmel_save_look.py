"""Owner 2026-12-06 ("edit his saves directly"): give a blank Eshmel record (no name / look block, tail form `00 05`,
saved before eshmel_join_look_code.py) the name / look block of the same save set's own prologue Eshmel (Route_Ism:
name 'Eshmel', look 01 00 00 00 00, which is also his stored avatar look). Record layout taken from that record:
`21 00 00 nn` + `03 LL 00 07 <name> 00` + 5 look bytes, then `05 <count> <count x 8>` + 8 bytes, padded to 4.
Usage: eshmel_save_look.py <in dir> <out dir> (reads every file; writes changed saves only; never edits in place).
Checks: re-read gives the new name / look, same person / class / level / stats / items / skills / counters, every other
unit's record unchanged (position-independent copy), the edited record's bytes outside the tail unchanged."""
import sys, os, struct
sys.path.insert(0, '/home/claude/repo/fefw-editor'); import fefw_core as core
src, dst = sys.argv[1:3]; assert os.path.realpath(src) != os.path.realpath(dst); os.makedirs(dst, exist_ok=True)
ESH = core.id_hash('PID_イシュマール')
def esh_units(p):
    f = core.SaveFile(p); tr = core.SaveTree.read(p)
    return f, tr, [f.unit_at(s) for s in tr._u_starts if f.unit_at(s).person == ESH]
ref = None
p0 = bytearray(core.unpack(open(os.path.join(src, 'Route_Ism'), 'rb').read()))
for u in esh_units(p0)[2]:
    if u.look: ref = (u.name, bytes(u.look))
assert ref and ref[0] and ref[1][0], ref
nm = ref[0].encode()
BLOCK = bytes([3]) + struct.pack('<H', len(nm) + 2) + bytes([7]) + nm + b'\0' + ref[1]
print('block from Route_Ism', ref, BLOCK.hex(' '))
for fn in sorted(os.listdir(src)):
    raw = open(os.path.join(src, fn), 'rb').read()
    try: p = bytearray(core.unpack(raw))
    except Exception: continue
    try: f, tr, us = esh_units(p)
    except Exception: continue
    blank = [u for u in us if u.look is None]
    if not blank: continue
    for u in blank:
        f, tr, us2 = esh_units(p); u = next(x for x in us2 if x.start == u.start)
        t = core.tail_at(p, u.start, u.end); i = t + 4
        assert p[i] == 0 and p[i + 1] == 5, p[i:i + 2].hex()
        cnt = p[i + 2]; cend = i + 3 + 8 * cnt + 8
        assert cend <= u.end and not any(p[cend:u.end]), 'padding not zero'
        body = BLOCK + bytes(p[i + 1:cend]); body += b'\0' * ((-(i + len(body))) % 4)
        old_len = u.end - i
        if (len(body) - old_len) % 4: body += b'\0' * ((old_len - len(body)) % 4)
        others = {x: tr.copy_object(tr.node_at(x), 0) for x in tr._u_starts if x != u.start}
        refs = {r.at for r in tr.refs if u.start <= r.at < t + 4}
        before = bytes(b for k, b in enumerate(p[u.start:t + 4]) if u.start + k not in refs); oldu = u
        node = tr.node_at(u.start)
        p = tr.splice(node, i, old_len, body)
        f2, tr2, us3 = esh_units(p); nu = next(x for x in us3 if x.start == u.start)
        assert nu.name == ref[0] and bytes(nu.look) == ref[1], (nu.name, nu.look)
        for k in ('person', 'klass', 'progress', 'stats', 'masteries', 'classes', 'items', 'skill_lists', 'counters', 'flags'):
            assert getattr(nu, k) == getattr(oldu, k), k
        assert bytes(b for k, b in enumerate(p[nu.start:t + 4]) if nu.start + k not in refs) == before   # pointers may shift
        assert all(struct.unpack_from('<I', p, a)[0] & 0xFFFFFF in (struct.unpack_from('<I', tr.payload, a)[0] & 0xFFFFFF, (struct.unpack_from('<I', tr.payload, a)[0] + len(body) - old_len) & 0xFFFFFF) for a in refs)
        d = len(body) - old_len
        for x, c in others.items():
            x2 = x + d if x > u.start else x
            assert tr2.copy_object(tr2.node_at(x2), 0) == c, 'unit changed 0x%x' % x
        print(fn, 'Eshmel @%x lv %d: name/look added, +%d bytes' % (u.start, p[nu.level_off], d))
    open(os.path.join(dst, fn), 'wb').write(core.pack(raw, p))
    chk = core.SaveFile(bytearray(core.unpack(open(os.path.join(dst, fn), 'rb').read())))
