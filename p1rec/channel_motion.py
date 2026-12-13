"""Owner 2026-12-12: "black magic command has a delay for some reason". Seen in Eden (Sophia, Sage, test-only Job.bin giving her
Channel; nothing saved): after Channel's banner she stood ~5 s with no gesture, then the aura came and control returned. Pray on
her (close-up gesture 補助) was instant. A test Skill.bin with only Channel's BMAPモーション changed (BmapArtsM) still waited;
one with only its 戦闘モーション changed to 補助 was instant. So the close-up gesture 'Charge' is the wait (cause inside the game
code not traced: most likely the Sage has no close-up Charge clip and the scene waits for a time-out).
Change: Skill.bin SID_FW_集中 戦闘モーション (field 147) 'Charge' -> '補助' ('Rod', as Pray). 2026-12-13 (owner: "black magic has a good visual effect but can you find a good stance for it?"): the map gesture (148)
'Charge' -> 'BmapArtsM' (the cast pose of the game's magic combat arts, e.g. 冥炎弾). Seen in Eden with 147 '補助': Sophia
casts with the purple aura and control returns in about 2 s (no wait).
channel.py sets the same values, so a rerun of it agrees. Backup bak_channelmotion/ (first run). In place, idempotent, diffs
against the backup (only that one field may differ)."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_channelmotion/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'GameData_Skill.bin')
S = SK(G + 'Skill.bin'); assert (S.F[147][0], S.F[148][0]) == ('戦闘モーション', 'BMAPモーション')
assert S.get('SID_FW_祈り', 147) == '補助'
if S.get('SID_FW_集中', 147) != '補助': S.sptr('SID_FW_集中', 147, '補助')
if S.get('SID_FW_集中', 148) != 'BmapArtsM': S.sptr('SID_FW_集中', 148, 'BmapArtsM')
S.save(G + 'Skill.bin')
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
diff = [(r, i) for r in S.rows for i in range(len(S.F)) if S.get(r, i) != B.get(r, i)]
assert all((r, i) in (('SID_FW_集中', 147), ('SID_FW_集中', 148)) or r == 'SID_FW_祈り' or (r, i) in (('SID_FW_決闘', 141), ('SID_FW_決闘', 151)) for r, i in diff), diff[:5]
assert (S.get('SID_FW_集中', 147), S.get('SID_FW_集中', 148)) == ('補助', 'BmapArtsM')   # 祈り: pray_heal.py; 決闘 141 / 151: duel_voice.py second step
print('channel motion:', S.get('SID_FW_集中', 147), S.get('SID_FW_集中', 148), 'diff', diff)
