"""Credna cannot Repair while mounted (owner 2026-12-14: "add restriction that he cannot use repair while mounted").
Skill.bin SID_FW_修理 無効スキル (field 31, data[,]) [] -> [[SID_騎兵], [SID_飛行]], the same list the game gives
SID_計略の達人 / SID_前線計略術 ("not on horseback or flying"). Command skills honour this field: the game's own fist arts
(e.g. SID_豪拳一撃) carry 無効スキル [[SID_銃装備]]. Every mounted Job row has SID_騎兵 and every flying row SID_飛行 in its
skill list (field 20); the dismounted rows (…下馬) have SID_歩兵 instead, so Credna can Repair again after dismounting.
This applies to every unit with Repair; the Blacksmith (the only class with it) is infantry, so only Credna's person Repair
(credna_repair.py) is affected in practice.
Backup p1rec/bak_repairmount/Skill.bin before the first run; idempotent; diff against the backup = this cell only.
ORDER: after cmd_classes_1214.py (any script that rebuilds Skill.bin from an older backup must be followed by this one)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'
BK = '/home/claude/p1rec/bak_repairmount/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy2(G, BK + 'Skill.bin')
WANT = [['SID_騎兵'], ['SID_飛行']]
K = SK(G); assert K.F[31][0] == '無効スキル' and K.F[31][1] == 'data[,]', K.F[31]
for s in ('SID_騎兵', 'SID_飛行'): assert s in K.rows, s
if K.get('SID_FW_修理', 31) != WANT:
    assert not K.get('SID_FW_修理', 31), K.get('SID_FW_修理', 31)
    K.nested('SID_FW_修理', 31, WANT); K.save(G)
B, N = SK(BK + 'Skill.bin'), SK(G)
assert list(B.rows) == list(N.rows)
diff = [(k, i) for k in N.rows for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)]
print('cells changed vs backup:', diff, '->', N.get('SID_FW_修理', 31))
assert diff in ([], [('SID_FW_修理', 31)]), diff
