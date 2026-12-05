"""Owner 2026-12-05 (Dietrich NG+, Part 1 ch. 4, 1449/3/27): Credna never appears; the other gods do, Saturdays checked.
Cause (from the data, not traced in code): her Saturday row クレール_FW (キャラ_A1_1部, the mod's) has '!キャラ配置済 クレール'.
The game's キャラ配置済 argument names a row (vanilla: the throne guards' 'キャラ配置済 玉座クレール'; Kalla's throne
'!キャラ配置済 謁見日カーラ'). The game's own row キャラ_A160 'クレール' (PID_クレール, no scripts, unchanged since vanilla)
has no condition, so it counts as placed every day and the Saturday row is always skipped.
Change (Hub_000.bin): that one script is removed from クレール_FW; the rest keep their order. No Part 1 row of hers overlaps
Saturday (masked rows: Monday / Wednesday). Backup p1rec/bak_crednasat/Hub_000.bin; idempotent; diffed against the backup."""
import os, shutil
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
F = ns['F']; P = ns['P']; rs, sl = ns['CH']
BK = '/home/claude/p1rec/bak_crednasat/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
DROP = ('!キャラ配置済', ['クレール'])
# Owner 2026-12-05 (new build, 1449/4/2): still not there on Saturday or Monday. The game's own row キャラ_A160 'クレール'
# (the room behind her temple A161, no scripts) stands her there every day. Hypothesis (reasoned, NOT traced): a free-roam
# row (自由行動) is placed only where the character's current placement is (0xFB4CD0 status 1 -> 0x910F00 location
# compared with the current area), so the A160 placement keeps her out of Dagsion. A160 row: not on Saturdays.
A160_DAYS = ('曜日指定', ['月', '火', '水', '木', '金', '日'])
o = ns['find_rows']('キャラ_A1_1部', rs, 'クレール_FW'); assert len(o) == 1, o; o = o[0]
sc = ns['get_scripts'](o, sl)
ch = 0
if DROP in sc: ns['set_scripts'](o, sl, [x for x in sc if x != DROP]); ch += 1
oa = [q for q in ns['find_rows']('キャラ_A160', rs, 'クレール')]; assert len(oa) == 1, oa; oa = oa[0]
assert ns['s'](oa + 32) == 'PID_クレール'
sa = ns['get_scripts'](oa, sl); assert sa in ([], [A160_DAYS]), sa
if sa == []: ns['set_scripts'](oa, sl, [A160_DAYS]); ch += 1
if ch: open(P, 'wb').write(F.encode())
ns2 = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns2)
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0].replace("P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'", "P=%r" % (BK + 'Hub_000.bin'))
n0 = {}; exec(src, n0)
def rowset(n):
    out = {}
    for _, name in n['F'].labels:
        if not name.startswith('キャラ'): continue
        lo, c, b = n['grp'](name)
        out[name] = [(n['s'](b + rs * k + 32), n['s'](b + rs * k + 40), n['get_scripts'](b + rs * k, sl), bytes(n['F'].data[b + rs * k + 48:b + rs * k + rs])) for k in range(c)]
    return out
A, B = rowset(n0), rowset(ns2); assert set(A) == set(B); diff = 0
for name in A:
    assert len(A[name]) == len(B[name]), name
    for a, b in zip(A[name], B[name]):
        if a[:3] == b[:3]: continue
        if name == 'キャラ_A160':
            assert a[1] == 'クレール' and a[2] == [] and b[2] == [A160_DAYS], (a[:3], b[:3]); diff += 1; print('A160 クレール', b[2]); continue
        assert name == 'キャラ_A1_1部' and a[1] == 'クレール_FW' and [x for x in a[2] if x != DROP] == b[2], (name, a[:3], b[:3])
        diff += 1; print('クレール_FW', b[2])
assert diff == 2, diff
print('ok: rows changed', diff)
