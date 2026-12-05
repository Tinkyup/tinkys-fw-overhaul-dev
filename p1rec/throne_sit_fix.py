"""Owner 2026-12-05: "kalla standing up on the throne after given a gift - can you make her keep her sitting pose when
given a gift or recruiting at the throne". The throne rows (gods_recruit_inside.py added 自由行動 / 月会話) seat Mars and
Kalla with アニメ再生 IdleSitLoop, which a talk replaces. The game's own seated talk partners use 固定アニメ再生 instead:
占い用アナトリア (自由行動 + 固定アニメ再生 IdleSitLoop) and Gabriel in the dungeon (月会話 + 固定アニメ再生 IdleSitLoop).
Change (Hub_000.bin): 玉座マーズ / 玉座カーラ: アニメ再生 [IdleSitLoop] -> 固定アニメ再生 [IdleSitLoop], same slot.
Jurah's and Smyrnos's throne rows have no sitting animation (they stand) and are unchanged.
Backup p1rec/bak_thronesit/Hub_000.bin; idempotent; every other script cell checked against the backup."""
import os, shutil
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
F = ns['F']; P = ns['P']; rs, sl = ns['CH']
BK = '/home/claude/p1rec/bak_thronesit/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Hub_000.bin'): shutil.copy(P, BK + 'Hub_000.bin')
ROWS = {'キャラ_A120_1部': '玉座マーズ', 'キャラ_A150_1部': '玉座カーラ'}
ch = 0
for g, lb in ROWS.items():
    o = ns['find_rows'](g, rs, lb); assert len(o) == 1, (g, lb); o = o[0]
    sc = ns['get_scripts'](o, sl)
    new = [('固定アニメ再生', a) if (n, a) == ('アニメ再生', ['IdleSitLoop']) else (n, a) for n, a in sc]
    assert ('固定アニメ再生', ['IdleSitLoop']) in new, sc
    if new != sc: ns['set_scripts'](o, sl, new); ch += 1
    print(lb, new)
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
assert all(g in ROWS and l == ROWS[g] for g, l in diff), diff
print('rows changed now', ch, '| differ from backup:', diff)
