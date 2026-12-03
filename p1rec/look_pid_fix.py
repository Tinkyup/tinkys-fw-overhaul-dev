"""Recruited former Underworld Generals: their underworld look row was excluded through the forced marker skill
SID_<name>本人. Screens that show a unit without its skills (People tab portrait, bath, dining) ignore that marker, and
on the Part 3 Ishmael route the timeline sets AID_シンラ冥将 / AID_ヒョウシ冥将 for the whole route, so Shenlo and Baozi
showed the underworld look there. The two conditional groups of each row now also carry !PID_<name>, which does not
depend on skills. The third group (PID_冥将_<name>) is unchanged, so enemy generals keep the look.
usage: look_pid_fix.py <AssetTable path>..."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
NAMES = ['シンラ', 'ヒョウシ', 'ギルキルス', 'チルネシュ', 'チェイエン', 'ダヤン', 'レヒネル']
P = SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
for n in NAMES: assert 'PID_' + n in P.rows and 'PID_冥将_' + n in P.rows
for path in sys.argv[1:]:
    A = SK(path); K = A.K; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; f0 = A.F[0]
    before = [[cell(K, b0 + rs * r, f) for f in A.F] for r in range(n)]; done = {}
    for nm in NAMES:
        want = [['AID_' + nm, 'SID_冥界兵', '!SID_%s本人' % nm], ['AID_' + nm, 'AID_%s冥将' % nm, '!SID_%s本人' % nm], ['PID_冥将_' + nm]]
        new = [want[0] + ['!PID_' + nm], want[1] + ['!PID_' + nm], want[2]]
        plain = [want[0][:2], want[1][:2], want[2]]   # the game's own form (a copy that never got the marker fix)
        hit = [r for r in range(n) if before[r][0] in (want, plain)]
        if len(hit) != 1:
            assert [r for r in range(n) if before[r][0] == new], (path, nm, 'row not found'); continue
        a = b0 + rs * hit[0] + f0[3]; no = K.append(bytes(16 * len(new)))
        for m, cl in enumerate(new):
            inner = K.append(bytes(8 * len(cl)))
            for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
            struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(new), 16); K.set_ptr(a + 8, ('d', no)); done[hit[0]] = new
    open(path, 'wb').write(K.encode())
    B = SK(path); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    for r in range(n):
        if r in done: assert after[r][0] == done[r] and after[r][1:] == before[r][1:]
        else: assert after[r] == before[r], r
    print(path[-50:], 'rows changed', sorted(done))
