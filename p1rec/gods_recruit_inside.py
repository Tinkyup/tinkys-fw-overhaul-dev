"""Owner 2026-12-05: "gods availability should match when they are available for audience (Jurah's temple is available
for audience but Jurah is not there)" - seen on her holy day (Thursday). Owner chose "Recruit inside".
Cause (reasoned, not traced in code): on each god's holy day the mod's outside row (<god>_FW, キャラ_A1_1部, 2026-11-24)
placed the god in front of the temple; the audience row inside (謁見日<god>) then did not show. Only one placement per
character per day is assumed.
Change (Hub_000.bin, rows found by label):
 - deleted from キャラ_A1_1部: マーズ_FW, スミルノス_FW, ジュラ_FW, カーラ_FW (no other script reads them);
 - the throne rows 玉座マーズ / 玉座スミルノス / 玉座ジュラ / 玉座カーラ get 自由行動 + 月会話 appended (talk -> monthly talk /
   scout like the old outside rows; Kalla's row has one free script slot (6 max), so it gets 自由行動 only; the scout itself stays gated by the Reliance rows: recruit switch, Renown, flags).
   On audience days the audience row (謁見日<god>) is used as before; Jurah's / Mars's / Kalla's throne rows already
   skip that day (!キャラ配置済 謁見日<god>), Smyrnos's is the game's own (from 1449/5/8, both rows).
 - Credna keeps クレール_FW (Saturdays): her temple has no audience row and her throne row starts 1449/9/28.
 - Not kept from the outside rows: the Grand Festival gate and the !キャラ配置済 test (the throne rows have the game's own).
Backup p1rec/bak_godsinside/Hub_000.bin before the first run; idempotent."""
import os, shutil, struct
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
F = ns['F']; P = ns['P']; rs, sl = ns['CH']
BK = '/home/claude/p1rec/bak_godsinside/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
OUT = ['マーズ_FW', 'スミルノス_FW', 'ジュラ_FW', 'カーラ_FW']
THRONE = {'キャラ_A120_1部': '玉座マーズ', 'キャラ_A130_1部': '玉座スミルノス', 'キャラ_A110_1部': '玉座ジュラ', 'キャラ_A150_1部': '玉座カーラ'}
ADD = [('自由行動', []), ('月会話', [])]
ch = 0
offs = [o for lb in OUT for o in ns['find_rows']('キャラ_A1_1部', rs, lb)]
if offs: ns['delete_rows']('キャラ_A1_1部', rs, offs); ch += len(offs)
for g, lb in THRONE.items():
    o = ns['find_rows'](g, rs, lb); assert len(o) == 1, (g, lb, o); o = o[0]
    sc = ns['get_scripts'](o, sl); add = ADD[:len(sl) - len([x for x in sc if x not in ADD])]; assert add and add[0][0] == '自由行動', (lb, sc)
    if [x for x in sc if x in ADD] != add: ns['set_scripts'](o, sl, [x for x in sc if x not in ADD] + add); ch += 1
if ch: open(P, 'wb').write(F.encode())
# check against the backup
ns2 = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns2)
for lb in OUT: assert not ns2['find_rows']('キャラ_A1_1部', rs, lb), lb
assert len(ns2['find_rows']('キャラ_A1_1部', rs, 'クレール_FW')) == 1
for g, lb in THRONE.items():
    o = ns2['find_rows'](g, rs, lb)[0]; print(g, lb, ns2['get_scripts'](o, sl))
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0].replace("P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'", "P=%r" % (BK + 'Hub_000.bin'))
n0 = {}; exec(src, n0)
def rowset(n):
    out = {}
    for _, name in n['F'].labels:
        if not name.startswith('キャラ'): continue
        lo, c, b = n['grp'](name)
        out[name] = [(n['s'](b + rs * k + 32), n['s'](b + rs * k + 40), n['get_scripts'](b + rs * k, sl), bytes(n['F'].data[b + rs * k + 48:b + rs * k + rs])) for k in range(c)]
    return out
A, B = rowset(n0), rowset(ns2); assert set(A) == set(B)
for name in A:
    a = [r for r in A[name] if not (name == 'キャラ_A1_1部' and r[1] in OUT)]
    if name in THRONE: a = [(p, l, (s + ADD)[:len(sl)] if l == THRONE[name] else s, d) for p, l, s, d in a]
    assert [r[:3] for r in a] == [r[:3] for r in B[name]], name
print('ok: rows deleted', len(OUT), 'throne rows', len(THRONE), '; everything else unchanged')
