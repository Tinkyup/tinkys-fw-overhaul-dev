"""Owner 2026-12-13: "aim has good vfx but the animation should be the aiming with arrow on the bow animation".
Aim (SID_FW_狙い) had the gesture 射弱 (モーション key -> AnimSet column AttackS1: the bow's draw AND shot) for both the close-up
(戦闘モーション, field 147) and the map (BMAPモーション, field 148). Change: map (148) -> 'Charge'; close-up (147) -> '補助' ('Charge' there gave a ~5 s wait in Eden, 2026-12-13), the column whose bow clips are
AB_999(M|F)A_W4_Charge (present in the update romfs, checked on the owner's PC; class sets without their own Charge take the
generic one as for every empty slot). repair_hammer_code.py's gesture list already lets 'Charge' through for SID_FW_狙い.
Backup bak_aimmotion/ (first run). In place, idempotent; diffs against the backup (only these two cells may differ)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_aimmotion/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'GameData_Skill.bin')
A = 'SID_FW_狙い'
V = {147: '補助', 148: 'Charge'}   # 2026-12-13: close-up 'Charge' gave a ~5 s wait in Eden (as Channel's did); 補助 as Channel
S = SK(G + 'Skill.bin'); assert (S.F[147][0], S.F[148][0]) == ('戦闘モーション', 'BMAPモーション')
for j in (147, 148):
    if S.get(A, j) != V[j]: S.sptr(A, j, V[j])
S.save(G + 'Skill.bin')
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
diff = [(r, i) for r in S.rows for i in range(len(S.F)) if S.get(r, i) != B.get(r, i)]
assert set(diff) <= {(A, 147), (A, 148)} and len(S.rows) == len(B.rows), diff[:5]
print('aim motion:', S.get(A, 147), S.get(A, 148), 'diff', diff)
