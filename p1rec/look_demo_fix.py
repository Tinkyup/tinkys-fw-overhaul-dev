"""Enemy Shenlo / Baozi in Part 3 Ishmael-route cutscenes showed their normal look (owner, 2026-12-07, 3_ISM_c03).
The game gives the underworld look through [AID_x, AID_x冥将] (Timeline_Part3_Ism sets AID_x冥将 for the whole route).
look_pid_fix.py added !SID_x本人 / !PID_x to that group so the recruited unit stays normal in the People tab, bath and
dining; that also excludes the cutscene actor. This adds one group [AID_x, AID_x冥将, デモ, !拠点, !テルマエ]: the game's
condition again, for cutscenes only (hub / dining 拠点 and bath テルマエ stay excluded).
Backups X.before_lookdemo.bin. Idempotent. usage: look_demo_fix.py <AssetTable path>..."""
import sys, struct, os, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
NAMES = ['シンラ', 'ヒョウシ']
for path in sys.argv[1:]:
    bk = path[:-4] + '.before_lookdemo.bin'
    if not os.path.exists(bk): shutil.copy(path, bk)
    A = SK(path); K = A.K; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; f0 = A.F[0]
    before = [[cell(K, b0 + rs * r, f) for f in A.F] for r in range(n)]; done = {}
    for nm in NAMES:
        g2 = ['AID_' + nm, 'AID_%s冥将' % nm, '!SID_%s本人' % nm, '!PID_' + nm]
        add = ['AID_' + nm, 'AID_%s冥将' % nm, 'デモ', '!拠点', '!テルマエ']
        hit = [r for r in range(n) if before[r][0] and g2 in before[r][0] and ['PID_冥将_' + nm] in before[r][0]]
        assert len(hit) == 1, (path, nm, hit); r = hit[0]
        if add in before[r][0]: continue
        new = before[r][0] + [add]
        a = b0 + rs * r + f0[3]; no = K.append(bytes(16 * len(new)))
        for m, cl in enumerate(new):
            inner = K.append(bytes(8 * len(cl)))
            for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
            struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(new), 16); K.set_ptr(a + 8, ('d', no)); done[r] = new
    if done: open(path, 'wb').write(K.encode())
    B = SK(path); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    O = SK(bk); orig = [[cell(O.K, O.i['rows'] + rs * r, f) for f in O.F] for r in range(n)]
    for r in range(n):
        if after[r] != orig[r]:
            assert after[r][1:] == orig[r][1:] and after[r][0][:-1] == orig[r][0] and after[r][0][-1][2] == 'デモ', r
    print(path[-60:], 'rows changed now', sorted(done), '| rows differing from backup', [r for r in range(n) if after[r] != orig[r]])
