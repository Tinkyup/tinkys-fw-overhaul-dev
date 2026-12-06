"""Owner 2026-12-06: "orpheus is showing in data form in hub activities like perch and dining even after I recruited him".
Cause (reasoned from the traces in orpheus_army_key.py / CHANGES 2026-12-05, the meal / perch path itself not traced):
those activities resolve his look from key sets without an army key (the person keys, 0x7EFCC0, never reach 0x7F0580), so
the alternative [AID_オルフェウス, !青軍(, Spine)] of rows 6185 / 6195 / 6196 matches there whether or not he has joined.
Fix: that alternative -> [AID_オルフェウス, FW_オルフェウス電子(, Spine)]. FW_オルフェウス電子 is written by the hub stub on every
hub load (orpheus_roam_code.py: 1 while he is not on the player side, 0 once he is), so hub activities follow his join
state; changing it also invalidates the look cache (0x7ECE40). The alternative [AID_オルフェウス, !加入_オルフェウス(, Spine)]
(orpheus_unjoined.py) is kept for everything else; that 加入_オルフェウス resolves in a 条件 is still NOT verified.
Both AssetTables; backups bak_orpheushub/ before the first run; idempotent; only those 条件 cells differ from the backup.
Run after orpheus_unjoined.py (and so after orpheus_army_key.py / orpheus_keyword.py / orpheus_portrait.py / lyrah_newpid.py)."""
import sys, os, struct, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72'): sys.path.insert(0, q)
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_orpheushub/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
OLD, NEW = '!青軍', 'FW_オルフェウス電子'
os.makedirs(BK, exist_ok=True)
for n, path in enumerate(FILES):
    bk = BK + 'asset%d.bin' % n
    if not os.path.exists(bk): shutil.copy(path, bk)
    K = IsFile(open(path, 'rb').read()); S = Schema(K); inst = S.inst[0]; t = S.types[inst['type']]
    rs = t['rs']; F0 = t['fields'][0]; assert F0[0] == '条件'; cpos = F0[-1]
    def set_cond(o, cond):
        a = o + cpos; K.ptr.pop(a + 8, None)
        outer = K.append(bytes(16 * len(cond)))
        for m, alt in enumerate(cond):
            inner = K.append(bytes(8 * len(alt)))
            for q, tk in enumerate(alt): K.set_ptr(inner + 8 * q, ('s', tk))
            struct.pack_into('<HH', K.data, outer + 16 * m, len(alt), 8); K.set_ptr(outer + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(cond), 16); K.set_ptr(a + 8, ('d', outer))
    plan = {}
    for r in range(inst['count']):
        c = cell(K, inst['rows'] + rs * r, F0) or []
        if any(OLD in a for a in c):
            new = [[NEW if x == OLD else x for x in a] for a in c]
            assert all(a[0] == 'AID_オルフェウス' for a in new if NEW in a), c
            plan[r] = new
    if plan:
        for r, c in plan.items(): set_cond(inst['rows'] + rs * r, c)
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
        open(path, 'wb').write(K.encode())
    # check against the backup: only those 条件 differ
    K0 = IsFile(open(bk, 'rb').read()); i0 = Schema(K0).inst[0]
    K1 = IsFile(open(path, 'rb').read()); i1 = Schema(K1).inst[0]; t1 = Schema(K1).types[i1['type']]
    assert i0['count'] == i1['count']
    diff = []
    for r in range(i1['count']):
        a = [cell(K0, i0['rows'] + rs * r, f) for f in t1['fields']]; b = [cell(K1, i1['rows'] + rs * r, f) for f in t1['fields']]
        if a != b:
            assert a[1:] == b[1:], r
            assert b[0] == [[NEW if x == OLD else x for x in alt] for alt in a[0]], (r, a[0], b[0]); diff.append((r, b[0]))
    assert not any(OLD in alt for r in range(i1['count']) for alt in cell(K1, i1['rows'] + rs * r, F0) or [])
    print(os.path.relpath(path, R), 'rows changed now', len(plan), '| differ from backup:', diff)
