"""Owner 2026-12-03: Orpheus shows in data form in Dagsion, but his talk portrait is still the normal one; use the game's own
"unknown Orpheus" portrait (容姿情報 FID_オルフェウス通信: face 162Unknown, voice Orp0, 会話フェイス ノイズ再生 = 1).
- AssetTable.bin (both files: Mods and 'Timeskip looks in Part 1'): the Orpheus-only data-form row (white colours; 条件
  [AID_オルフェウス, SID_電子兵] / [AID_オルフェウス, FW_オルフェウス電子], no Spine) gets 容姿 = オルフェウス通信.
  His normal row (AID_オルフェウス, 容姿 オルフェウス) comes earlier; a later matching row's 容姿 wins, the same way the
  game's own Part 3 rows swap portraits (checked below on the vanilla table).
- No 容姿情報 row is added (vanilla row), so make_exclude.py (no-outfits pack, rebuilt from vanilla + edited アセットテーブル
  rows) carries the edit unchanged.
Backups p1rec/bak_orpheusface/. Always rebuilds from the backup; idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_orpheusface/'; os.makedirs(BK, exist_ok=True)
VAN = '/home/claude/gd/x/GameData/AssetTable.bin'
FACE = 'オルフェウス通信'
J1 = ['AID_オルフェウス', 'SID_電子兵']; J2 = ['AID_オルフェウス', 'FW_オルフェウス電子']
F_YOSHI = 46   # アセットテーブル field 容姿 (data, 16 bytes)

def faces(K):
    S = Schema(K); i = [x for x in S.inst if x['name'] == '容姿情報'][0]; t = S.types[i['type']]
    return {key(K, i['rows'] + t['rs'] * r) for r in range(i['count'])}

# ---- the game's own data: 容姿 value v always names the 容姿情報 row FID_v; later rows override earlier ones
KV = IsFile(open(VAN, 'rb').read()); fv = faces(KV); V = SK(VAN)
vrows = [[cell(V.K, V.i['rows'] + V.t['rs'] * r, f) for f in V.F] for r in range(V.i['count'])]
vals = {row[F_YOSHI] for row in vrows if row[F_YOSHI]}
assert all('FID_' + v in fv for v in vals), [v for v in vals if 'FID_' + v not in fv][:5]
p3 = [(r, row[0], row[F_YOSHI]) for r, row in enumerate(vrows) if row[F_YOSHI] and str(row[F_YOSHI]).endswith('３部')]
base = {row[F_YOSHI]: r for r, row in enumerate(vrows) if row[F_YOSHI] and row[0] and len(row[0]) == 1 and len(row[0][0]) == 1}
print('vanilla: %d distinct 容姿 values, all have FID_ rows; Part 3 portrait rows %d, e.g.' % (len(vals), len(p3)),
      [(r, c, v, 'base row', base.get(v[:-2])) for r, c, v in p3[:3]])

PATHS = [G + 'AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
for n_, P in enumerate(PATHS):
    b = BK + 'asset%d.bin' % n_
    if not os.path.exists(b): shutil.copy(P, b)
    shutil.copy(b, P)                                  # rebuild from backup
    assert 'FID_' + FACE in faces(IsFile(open(P, 'rb').read()))
    A = SK(P); rs = A.t['rs']; b0 = A.i['rows']; cnt = A.i['count']
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(cnt)]
    tgt = [r for r in range(cnt) if before[r][0] and J1 in before[r][0] and J2 in before[r][0]]
    assert len(tgt) == 1, (P, tgt)
    r = tgt[0]; assert before[r][F_YOSHI] is None, before[r][F_YOSHI]
    slot = b0 + rs * r + A.F[F_YOSHI][3]
    assert slot not in A.K.ptr and not any(A.K.data[slot:slot + 16])
    A.K.set_ptr(slot, ('s', FACE))
    if slot not in A.K.slot_order: A.K.slot_order.append(slot)
    open(P, 'wb').write(A.K.encode())
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * x, f) for f in B.F] for x in range(B.i['count'])]
    assert len(after) == cnt
    for x in range(cnt):
        if x == r: assert after[x][F_YOSHI] == FACE and after[x][:F_YOSHI] + after[x][F_YOSHI + 1:] == before[x][:F_YOSHI] + before[x][F_YOSHI + 1:]
        else: assert after[x] == before[x], x
    # other instances (容姿情報 etc.) unchanged
    KA, KB = IsFile(open(b, 'rb').read()), IsFile(open(P, 'rb').read())
    SA, SB = Schema(KA), Schema(KB)
    for ia, ib in zip(SA.inst[1:], SB.inst[1:]):
        ta = SA.types[ia['type']]
        assert ia['count'] == ib['count']
        for y in range(ia['count']):
            assert [cell(KA, ia['rows'] + ta['rs'] * y, f) for f in ta['fields']] == [cell(KB, ib['rows'] + ta['rs'] * y, f) for f in ta['fields']]
    # resolution: rows matching the data-form context, in order, that set 容姿
    def m(c, ctx): return bool(c) and any(all((t[1:] not in ctx) if t.startswith('!') else (t in ctx) for t in alt if t) for alt in c)
    for ctx in ({'AID_オルフェウス', 'FW_オルフェウス電子', '拠点'}, {'AID_オルフェウス', 'SID_電子兵', '拠点'}, {'AID_オルフェウス', '拠点'}):
        print('  ', sorted(ctx), '->', [(x, after[x][F_YOSHI]) for x in range(cnt) if after[x][F_YOSHI] and m(after[x][0], ctx)])
    print(P[len(R):], 'row', r, '条件', after[r][0], '容姿', after[r][F_YOSHI])
