"""Owner 2026-12-02: in NG+ every flame lord has his / her Blaze relic (the lords' "Drake's treasures": Red Jewel,
Ink-Black Wen, Mahadu's Right Arm, Obsidian, Blood Pattern, Dhaba's Compass, Orchel's machine body, Seven-Star Engine,
the Captain's Heart Core) from the start. Found: the relic is Person 固有アイテム, shown while its 固有アイテム条件
variable 連動_ブレイズ固有アイテム表示_<lord> is on; that variable follows オーバーブレイズ許可_<lord> (or a story flag for
Bertrand / Orchel), which follows the date flag 同期_日付_オーバーブレイズ許可_<lord>. Variable 条件 = OR of AND groups.
Change (Variable.bin): each of those 条件 gets two more OR groups: [FW_周回] (the hub stub's NG+ test) and
[因果報酬_レベル_3章以降, !因果報酬_状態_3章以降, 因果報酬_レベル_4章以降, !因果報酬_状態_4章以降] (both boons owned and ON).
Backup p1rec/Variable.before_ngrelic.bin. Idempotent."""
import sys
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'
def byname(X):
    X.rows = {cell(X.K, X.i['rows'] + X.t['rs'] * r, X.F[0]): X.i['rows'] + X.t['rs'] * r for r in range(X.i['count'])}
    return X
V = byname(SK(G)); J = [j for j, f in enumerate(V.F) if f[0] == '条件'][0]
NG = [['FW_周回'], ['因果報酬_レベル_3章以降', '!因果報酬_状態_3章以降', '因果報酬_レベル_4章以降', '!因果報酬_状態_4章以降']]
# Dietrich left out (owner 2026-12-05: Wen only from the story; dietrich_wen_story.py)
LORDS = ['カイ', 'セオドラ', 'レダ', 'ベルトラン', 'タリムーン', 'オルヘル', 'アナトリア', 'イシュマール']
names = ['オーバーブレイズ許可_' + l for l in LORDS] + ['連動_ブレイズ固有アイテム表示_ベルトラン_文様', '連動_ブレイズ固有アイテム表示_オルヘル_機械']
before = {k: [cell(V.K, V.o(k), f) for f in V.F] for k in V.rows}
for n in names:
    c = [g for g in V.get(n, J) if g not in NG]
    assert len(c) == 1, (n, c); V.nested(n, J, c + NG)
V.save(G)
W = byname(SK(G))
for k in W.rows:
    row = [cell(W.K, W.o(k), f) for f in W.F]
    if k in names: assert row[J] == before[k][J][:1] + NG and row[:J] + row[J + 1:] == before[k][:J] + before[k][J + 1:], k
    else: assert row == before[k], k
for n in names: print(n, W.get(n, J))
