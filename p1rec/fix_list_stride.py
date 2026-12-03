"""Owner 2026-12-01 (Dietrich ch. 3 SC12_03: win rule became 'defeat all enemies' / instant clear; Anatolia's boss
status lost after the Long work): copy_ucls.py and long_copy_skills.py wrote 強制スキル / 除外スキル of 335 Person rows
with 8-byte entries ('<HH' count, 8). Both fields are schema type data[] with 16-byte entries (name + an 8-byte slot);
vanilla uses 16 in all 1971 / 78 rows, as does the proven writer work72/sk.py strs(). This rewrites every Person list
field whose entry size differs from the schema's, same names in the same order, 16-byte entries.
Backup p1rec/Person.before_stridefix.bin. Idempotent."""
import sys, os, shutil, struct
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'
B = '/home/claude/p1rec/Person.before_stridefix.bin'
if not os.path.exists(B): shutil.copy(G, B)
P = SK(G)
before = {k: [P.get(k, j) for j in range(len(P.F))] for k in P.rows if k}
fixed = []
for k, o in P.rows.items():
    if not k: continue
    for j, f in enumerate(P.F):
        if f[1] != 'data[]': continue
        a = o + f[3]; n, es = struct.unpack_from('<HH', P.K.data, a)
        if es == f[2] or n == 0 and es in (8, 16): continue
        items = before[k][j]
        assert all(isinstance(x, str) for x in items), (k, f[0], items)
        P.strs(k, j, items); fixed.append((k, f[0], es, len(items)))
P.save(G)
Q = SK(G)
for k in before:
    for j, f in enumerate(Q.F):
        assert Q.get(k, j) == before[k][j], (k, f[0])
        if f[1] == 'data[]':
            n, es = struct.unpack_from('<HH', Q.K.data, Q.rows[k] + f[3])
            assert es == f[2] or n == 0, (k, f[0], es)
print('fixed lists', len(fixed), 'rows', len({x[0] for x in fixed}))
print('by field', {fl: sum(1 for x in fixed if x[1] == fl) for fl in {x[1] for x in fixed}})
print('all cell values unchanged; every data[] list now uses the schema entry size')

# Part 2: sheet 難易度差分 (difficulty rows), fields 初期スキル / 障壁アイテム (data[], 16-byte entries in vanilla's 83 rows):
# 46 lists in mod rows used 8-byte entries (Hard boss skills, DID_FW_Hard_*). Same names, same order, 16-byte entries.
from isfile import IsFile; from isschema import Schema
from dump import key, cell
K = IsFile(open(G, 'rb').read()); S = Schema(K)
inst = [i for i in S.inst if i['name'] == '難易度差分'][0]; t = S.types[inst['type']]
rowsD = [inst['rows'] + t['rs'] * r for r in range(inst['count'])]
befD = [[cell(K, o, f) for f in t['fields']] for o in rowsD]
n2 = 0
for o in rowsD:
    for f in t['fields']:
        if f[1] != 'data[]': continue
        a = o + f[3]; n, es = struct.unpack_from('<HH', K.data, a)
        if n == 0 or es == 16: continue
        items = cell(K, o, f); assert all(isinstance(x, str) for x in items), items
        arr = K.append(bytes(16 * len(items)))
        for q, x in enumerate(items): K.set_ptr(arr + 16 * q, ('s', x))
        struct.pack_into('<HH', K.data, a, len(items), 16); K.set_ptr(a + 8, ('d', arr)); n2 += 1
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); S = Schema(K)
inst = [i for i in S.inst if i['name'] == '難易度差分'][0]; t = S.types[inst['type']]
for r, o in enumerate(inst['rows'] + t['rs'] * r for r in range(inst['count'])):
    assert [cell(K, o, f) for f in t['fields']] == befD[r], r
    for f in t['fields']:
        if f[1] == 'data[]':
            n, es = struct.unpack_from('<HH', K.data, o + f[3]); assert n == 0 or es == 16, (r, f[0], es)
Q = SK(G)
for k in before:
    for j in range(len(Q.F)): assert Q.get(k, j) == before[k][j], k
print('difficulty lists fixed', n2, '; all difficulty and person cells unchanged')
