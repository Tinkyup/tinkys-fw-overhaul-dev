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
# 2026-12-12 second step (owner, after testing: "duel still does not have proper voiceline, it should be like war cry"): the voice
# alone was not enough. Duel also gets War Cry's 発動エフェクト (141, none before) and 発動サウンド (151, was SE_ACT_Gambit_ZOC_Appear).
# Not traced in code which of the two starts the voice; War Cry, whose voice the owner hears, has all three.
assert (S.F[141][0], S.F[151][0]) == ('発動エフェクト', '発動サウンド')
for j in (141, 151):
    w = S.get('SID_FW_鬨の声', j); assert w
    if S.get('SID_FW_決闘', j) != w: S.sptr('SID_FW_決闘', j, w)
# 2026-12-14 night (owner: "Duel does not go into a fight. It only marks the target"): duel_code.py's GVC plays the voice of the
# granted mark's row when the duel pair is placed, so the mark SID_[e]FW_決闘[印] gets the same 演出ボイス. Only the battle scene's
# ActionRazeBlaze reads 演出ボイス otherwise (main.mem 0x10F7978), never for a status row.
if S.get('SID_[e]FW_決闘[印]', 150) != v: S.sptr('SID_[e]FW_決闘[印]', 150, v)
S.save(G + 'Skill.bin')
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
diff = [(r, i) for r in ('SID_FW_決闘', 'SID_[e]FW_決闘[印]') for i in range(len(S.F)) if S.get(r, i) != B.get(r, i)]   # 2026-12-14: only its own rows (the backup predates rows added by later scripts, so a whole-table diff no longer runs)
assert all(r in ('SID_FW_祈り', 'SID_FW_集中') or (r, i) in {('SID_FW_決闘', j) for j in (141, 150, 151)} | {('SID_[e]FW_決闘[印]', 150)} for r, i in diff), diff[:5]   # 祈り / 集中: later scripts (pray_heal.py, channel_motion.py); assert S.get('SID_FW_決闘', 150) == 'Strategy'
print('duel voice:', S.get('SID_FW_決闘', 150), S.get('SID_FW_決闘', 141), S.get('SID_FW_決闘', 151), 'diff', diff)
