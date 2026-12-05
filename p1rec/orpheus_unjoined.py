"""Owner 2026-12-05: before Orpheus is recruited, talking to him in Dagsion shows the "unknown Orpheus" portrait
(intended), but in meals he has the data-form model (intended) with his normal portrait (wrong).
Reasoned (code facts from CHANGES 2026-12-03 / 12-05, not traced again for meals):
  - The talk face (0x114DAA0) uses the unit's keys whenever the unit pool holds a unit of his in any force but 9; the
    unit keys always carry an army key, 青軍 for every force except 1 / 2 / 3 (0x7F0580). As a dining guest he has
    such a unit, so [AID_オルフェウス, !青軍] fails for the face and row 6195's 容姿 オルフェウス通信 is not applied.
  - The meal model passes that test (it shows the data form), so it is not resolved from that unit's keys.
Fix: every row that has the alternative [AID_オルフェウス, !青軍(, Spine)] also gets [AID_オルフェウス, !加入_オルフェウス
(, Spine)]: data form, Vision material and the unknown portrait while he has not joined, whatever his army key.
加入_<name> is the game's per-character joined variable (made at 0x6877xx; vanilla Variable.bin 条件 read 加入_<lord>);
AssetTable 条件 read variables (vanilla AID_ジェスター). That 加入_オルフェウス resolves in AssetTable 条件 is not verified.
Both AssetTables; backups bak_orpheusunjoined/; idempotent; run after orpheus_army_key.py."""
import sys, os, struct, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72'): sys.path.insert(0, q)
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_orpheusunjoined/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
ARMY, JOIN = '!青軍', '!加入_オルフェウス'
def want(c):
    out = list(c)
    for a in c:
        if a[:2] == ['AID_オルフェウス', ARMY]:
            b = ['AID_オルフェウス', JOIN] + a[2:]
            if b not in out: out.append(b)
    return out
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
        if want(c) != c: plan[r] = want(c)
    if plan:
        for r, c in plan.items(): set_cond(inst['rows'] + rs * r, c)
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
        open(path, 'wb').write(K.encode())
    K0 = IsFile(open(bk, 'rb').read()); i0 = Schema(K0).inst[0]
    K1 = IsFile(open(path, 'rb').read()); i1 = Schema(K1).inst[0]; t1 = Schema(K1).types[i1['type']]
    assert i0['count'] == i1['count']
    diff = []
    for r in range(i1['count']):
        a = [cell(K0, i0['rows'] + rs * r, f) for f in t1['fields']]; b = [cell(K1, i1['rows'] + rs * r, f) for f in t1['fields']]
        if a != b:
            assert a[1:] == b[1:] and b[0] == want(a[0]), r; diff.append((r, b[0]))
    assert len(diff) == 3, diff
    print(os.path.relpath(path, R), 'rows changed now', len(plan), '| differ from backup:', diff)
