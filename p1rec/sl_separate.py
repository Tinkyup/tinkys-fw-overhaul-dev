"""Owner 2026-12-02: a user recruited Lyrah in Part 1 without a route clear, in Raksha's masked look.
Found: (1) the nine スカウト rows of Solel and Lyrah were copies of Anna's, so their only recruit gate was Anna's recruit
switch (スカウト終了フラグ [因果報酬_状態_13章以前]); nothing tied them to NG+. (2) Lyrah is PID_ライラー, the game's own
Raksha: the story places her in Dagsion in Dietrich's chapter 8 (Hub_000 キャラDIT_A1_1部8章 row 8), and she has a roster
number, so the random free-roam placement could put her anywhere. (3) Her masked look: AssetTable rows 2214-2217 switch
AID_ライラー to Raksha's mask (and later her bare face) while the story variables AID_ラクシャ / AID_ラクシャ仮面無し are set.
Changes:
- Variable.bin FW_非周回 (copy of FW_周回 with 初期値 1; written by orpheus_roam_code.py as 1 - FW_周回 at every hub load).
- Reliance.bin: Solel's and Lyrah's スカウト終了フラグ -> [FW_非周回] (set = Not Recruitable): recruitable only while the
  NG+ test holds (Elite Enemies + Clear Data Carry-Over ON, a route clear), wherever she is talked to.
- AssetTable.bin (both files) rows 2214-2217: each alternative gets !SID_[e]FW_Lyrah_veil (the playable record's hidden
  ability, which no story copy carries), so your Lyrah keeps her own look; the story Raksha is unchanged.
Backups p1rec/bak_slsep/. Idempotent."""
import sys, os, struct, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec', '/home/claude/work33'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
from addrow import set_strlist
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_slsep/'; os.makedirs(BK, exist_ok=True)
for f in ('Variable.bin', 'Reliance.bin', 'AssetTable.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
TS = R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin'
if not os.path.exists(BK + 'AssetTable_ts.bin'): shutil.copy(TS, BK + 'AssetTable_ts.bin')
VAR = 'FW_非周回'
K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K)
i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']
rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
if VAR not in rowsv:
    src = rowsv['FW_周回']; n = i['count']; end = i['rows'] + tt['rs'] * n
    K.insert(end, tt['rs']); mg = Merger(K, K); mg.copy_bytes(src if src < end else src + tt['rs'], end, tt['rs'])
    K.ptr.pop(end + Fd[0][3], None); K.set_ptr(end + Fd[0][3], ('s', VAR))
    ids = [struct.unpack_from('<H', K.data, i['rows'] + tt['rs'] * r + 0x16)[0] for r in range(n)]
    struct.pack_into('<H', K.data, end + 0x10, n); struct.pack_into('<H', K.data, end + 0x16, max(ids) + 1)
    Sc = Schema(K); i2 = [x for x in Sc.inst if x['name'] == '変数'][0]; struct.pack_into('<H', K.data, i2['at'] + 0x12, n + 1)
    fi = [f[0] for f in Fd].index('初期値'); f_ = Fd[fi]
    fmt = {'s8': '<b', 'u8': '<B', 's16': '<h', 'u16': '<H', 's32': '<i', 'u32': '<I', 'int': '<i'}[f_[1]]; assert f_[2] == 4
    struct.pack_into(fmt, K.data, end + f_[3], 1)
    open(G + 'Variable.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K); i = [x for x in Sc.inst if x['name'] == '変数'][0]
rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
print(VAR, [(f[0], cell(K, rowsv[VAR], f)) for f in Fd if cell(K, rowsv[VAR], f) not in (0, None, [], '')])
# Reliance scout gate
K2 = IsFile(open(G + 'Reliance.bin', 'rb').read()); S2 = Schema(K2); x2 = [q for q in S2.inst if q['name'] == 'スカウト'][0]; t2 = S2.types[x2['type']]
jf = [f[0] for f in t2['fields']].index('スカウト終了フラグ'); off = t2['fields'][jf][3]; cur = None; todo = []
for r in range(x2['count']):
    o = x2['rows'] + t2['rs'] * r; k = key(K2, o); cur = k or cur
    if cur in ('PID_ソレル', 'PID_ライラー'):
        assert cell(K2, o, t2['fields'][jf]) in (['因果報酬_状態_13章以前'], [VAR]); todo.append(o)
assert len(todo) == 18, len(todo)
for o in todo: set_strlist(K2, o + off, [VAR])
open(G + 'Reliance.bin', 'wb').write(K2.encode())
K2 = IsFile(open(G + 'Reliance.bin', 'rb').read()); S2 = Schema(K2); x2 = [q for q in S2.inst if q['name'] == 'スカウト'][0]
print('scout rows gated', sum(1 for r in range(x2['count']) if cell(K2, x2['rows'] + t2['rs'] * r, t2['fields'][jf]) == [VAR]))
# AssetTable
NEG = '!SID_[e]FW_Lyrah_veil'
for P in (G + 'AssetTable.bin', TS):
    A = SK(P); rs = A.t['rs']; b0 = A.i['rows']; cnt = A.i['count']
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(cnt)]
    for r in (2214, 2215, 2216, 2217):
        c = before[r][0]; assert all(alt[0] == 'AID_ライラー' and any('ラクシャ' in t for t in alt) for alt in c), (r, c)
        new = [alt if NEG in alt else alt + [NEG] for alt in c]
        A.rows = {'x': b0 + rs * r}; A.nested('x', 0, new)
    A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    for r in range(cnt):
        if r in (2214, 2215, 2216, 2217): assert after[r][1:] == before[r][1:]
        else: assert after[r] == before[r], r
    print(P[len(R):], {r: after[r][0] for r in (2214, 2215, 2216, 2217)})
