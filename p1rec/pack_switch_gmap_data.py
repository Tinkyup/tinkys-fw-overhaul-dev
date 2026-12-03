"""One pack, step 5 data (owner 2026-12-03; design 2.2; trace by a read-only subagent, key points re-checked): skirmish forces
under the Original Difficulty switch. Gmap.bin 勢力 (221 rows, 200 bytes): メンバー (data[] at +0x88) is the base game's list
followed by extra entries (up to 10) in 189 rows; everything else in Gmap.bin equals the no-difficulty / base file.
The base count cannot be derived from the list, so it is stored in the row's padding byte +0x21 (after 種類 u8 at +0x20,
before 名前 at +0x28; zero in every row, asserted) for those 189 rows; 0 = no clamp. pack_switch_diffrows_code.py clamps the
member count to it while the switch is ON. Backup p1rec/Gmap.before_pswgmap.bin (first run). Idempotent."""
import sys, os, shutil, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile
from isschema import Schema
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Gmap.bin'; V = '/home/claude/gd/x/GameData/Gmap.bin'
BK = '/home/claude/p1rec/Gmap.before_pswgmap.bin'
if not os.path.exists(BK): shutil.copy(G, BK)
def tab(path):
    K = IsFile(open(path, 'rb').read()); S = Schema(K); x = [x for x in S.inst if x['name'] == '勢力'][0]
    return K, x, S.types[x['type']]
K, x, t = tab(BK); KV, xv, tv = tab(V)
F = {f[0]: f for f in t['fields']}; rs = t['rs']
assert rs == 200 and x['count'] == xv['count'] == 221 and F['種類'][-1] == 0x20 and F['名前'][-1] == 0x28 and F['メンバー'][-1] == 0x88
assert F['種類'][1] == 'u8' and all(f[-1] < 0x21 or f[-1] >= 0x28 for f in t['fields'])
n = 0
for r in range(x['count']):
    o, ov = x['rows'] + rs * r, xv['rows'] + tv['rs'] * r
    assert K.data[o + 0x21] == 0 and all(K.data[o + k] == 0 for k in range(0x21, 0x28)), r
    m, mv = cell(K, o, F['メンバー']) or [], cell(KV, ov, F['メンバー']) or []
    if m == mv: continue
    assert m[:len(mv)] == mv and 0 < len(mv) < 256, r
    K.data[o + 0x21] = len(mv); n += 1
open(G, 'wb').write(K.encode())
K2, x2, _ = tab(G)
assert len(K2.data) == len(K.data)
B = IsFile(open(BK, 'rb').read())
diff = [i for i in range(len(K2.data)) if K2.data[i] != B.data[i]]
assert all((i - x2['rows']) % rs == 0x21 for i in diff) and len(diff) == n and K2.ptr == B.ptr
print('rows with a base count byte', n, '| counts', sorted({K2.data[x2['rows'] + rs * r + 0x21] for r in range(221)} - {0}))
