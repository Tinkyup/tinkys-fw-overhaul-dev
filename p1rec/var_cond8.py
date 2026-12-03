"""(var_cond8.py: same fix for Variable.bin 条件, owner 2026-12-02.) AssetTable 条件 is string[,]: the game's own inner lists have 8-byte elements. Rows edited through SK.nested (written
for Skill's data[,] lists) got 16-byte elements. Rewrites every such list with 8-byte elements; content unchanged.
usage: asset_cond8.py <AssetTable path>..."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from dump import cell
for P in sys.argv[1:]:
    A = SK(P); K = A.K; n = A.i['count']; rs = A.t['rs']; b0 = A.i['rows']; J = [j for j, f in enumerate(A.F) if f[0] == '条件'][0]; f0 = A.F[J]
    before = [[cell(K, b0 + rs * r, f) for f in A.F] for r in range(n)]; fixed = []
    for r in range(n):
        a = b0 + rs * r + f0[3]; cnt, es = struct.unpack_from('<HH', K.data, a)
        if not cnt: continue
        outer = K.target(a + 8)[1]; bad = any(struct.unpack_from('<HH', K.data, outer + es * m)[1] != 8 for m in range(cnt))
        if not bad: continue
        conds = before[r][J]; no = K.append(bytes(16 * len(conds)))
        for m, cl in enumerate(conds):
            inner = K.append(bytes(8 * len(cl)))
            for q, t in enumerate(cl): K.set_ptr(inner + 8 * q, ('s', t))
            struct.pack_into('<HH', K.data, no + 16 * m, len(cl), 8); K.set_ptr(no + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(conds), 16); K.set_ptr(a + 8, ('d', no)); fixed.append(r)
    open(P, 'wb').write(K.encode())
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(n)]
    assert after == before
    left = 0
    for r in range(n):
        a = B.i['rows'] + rs * r + f0[3]; cnt, es = struct.unpack_from('<HH', B.K.data, a)
        if cnt:
            outer = B.K.target(a + 8)[1]; left += sum(1 for m in range(cnt) if struct.unpack_from('<HH', B.K.data, outer + es * m)[1] != 8)
    print(P[-52:], 'rows rewritten', len(fixed), fixed[:12], '... 16-byte lists left', left)
