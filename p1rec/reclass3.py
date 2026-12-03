"""Saves: Yanjin -> The Avatar, Long -> The Godhand, Nuzzuo -> The Calamity, in the army and in the clear roster.
Only the class id (unit +14) changes; every unit already holds a mastered entry for these classes."""
import sys, struct, os
sys.path.insert(0, '/home/claude/repo/fefw-editor'); sys.path.insert(0, '/home/claude/lord195'); sys.path.insert(0, '/home/claude/work160')
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/save143'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
import fefw_core as core
from rl import route_lists
H = core.id_hash
MAP = {H('PID_ガンシン'): H('JID_ジ・アヴァタール'), H('PID_ロン'): H('JID_ザ・ゴッドハンド'), H('PID_ヌッツォ'): H('JID_シャドーシーカー')}
NM = {H('PID_ガンシン'): 'Yanjin', H('PID_ロン'): 'Long', H('PID_ヌッツォ'): 'Nuzzuo'}
for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    try: p = bytearray(core.unpack(raw)); f = core.SaveFile(p); us = f.units()
    except Exception as e: print(os.path.basename(path), 'not a save with units:', type(e).__name__); continue
    log = []; starts = set()
    def do(v, where):
        if v.person in MAP and v.start not in starts:
            starts.add(v.start)
            assert struct.unpack_from('<I', p, v.start + 10)[0] == v.person
            if MAP[v.person] not in {c[0] for c in core.SaveUnit.read(f, v.start).classes}: log.append(NM[v.person] + ' has no entry for the class (' + where + ')')
            old = struct.unpack_from('<I', p, v.start + 14)[0]; struct.pack_into('<I', p, v.start + 14, MAP[v.person])
            log.append(NM[v.person] + ' ' + where + (' (already)' if old == MAP[v.person] else ''))
    for u in us: do(u, 'army')
    try: r = route_lists(p)
    except Exception as e: r = None; log.append('roster read failed ' + type(e).__name__)
    if r is not None:
        for j, L in enumerate(r[4]):
            for v in L: do(v, 'roster %d' % j)
    core.SaveTree.read(p); core.SaveFile(p).units()
    if starts: open(path, 'wb').write(core.pack(raw, p))
    print(os.path.basename(path), len(us), 'units:', ', '.join(log) or 'none of the three present', flush=True)
