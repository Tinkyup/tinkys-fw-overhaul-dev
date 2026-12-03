"""Owner 2026-12-02: the Dagsion certification vendor (帝都ダグシオン_手形屋) sells 5 Master Licenses that come back every
chapter: Part 1 row 3 (IID_最上級資格手形, ['1部','10章以降'], from the owner's base mod) 在庫数 2 -> 5, 章補給 1 -> 5.
Backup Item.before_mastercert.bin. Idempotent."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
K = IsFile(open(G, 'rb').read()); sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '店'][0]; F = sc.types[inst['type']]['fields']
assert [f[0] for f in F[7:9]] == ['在庫数', '章補給'], F[7:9]
for r in range(inst['count']):
    a = inst['rows'] + 48 * r
    if key(K, a) == '帝都ダグシオン_手形屋':
        o = K.target(a + 0x20)[1] + 112 * 3
        assert cell(K, o, F[1]) == 'IID_最上級資格手形' and cell(K, o, F[2]) == ['1部', '10章以降']
        for f, v in ((F[7], 5), (F[8], 5)):
            fmt = {'u8': '<B', 'i8': '<b', 'u16': '<H', 'i16': '<h', 'i32': '<i', 'u32': '<I'}[f[1]]; struct.pack_into(fmt, K.data, o + f[3], v)
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '店'][0]
for r in range(inst['count']):
    a = inst['rows'] + 48 * r
    if key(K, a) == '帝都ダグシオン_手形屋':
        tg = K.target(a + 0x20)[1]
        for i in range(struct.unpack_from('<H', K.data, a + 0x12)[0]): print(i, [cell(K, tg + 112 * i, f) for f in F][1:])
