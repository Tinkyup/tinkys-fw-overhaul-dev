"""Owner 2026-12-02: Orpheus in data form until recruited, via the AssetTable keyword SID_電子兵 (キーワード column; the
game's own data soldiers and Katarina / Hannibal get the data look this way).
- Variable.bin: FW_オルフェウス電子 (end section like FW_周回, not saved), written by orpheus_roam_code.py at every hub load:
  1 while PID_オルフェウス is not on the player side (0x6EC820, mask 0xF1), 0 once he is.
- AssetTable.bin (both files): the alternative [AID_オルフェウス, 拠点, !加入_オルフェウス] of rows 6181 (keyword SID_電子兵 +
  Vision material / footsteps), 6191 / 6192 (white colours) becomes [AID_オルフェウス, FW_オルフェウス電子] (+ Spine for 6192).
  加入_オルフェウス is no Variable.bin name (vanilla look conditions use Variable.bin names, e.g. 進行_... in row 1639), so the
  old alternative may never have matched. No 拠点 any more: while he is not recruited he is in data form everywhere.
Backups p1rec/bak_orpheuskw/. Idempotent."""
import sys, os, struct, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_orpheuskw/'; os.makedirs(BK, exist_ok=True)
VAR = 'FW_オルフェウス電子'
# ---- Variable.bin
if not os.path.exists(BK + 'Variable.bin'): shutil.copy(G + 'Variable.bin', BK + 'Variable.bin')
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
    open(G + 'Variable.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K); i = [x for x in Sc.inst if x['name'] == '変数'][0]
rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
a, b = rowsv[VAR], rowsv['FW_周回']
print(VAR, [cell(K, a, f) for f in Fd][1:] == [cell(K, b, f) for f in Fd][1:], [(f[0], cell(K, a, f)) for f in Fd if cell(K, a, f) not in (0, None, [], '')])
# ---- AssetTable
PATHS = [G + 'AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
OLDJ = ['AID_オルフェウス', '拠点', '!加入_オルフェウス']; NEWJ = ['AID_オルフェウス', VAR]
for n_, P in enumerate(PATHS):
    if not os.path.exists(BK + 'asset%d.bin' % n_): shutil.copy(P, BK + 'asset%d.bin' % n_)
    A = SK(P); rs = A.t['rs']; b0 = A.i['rows']; cnt = A.i['count']
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(cnt)]
    for r in (6181, 6191, 6192):
        c = before[r][0]; new = []
        for alt in c:
            core = [t for t in alt if t != 'Spine']
            if core == OLDJ: alt = NEWJ + (['Spine'] if 'Spine' in alt else [])
            new.append(alt)
        assert any(alt[:2] == NEWJ for alt in new), (P, r, c)
        A.rows = {'x': b0 + rs * r}; A.nested('x', 0, new)
    A.save(P)
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert len(after) == cnt
    for r in range(cnt):
        if r in (6181, 6191, 6192): assert after[r][1:] == before[r][1:]
        else: assert after[r] == before[r], r
    print(P[len(R):], {r: after[r][0] for r in (6181, 6191, 6192)}, 'kw6181', after[6181][48])
