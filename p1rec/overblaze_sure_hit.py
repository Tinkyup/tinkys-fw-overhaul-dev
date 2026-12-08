"""Owner 2026-12-08: "make the overblazed blaze arts always hit for Anatolia, Cai and Orchel". SID_必中攻撃 (as Theodora's Burst arts) goes into the 同時習得スキル of their
attacking arts that only exist in Overblaze:
  Cai: the two （バースト） rows (threshold 0 = swapped in by SID_ブレイズ中, 0x85FD40) and SID_冥炎星 (needs SID_ブレイズ中).
  Orchel: SID_シュトラール, SID_ランツェ (need SID_ブレイズ中).
  Anatolia: the Dragon Strike stages reached at a gauge of 6 or more (バースト閾値, field 123). Overblaze starts at 6 (0x6CD3B0; 1 only for 機構 units), so stages below 6 are
  never Overblaze. Story-map copies (SID_SC*) are not touched. Help: "Guaranteed to hit." as the game words it; own labels where the text is shared with other rows.
Backups bak_obsurehit/ (first run). Idempotent."""
import sys, os, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
import msbtx
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; F = R + 'GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_obsurehit/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst'):
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
S = SK(F); assert S.F[122][0] == 'バーストスキル' and S.F[123][0] == 'バースト閾値'
DR = sorted({S.get(k, 122) for k in S.rows if k and k.startswith('SID_龍波') + k.startswith('SID_煌龍波') + k.startswith('SID_波動廻龍勁') and S.get(k, 122) and S.get(k, 123) >= 6}); assert len(DR) == 9, DR
T = {'SID_冥炎弾（バースト）': 'MSID_H_FW_OB_DarkFlame', 'SID_冥炎波（バースト）': 'MSID_H_B_DarkWave', 'SID_冥炎星': 'MSID_H_DarkStar', 'SID_シュトラール': 'MSID_H_Strahl', 'SID_ランツェ': 'MSID_H_Lanze'}
for k in DR: T[k] = 'MSID_H_FW_OB_DragonSurge' if '龍波３' in k else S.get(k, 2)
for k, h in T.items():
    l = S.get(k, 119); assert 'SID_ブレイズアーツ使用' in l and (k in DR or S.get(k, 30) == [['SID_ブレイズ中']] or 'バースト' in k)
    if 'SID_必中攻撃' not in l: S.strs(k, 119, l[:-1] + ['SID_必中攻撃'] + l[-1:])
    if S.get(k, 2) != h: S.sptr(k, 2, h)
for h in set(T.values()): assert all(k in T for k in S.rows if k and S.get(k, 2) == h), h
S.save(F)
X = {'MSID_H_FW_OB_DarkFlame': ('Unleashes dark flames. Guaranteed to hit.\nApplies Underworld Flame to spaces in range.', '施放猛烈燃烧的冥炎，必定命中。\n将攻击范围的地形变为“冥炎”。', 'MSID_H_B_DarkFlame'),
     'MSID_H_B_DarkWave': ('Unleashes dark flames over a wide area.\nGuaranteed to hit. Applies Underworld Flame\nto spaces in range.', '对广范围施放冥炎的范围攻击。\n必定命中。\n将攻击范围的地形变为“冥炎”。'),
     'MSID_H_DarkStar': ('Unleashes dark flames that explode on hit.\nGuaranteed to hit. Applies Underworld Flame\nto spaces in range. (Once per map.)', '施放命中后会爆炸的冥炎，必定命中。\n将攻击范围的地形变为“冥炎”。\n（1张战斗地图中仅能使用1次）'),
     'MSID_H_Strahl': ('Attacks foes in a wide area with a beam\nof light. Guaranteed to hit.', '发射炫目的光线，\n对广范围的敌人进行攻击。\n必定命中。'),
     'MSID_H_Lanze': ('Pierces a foe with a beam of light.\nGuaranteed to hit. Effective vs. undead.', '用炫目的光线射穿敌人。\n必定命中。对冥魔有效。'),
     'MSID_H_FW_OB_DragonSurge': ('Unleashes force refined within the body\nas an area attack. Guaranteed to hit.\nCan destroy obstacles.', '施放体内精炼出的劲进行范围攻击。\n必定命中。可破坏障碍物。', 'MSID_H_DragonSurge'),
     'MSID_H_GlitterDragonSurge': ('Unleashes force refined within the body\nas an area attack. Guaranteed to hit.\nCan destroy obstacles.', '打出体内精炼出的劲进行范围攻击。\n必定命中。可破坏障碍物。'),
     'MSID_H_RevolveDragonSurge': ('Unleashes a spiral of energy.\nGuaranteed to hit. Can destroy obstacles.', '打出精炼成螺旋的气。\n必定命中。可破坏障碍物。'),
     'MSID_H_SevenStarsSurge': ('Unleashes a devastating wave with the\npower of the arcane secret. Guaranteed to\nhit. Can destroy obstacles.', '用深奥义之力施放的强大一击。\n必定命中。可破坏障碍物。')}
assert set(X) == set(T.values()), set(X) ^ set(T.values())
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for h, v in X.items():
        q = v[n].split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n]
        if h in M.labels: M.texts[M.labels[h]] = (v[n] + '\0').encode()
        else: M.add(h, (v[n] + '\0').encode(), v[2])
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
A, B = SK(BK + 'GameData_Skill.bin'), SK(F); assert list(A.rows) == list(B.rows)
for k in A.rows:
    if k:
        for j in range(len(B.F)):
            if A.get(k, j) != B.get(k, j): print(k, B.F[j][0], A.get(k, j), '->', B.get(k, j))
