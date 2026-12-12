"""Owner 2026-12-12: "duel command should have a voiceline same like war cry". Skill.bin SID_FW_決闘 演出ボイス (field 150)
'BlazeArts1' -> War Cry's 'Strategy' (SID_FW_鬨の声). Backup bak_duelvoice/ (first run). In place, idempotent, diffs against the
backup (only that one field may differ)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_duelvoice/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'GameData_Skill.bin')
S = SK(G + 'Skill.bin'); assert S.F[150][0] == '演出ボイス'
v = S.get('SID_FW_鬨の声', 150); assert v == 'Strategy', v
S.sptr('SID_FW_決闘', 150, v)
S.save(G + 'Skill.bin')
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
diff = [(r, i) for r in S.rows for i in range(len(S.F)) if S.get(r, i) != B.get(r, i)]
assert diff in ([], [('SID_FW_決闘', 150)]), diff[:5]; assert S.get('SID_FW_決闘', 150) == 'Strategy'
print('duel voice:', S.get('SID_FW_決闘', 150), 'diff', diff)
