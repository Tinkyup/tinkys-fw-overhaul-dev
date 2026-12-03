"""Owner 2026-12-03 (approved for all affected units): Solel and Lyrah stand inside the mount when riding (as Castor did,
CHANGES.md "Castor - riding pose"). Cause: each unit's own on-foot battle animation set (..MA_W / ..FA_W) comes from an
AssetTable row with no on-foot test, and the outfit lock (Person 前期/後期デフォルト兵種 = all 137 classes) makes
デフォルト衣装 true in every class, so a horse / flier rider plays the standing set. The game's own rows of this kind for
playable lords (1630/1631/1646/1663/1678/1697/1715/1734/1747) use [AID, (weapon), SID_歩兵, デフォルト衣装, !重装移動,
!資格試験]; SID_歩兵 is in Job 属性スキル of infantry classes only.

AssetTable.bin, both files (Mods/romfs and 'Timeskip looks in Part 1'), rows found by content (numbers as of 2026-12-03):
- Solel   2182 [AID_ソレル, デフォルト衣装, 槍] -> AB_003MA_W2
          => [AID_ソレル, 槍, SID_歩兵, デフォルト衣装, !重装移動, !資格試験]
- Gladius 2154 [AID_グラディウス, デフォルト衣装, 剣] -> AB_119MA_W1
          => [AID_グラディウス, 剣, SID_歩兵, デフォルト衣装, !重装移動, !資格試験]
- Lyrah   2220 [AID_FW_ライラー, デフォルト衣装] -> AB_012FA_W#
          => [AID_FW_ライラー, SID_歩兵, デフォルト衣装, !重装移動, !資格試験]   (cutscene row 2221 untouched)
- Maria   2228 only the group [AID_マーナ, デフォルト衣装] => [AID_マーナ, SID_歩兵, デフォルト衣装, !重装移動, !資格試験];
          groups JID_無職 / デモ / 拠点 kept. The row also gives CD_105 / Heels / Clothes2; on a mount playable Maria still
          gets exactly those from row 2230 ([AID_マーナ, SID_[e]FW_mk_MariaLook], marker is her forced skill) - asserted.
- Eishet  2223 NOT changed: its group [AID_イシエト] is her whole look (body, head, hair, colours, 容姿) in every context,
          not only the battle set; gating it would strip her look on mounts / in cutscenes. Fixing her needs a separate
          animation row (insert after 2223), see CHANGES.md. (Owner 2026-12-03: no row; her battle set is gated in
          code instead, eishet_anim_gate_code.py.) AID_イリアナ (2nd group) is a story variable (CHANGES "Eishet riding pose"); no Person
          has it, and [AID_イシエト, AID_イリアナ] can never match when [AID_イシエト] does not.
Story Raksha / Lyrah rows (AID_ライラー) and every デモ group are untouched. Only 条件 of the 4 rows changes.

Edits the current files in place (later edits such as orpheus_portrait.py survive). First-run backups p1rec/bak_mountgate/
asset0.bin (Mods) / asset1.bin (Timeskip). Idempotent.
ORDER: lyrah_newpid.py and orpheus_portrait.py rebuild both AssetTables from their own older backups; if either is
ever re-run, run this script again afterwards."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/work33', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell
R = '/home/claude/out143/04007EF01F8AE000/'; G = R + 'Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_mountgate/'; os.makedirs(BK, exist_ok=True)
PATHS = [G + 'AssetTable.bin', R + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin']
TAIL = ['SID_歩兵', 'デフォルト衣装', '!重装移動', '!資格試験']
# (name, expected row as of 2026-12-03, アニメ, old 条件, new 条件)
T = [('Gladius', 2154, ['AB_119MA_W1'], [['AID_グラディウス', 'デフォルト衣装', '剣']], [['AID_グラディウス', '剣'] + TAIL]),
     ('Solel', 2182, ['AB_003MA_W2'], [['AID_ソレル', 'デフォルト衣装', '槍']], [['AID_ソレル', '槍'] + TAIL]),
     ('Lyrah', 2220, ['AB_012FA_W#'], [['AID_FW_ライラー', 'デフォルト衣装']], [['AID_FW_ライラー'] + TAIL]),
     ('Maria', 2228, ['AB_104FA_W#'],
      [['AID_マーナ', 'JID_無職'], ['AID_マーナ', 'デフォルト衣装'], ['AID_マーナ', 'デモ'], ['AID_マーナ', '拠点']],
      [['AID_マーナ', 'JID_無職'], ['AID_マーナ'] + TAIL, ['AID_マーナ', 'デモ'], ['AID_マーナ', '拠点']])]
EISHET = [['AID_イシエト'], ['AID_イシエト', 'AID_イリアナ']]
EMPTY = (None, '', [], 0, 0.0)

def allrows(K):
    S = Schema(K); out = []
    for ins in S.inst:
        t = S.types[ins['type']]
        out.append((ins['name'], [[cell(K, ins['rows'] + t['rs'] * r, f) for f in t['fields']] for r in range(ins['count'])]))
    return out

for n_, P in enumerate(PATHS):
    b = BK + 'asset%d.bin' % n_
    if not os.path.exists(b): shutil.copy(P, b)
    A = SK(P); rs = A.t['rs']; b0 = A.i['rows']; cnt = A.i['count']; names = [f[0] for f in A.F]
    AN = names.index('アニメ'); assert names[0] == '条件' and A.F[0][1] == 'string[,]', A.F[0][:2]
    before = [[cell(A.K, b0 + rs * r, f) for f in A.F] for r in range(cnt)]
    hit = {}
    for name, exp, anim, old, new in T:
        rr = [r for r in range(cnt) if before[r][AN] == anim and before[r][0] in (old, new)]
        assert rr == [exp], (P, name, rr)          # one row, and still where it was on 2026-12-03
        hit[rr[0]] = (name, new)
    # Maria: row 2230 must give playable Maria the same body / footsteps / material as 2228 (so gating loses only the set)
    m2 = [r for r in range(cnt) if before[r][0] and ['AID_マーナ', 'SID_[e]FW_mk_MariaLook'] in before[r][0]]
    assert len(m2) == 1 and m2[0] > 2228, m2
    assert all(before[m2[0]][i] == v for i, v in enumerate(before[2228]) if i not in (0, AN) and v not in EMPTY)
    # Eishet: left as is (see docstring)
    e = [r for r in range(cnt) if before[r][0] == EISHET]; assert e == [2223] and before[2223][AN] == ['AB_103FA_W#'], e
    for r, (name, new) in hit.items():
        if before[r][0] != new:
            A.rows = {'x': b0 + rs * r}; A.nested('x', 0, new)
    A.save(P)
    # ---- checks: this run (before -> after) and against the first-run backup
    B = SK(P); after = [[cell(B.K, B.i['rows'] + rs * r, f) for f in B.F] for r in range(B.i['count'])]
    assert len(after) == cnt
    for r in range(cnt):
        if r in hit: assert after[r][0] == hit[r][1] and after[r][1:] == before[r][1:], r
        else: assert after[r] == before[r], r
    KB, KA = IsFile(open(b, 'rb').read()), IsFile(open(P, 'rb').read())
    tb, ta = allrows(KB), allrows(KA)
    assert [x[0] for x in tb] == [x[0] for x in ta]
    assert tb[0][1].__len__() == ta[0][1].__len__()
    d0 = [r for r in range(len(ta[0][1])) if ta[0][1][r] != tb[0][1][r]]
    assert d0 == sorted(hit), ('rows differing from backup', d0)
    for r in d0: assert ta[0][1][r][1:] == tb[0][1][r][1:], r
    for (na, ra), (nb, rb_) in zip(ta[1:], tb[1:]): assert ra == rb_, ('other table changed', na)
    print(P[len(R):], 'rows', cnt, '| changed vs backup:', {r: hit[r][0] for r in d0}, '| other tables', [x[0] for x in ta[1:]], 'equal')
    for r in sorted(hit): print('  ', r, hit[r][0], after[r][0], after[r][AN])
