"""Owner 2026-12-02 ("Mars can transform but there is no transform animation and effects"): the animated morph
(ProcUnitMorph, 0x76ED40 with a parent proc) keeps the skill pointer and reads its 変身先 (+0x250) later, so it needs a
real skill row. Skill.bin SID_[e]FW_Mars_竜化: clone of the inert SID_エフェクト_操り with 変身先 = JID_FW_マーズ竜
(a 'data' field: 8-byte string pointer, as Person 兵種). Idempotent; backup p1rec/bak_marsskill/Skill.bin.
Run skill_tiers_fix.py afterwards (pad row last)."""
import sys
sys.path.insert(0, '/home/claude/work72')
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'
S = SK(P); N = 'SID_[e]FW_Mars_竜化'
assert S.F[125][0] == '変身先' and S.F[125][1] == 'data'
if N not in S.rows: S.clone('SID_エフェクト_操り', N)
S.sptr(N, 125, 'JID_FW_マーズ竜'); S.save(P)
S = SK(P); print(N, S.get(N, 125), {S.F[i][0]: S.get(N, i) for i in range(len(S.F)) if S.get(N, i) not in (None, 0, [], '', 1065353216)})
