"""Owner 2026-12-06 (weapon handles in the unit's first colour; code: weapon_colour_code.py). Guard for the game's own
monster weapons whose material already has ChangeColorR0 (matb of W1_507 giant, W1_509L/R Titanis, W3_510 / W3_510x golem):
with 武器色 0 the code now falls back to the unit's first colour, which would change their look. Every AssetTable row with
one of those models in 右手 / 左手 and 武器色 == 0 gets 武器色 0x00000001 (bytes R 1, G 0, B 0, A 0: not 0, so the fallback
is skipped; as close to the old 0 as a non-zero value gets; byte order from the setter 0xBEE6A0 reading [x3]..[x3+3] and
the temple golems' 0xFFAB8888). Both AssetTables; backups bak_wepcol/asset<n>.bin; idempotent; only those cells differ."""
import sys, os, struct, shutil
for q in ('/home/claude', '/home/claude/gd', '/home/claude/work72'): sys.path.insert(0, q)
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; BK = '/home/claude/p1rec/bak_wepcol/'
FILES = [R + 'Mods/romfs/GameData/AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
MODELS = ('W1_507', 'W1_509L', 'W1_509R', 'W3_510', 'W3_510x')
os.makedirs(BK, exist_ok=True)
for n, path in enumerate(FILES):
    bk = BK + 'asset%d.bin' % n
    if not os.path.exists(bk): shutil.copy(path, bk)
    K = IsFile(open(path, 'rb').read()); S = Schema(K); inst = S.inst[0]; t = S.types[inst['type']]; rs = t['rs']
    FN = {f[0]: f for f in t['fields']}; WC = FN['武器色']; assert WC[1] == 'color' and WC[2] == 4
    ch = []
    for r in range(inst['count']):
        o = inst['rows'] + rs * r
        if any(cell(K, o, FN[h]) in MODELS for h in ('右手', '左手')) and struct.unpack_from('<I', K.data, o + WC[3])[0] == 0:
            struct.pack_into('<I', K.data, o + WC[3], 1); ch.append(r)
    if ch: open(path, 'wb').write(K.encode())
    K2 = IsFile(open(path, 'rb').read()); B = IsFile(open(bk, 'rb').read()); i2 = Schema(K2).inst[0]; ib = Schema(B).inst[0]
    assert i2['count'] == ib['count']; diff = []
    for r in range(ib['count']):
        for f in t['fields']:
            a, b_ = cell(K2, i2['rows'] + rs * r, f), cell(B, ib['rows'] + rs * r, f)
            if a != b_: diff.append((r, f[0], b_, a)); assert f[0] == '武器色' and b_ == 0 and a == 1, (r, f[0])
    print(path.split('04007EF01F8AE000/')[1], 'changed now', ch, '| differ from backup', [d[0] for d in diff])
