"""Owner 2026-12-05: "Orpheus showed up in data form but on a different day shows up in normal form again".
Cause (reasoned from data + code, not seen at runtime): his data-form rows tested FW_オルフェウス電子, a Variable.bin row
in scope MS限定 (enum VariableConst::Scope, names at 0x1FDBBF0: index 16), written only by the hub stub's random-
placement branch (orpheus_roam_code.py). It is not kept in the save (CHANGES 2026-12-03), so on a day where his look is
resolved before that write it is 0 and he looks normal.
Fix: no variable. The alternatives [AID_オルフェウス, FW_オルフェウス電子(, Spine)] become [AID_オルフェウス, !青軍(, Spine)].
Traced: the resolver's key list is the unit's (0x7EC460, which adds the army key 青軍 / 赤軍 / 黄軍 / 緑軍 via 0x7F0580) when
the unit pool holds his unit, else the person's (0x7EFCC0); 0x7EFCC0 and all its callees (0x7EEF00, 0x7EF320, 0x7EF4C0,
0x7EF640, 0x7EC200, 0x7F7860, 0x860EE0, 0x9B0840, 0x97A320, ...) never reach 0x7F0580, so the person keys carry no army
key. Saves checked: before he joins his unit is not in the pool (Part 1 saves, pools of 0-7); once joined it is, force =
player -> 青軍. The game itself tests 青軍 in 条件 (row 992 [拠点, 青軍]). Key sets with / without 青軍 hash differently, so
the look cache (0x7ECE40) cannot reuse a stale result.
Both AssetTables (Mods/romfs and "Timeskip looks in Part 1"); rows found by content; backups bak_orpheusarmy/ before the
first run; idempotent. Run after orpheus_keyword.py / orpheus_portrait.py / lyrah_newpid.py (they rebuild from older
backups) and before mount_gate_fix.py is re-run if those are."""
import sys, os, struct, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72'): sys.path.insert(0, q)
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_orpheusarmy/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
OLD, NEW = 'FW_オルフェウス電子', '!青軍'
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
