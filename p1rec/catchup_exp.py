"""Owner 2026-12-03 "make the low level units earn more catch up exp"; owner chose "Both curves".
Growth.bin 経験補正 lists (schema: 値 s8 @0x20, ノーマル / ハード / ルナティック u16 @0x22 / 0x24 / 0x26; row size 40):
- EID_レベル差補正 (経験計算 通常攻撃_レベル差補正; x = opponent level - unit level): rows 値 1..20 = 100 + 20 * 値
  (was 100 + 10 * 値), so 120 % at +1 .. 500 % at +20 and above (0x7E0280 uses the last row whose 値 <= x; the EXP
  routine 0x8050D0 caps the result at 500, 0x805168). Rows 値 <= 0 unchanged.
- EID_自レベル補正 (通常攻撃 / 補助魔法 / 補助スキル _自レベル補正; x = unit level): rows 値 1..21 = 300 - 10 * (値 - 1),
  so 300 % at Lv 1 .. 100 % at Lv 21 (was 150 % at Lv 1 .. 100 % at Lv 11-12, 95 % at Lv 21). Rows Lv 22+ unchanged.
All three difficulty columns get the same value (as before). Edits the current file in place (values only, no layout change),
so it survives later edits; re-run it after any script that rewrites Growth.bin from an older backup (solel_herald_learn.py,
add_tier_rows.py, ...). First-run backup p1rec/Growth.before_catchup.bin. Idempotent; diffs against the backup."""
import sys, os, shutil, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33'): sys.path.insert(0, p)
from isfile import IsFile
from isschema import Schema
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'
BK = '/home/claude/p1rec/Growth.before_catchup.bin'
if not os.path.exists(BK): shutil.copy(G, BK)
K = IsFile(open(G, 'rb').read()); Sc = Schema(K)
x = [x for x in Sc.inst if x['name'] == '経験補正'][0]; t = Sc.types[x['type']]; F = t['fields']; RS = t['rs']
assert RS == 40 and [(f[0], f[1], f[-1]) for f in F] == [('値', 's8', 0x20), ('ノーマル', 'u16', 0x22), ('ハード', 'u16', 0x24), ('ルナティック', 'u16', 0x26)], F
def name(n): return K.pstr(n) if not isinstance(n, str) else n
def lst(nm):
    lo = [l for l, n in K.labels if name(n) == nm]; assert len(lo) == 1, nm
    c = struct.unpack_from('<H', K.data, lo[0] + 0x12)[0]; b = K.target(lo[0] + 0x20)[1]
    return [b + RS * j for j in range(c)]
WANT = {'EID_レベル差補正': lambda v: 100 + 20 * v if 1 <= v <= 20 else None,
        'EID_自レベル補正': lambda v: 300 - 10 * (v - 1) if 1 <= v <= 21 else None}
n = 0
for nm, f in WANT.items():
    rows = lst(nm); vals = [cell(K, o, F[0]) for o in rows]
    assert vals == sorted(vals) and len(set(vals)) == len(vals), (nm, vals)
    need = range(1, 21) if nm == 'EID_レベル差補正' else range(1, 22); assert all(v in vals for v in need), nm
    for o in rows:
        w = f(cell(K, o, F[0]))
        if w is None: continue
        assert 0 < w <= 500
        for c in (0x22, 0x24, 0x26): struct.pack_into('<H', K.data, o + c, w); n += 1
open(G, 'wb').write(K.encode())
# checks against the backup (decoded): same data size, only those value cells differ, pointers / labels identical
K = IsFile(open(G, 'rb').read()); B = IsFile(open(BK, 'rb').read())
assert len(K.data) == len(B.data) and K.ptr == B.ptr and K.labels == B.labels
allowed = set()
for nm in WANT:
    for o in lst(nm):
        if WANT[nm](cell(K, o, F[0])) is not None: allowed.update(range(o + 0x22, o + 0x28))
d = [i for i in range(len(K.data)) if K.data[i] != B.data[i]]
assert set(d) <= allowed, [hex(i) for i in d if i not in allowed][:5]
for nm in WANT:
    print(nm, [(cell(K, o, F[0]), cell(K, o, F[1]), cell(K, o, F[2]), cell(K, o, F[3])) for o in lst(nm)][:24])
print('cells written', n, 'data bytes differing from backup', len(d))
