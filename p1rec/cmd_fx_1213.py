"""Owner 2026-12-13: "Ensure all commands have proper on map visual and sound effects".
Skill.bin 発動エフェクト (141) / 発動サウンド (151) of the path commands that had none (checked: every SID_FW_ row with a コマンド名):
  SID_FW_リポストの構え (Riposte)  141 None -> MartialArts_StatusUP_00 (the game's one-shot buff effect of the [付与] skills), 151 None -> SE_ACT_Gambit_ZOC_Appear
  SID_FW_修理 (Repair)             141 None -> Bmap_StatusUp (151 SE_EVT_Weapon_Forge kept)
  SID_FW_盾の守り (Shield Ally)     141 None -> MartialArts_StatusUP_00 (151 SE_ACT_Gambit_ZOC_Appear kept)
The others already had both (War Cry, Duel, Pray, Channel, Aim, Backstab, Soar, Rev Up, Bau Cry); Dance is the game's own.
Effect / sound names: values the base game's Skill.bin uses. Not Bmap_Stratagem_DefenseA: in Eden (12-13) it is the formation effect, it kept playing and the command banner waited for A.
Backup bak_cmdfx/. In place, idempotent. ORDER: after pathcmd4.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
X = Build('cmdfx'); S = X.S
assert X.sf[141] == '発動エフェクト' and X.sf[151] == '発動サウンド'
FX = {'SID_FW_リポストの構え': ('MartialArts_StatusUP_00', 'SE_ACT_Gambit_ZOC_Appear'),
      'SID_FW_修理': ('Bmap_StatusUp', 'SE_EVT_Weapon_Forge'),
      'SID_FW_盾の守り': ('MartialArts_StatusUP_00', 'SE_ACT_Gambit_ZOC_Appear')}
for k, (e, snd) in FX.items():
    X.st(k, 141, e); X.st(k, 151, snd)
X.save()
B, N = SK(X.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda Z, k: [Z.get(k, i) for i in range(len(Z.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= set(FX), diff
for k in FX: print(k, [(N.F[i][0], B.get(k, i), N.get(k, i)) for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)])
