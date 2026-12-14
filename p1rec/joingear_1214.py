"""Owner 2026-12-14 (after joinitems_code.py): starting gear of three recruits.
- Credna: "take the Wooden Axe out of Credna growth list" -> Growth.bin GLID_クレール, category-4 row, column 1 (木製の斧) emptied
  (null string, as every empty column). At her join level 1 the growth list then gives nothing, so joinitems_code.py hands
  out her Person 初期アイテム (IID_クレールの大槌). Later columns (青銅の斧 at 5, 鉄の斧 at 12) unchanged.
- Orpheus: "salamander instead" -> Person PID_オルフェウス 初期アイテム [IID_鉄の籠手] -> [IID_サラマンダー].
- Hong Hua: "add magic wand" -> Person PID_コウカ 初期アイテム [IID_傷薬] -> [IID_傷薬, IID_魔導の杖] (Magic Staff).
Backups p1rec/bak_joingear/ (first run); always rebuilds from them; diffs the result against them."""
import sys, os, shutil, struct
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_joingear/'; os.makedirs(BK, exist_ok=True)
for n in ('Person.bin', 'Growth.bin'):
    if not os.path.exists(BK + n): shutil.copy(G + n, BK + n)
I = SK(G + 'Item.bin')
# ---- Person
P = SK(BK + 'Person.bin')
FI = next(i for i, f in enumerate(P.F) if f[0] == '初期アイテム'); assert P.F[FI][1:3] == ('data[]', 16), P.F[FI]
plan = {'PID_オルフェウス': (['IID_鉄の籠手'], ['IID_サラマンダー']),
        'PID_コウカ': (['IID_傷薬'], ['IID_傷薬', 'IID_魔導の杖'])}
for k, (old, new) in plan.items():
    assert P.get(k, FI) == old, (k, P.get(k, FI))
    for x in new: assert x in I.rows, x
    P.strs(k, FI, new)
P.save(G + 'Person.bin')
B, N = SK(BK + 'Person.bin'), SK(G + 'Person.bin')
assert list(B.rows) == list(N.rows)
for k in B.rows:
    for j in range(len(B.F)):
        if k in plan and j == FI: assert N.get(k, j) == plan[k][1], k
        else: assert B.get(k, j) == N.get(k, j), (k, B.F[j][0])
# ---- Growth
def gl(path, name):
    K = IsFile(open(path, 'rb').read()); S = Schema(K)
    x = [x for x in S.inst if x['name'] == '成長リスト'][0]; t = S.types[x['type']]
    out = {}
    for lo, nm in K.labels:
        nm = nm if isinstance(nm, str) else K.pstr(nm)
        if not str(nm).startswith('GLID_'): continue
        c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; sl = K.target(lo + 0x20)
        if not sl or sl[0] != 'd': continue
        out[nm] = [(sl[1] + t['rs'] * k, [cell(K, sl[1] + t['rs'] * k, f) for f in t['fields']]) for k in range(c)]
    return K, t['fields'], out
K, F, GLS = gl(BK + 'Growth.bin', 'GLID_クレール')
F1 = F[1]; assert F1[0] == '1' and F1[1] == 'string', F1
rows = GLS['GLID_クレール']; hit = [(o, r) for o, r in rows if r[0] == 4]
assert len(hit) == 1 and hit[0][1][1] == '木製の斧', hit
a = hit[0][0] + F1[3]; assert a in K.ptr
K.ptr.pop(a); struct.pack_into('<Q', K.data, a, 0)
open(G + 'Growth.bin', 'wb').write(K.encode())
_, _, A = gl(BK + 'Growth.bin', ''); _, _, Bn = gl(G + 'Growth.bin', '')
assert list(A) == list(Bn)
for nm in A:
    for (oa, ra), (ob, rb) in zip(A[nm], Bn[nm]):
        if nm == 'GLID_クレール' and ra[0] == 4: assert rb[1] is None and ra[2:] == rb[2:] and ra[0] == rb[0], rb[:6]
        else: assert ra == rb, nm
print('Person', {k: v[1] for k, v in plan.items()}, '| GLID_クレール cat 4 col 1 emptied')
