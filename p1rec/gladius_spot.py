"""Owner 2026-12-05: "Gladius and fortuna are taking the same spot in dagsion" (screenshot: both stand on one spot).
Found: Gladius's Part 1 rows グラディウス_FW / グラディウスB_FW (キャラ_A1_1部) were made with Fortuna's coordinates
(フォトナ_FW, -21.6 62.0 -87.2). Their day tests differ (Wednesday / Sunday), so why both showed on one day was NOT traced;
moving him removes the overlap whatever the cause.
New spot: (-12.88, 59.0, -90.82), angle from the base game's row there. It is used by セオドラ (Sunday) and ペペ_FW
(Thursday) only, so it is free on Wednesday, and it is a named character's standing spot (valid ground). About 9 m from
the old spot.
Backup p1rec/bak_gladspot/Hub_000.bin; idempotent; only those two rows' coordinates differ from the backup."""
import os, shutil, struct
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
F = ns['F']; P = ns['P']; rs, sl = ns['CH']
BK = '/home/claude/p1rec/bak_gladspot/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
G = 'キャラ_A1_1部'
ref = ns['find_rows'](G, rs, 'セオドラ'); ref = [o for o in ref if [round(x, 2) for x in struct.unpack_from('<3f', F.data, o + 80)] == [-12.88, 59.0, -90.82]]
assert len(ref) == 1, ref; NEW = struct.unpack_from('<4f', F.data, ref[0] + 80)
ch = 0
for lb in ('グラディウス_FW', 'グラディウスB_FW'):
    o = ns['find_rows'](G, rs, lb); assert len(o) == 1, lb; o = o[0]
    cur = struct.unpack_from('<4f', F.data, o + 80)
    assert [round(x, 2) for x in cur[:3]] in ([-21.6, 62.0, -87.2], [round(x, 2) for x in NEW[:3]]), cur
    if cur != NEW: struct.pack_into('<4f', F.data, o + 80, *NEW); ch += 1
if ch: open(P, 'wb').write(F.encode())
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]
n0 = {}; exec(src.replace("P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'", "P=%r" % (BK + 'Hub_000.bin')), n0)
n1 = {}; exec(src, n1)
def allrows(n):
    out = {}
    for _, name in n['F'].labels:
        if not name.startswith('キャラ'): continue
        lo, c, b = n['grp'](name)
        out[name] = [(n['s'](b + rs * k + 40), n['get_scripts'](b + rs * k, sl), bytes(n['F'].data[b + rs * k + 80:b + rs * k + 96])) for k in range(c)]
    return out
A, B = allrows(n0), allrows(n1); assert set(A) == set(B)
diff = [(g, a[0]) for g in A for a, b in zip(A[g], B[g]) if a != b]
assert sorted(l for g, l in diff) == ['グラディウスB_FW', 'グラディウス_FW'] or (not diff and not ch) or all(g == G for g, l in diff), diff
print('new spot', [round(x, 2) for x in NEW], '| rows changed now', ch, '| differ from backup:', diff)
