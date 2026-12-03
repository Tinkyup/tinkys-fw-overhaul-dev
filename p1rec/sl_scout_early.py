"""Owner 2026-12-02: with NG+ on, Solel and Lyrah should be recruitable from chapter 1. Their 18 scout rows were copies of
Anna's: 名声レベル 10 and 必要フラグ [同期_日付_スカウト可能_メインPC] (the game's Part 1 recruiting date). Now 名声レベル 1,
必要フラグ []. Gate unchanged: スカウト終了フラグ [FW_非周回] (NG+ test). Backup Reliance.before_slearly.bin. Idempotent."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Reliance.bin'
K = IsFile(open(G, 'rb').read()); S = Schema(K); x = [q for q in S.inst if q['name'] == 'スカウト'][0]; t = S.types[x['type']]; F = t['fields']
jr = [f[0] for f in F].index('名声レベル'); jf = [f[0] for f in F].index('必要フラグ'); je = [f[0] for f in F].index('スカウト終了フラグ')
cur = None; todo = []
for r in range(x['count']):
    o = x['rows'] + t['rs'] * r; cur = key(K, o) or cur
    if cur in ('PID_ソレル', 'PID_ライラー'):
        assert cell(K, o, F[je]) == ['FW_非周回']; todo.append(o)
assert len(todo) == 18
for o in todo:
    assert F[jr][1] == 'u16'; struct.pack_into('<H', K.data, o + F[jr][3], 1)
    a = o + F[jf][3]; K.ptr.pop(a + 8, None); struct.pack_into('<HH', K.data, a, 0, 8); struct.pack_into('<Q', K.data, a + 8, 0)
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); S = Schema(K); x = [q for q in S.inst if q['name'] == 'スカウト'][0]
B = IsFile(open('/home/claude/p1rec/Reliance.before_slearly.bin', 'rb').read()); SB = Schema(B); xb = [q for q in SB.inst if q['name'] == 'スカウト'][0]
ch = [r for r in range(x['count']) if [cell(K, x['rows'] + t['rs'] * r, f) for f in F] != [cell(B, xb['rows'] + t['rs'] * r, f) for f in F]]
print('changed rows', len(ch), [cell(K, x['rows'] + t['rs'] * ch[0], f) for f in F])
