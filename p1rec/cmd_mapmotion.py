"""Owner 2026-12-10 test after the target-menu route: "Repair - Animation is STILL not the forge animation with hammer?",
"War Cry - not taking effect, enemies are also not taunted".
Traced (main.mem, read only): the map gesture of a skill action (BMAPモーション, 0x7BAE60) is played by 0x7B7B00 (and the
matching step 0x7B7090) only when the skill's 表示 (Skill +0x2F2, file offset 754) has bit 9 (0x200) or the battle runs in map
mode ([seq+0x59F8], set at 0x7B260C from 0x825CD0). Every vanilla skill with a map-only gesture has bit 9: all 種類 3 Specials
(0x207), the 種類 2 songs (0x207, e.g. SID_熱狂の歌_３部, and the mod's own SID_FW_熱狂の歌（マーナ）, which already runs through
the same Combat Arts flow) and the tribal songs (0x201, BMAP 補助). The five path commands have 表示 3, so with combat
animations on their gesture is skipped. Not traced: whether bit 9 also changes how the debuff of War Cry is granted.
Change (Skill.bin, in place, idempotent): 表示 |= 0x200 on SID_FW_リポストの構え, SID_FW_鬨の声, SID_FW_修理, SID_FW_決闘,
SID_FW_盾の守り. Nothing else. SID_踊る (vanilla Dance, 表示 7, own combat Dance motion) is left as it is.
Owner 2026-12-10 retest: "War cry still doesn't do anything". The game's own foe-area song from the user's square,
SID_狂騒の歌_３部 (種類 2, 選択方法 4, 選択対象 1, 効果対象 1, 強制装備 IID_特技用妨害, 同時習得 SID_必中攻撃, 付与効果スキル
SID_混乱効果: the same targeting as War Cry), differs from SID_FW_鬨の声 (cloned from the self stance SID_FW_リポストの構え) in
有効行動 4095 vs 2595 and 表示 0x207 vs 0x203 (plus range, text, effects, motion). War Cry now takes the song's 有効行動 4095 and 表示
0x207. Not traced: what 有効行動 and 表示 bit 2 do in code; this is a match to the working vanilla skill, not a verified cause.
Owner 2026-12-10 test: "war cry go into combat view but there is no effect (it should just stay on map with enemies nerfed and
also play a roaring effect with sound) - the nerf did work not sure about tauting". Read in code (kings_order_fix.py, 2026-12-08):
for this skill kind, 表示 bit 2 (value 4) off means the action is played on the map (0x7B3D50 -> 0x7BAA40 with w1 = 1); the song's
0x207 has it on, so War Cry got a battle scene. War Cry now 表示 0x203 (bits 0, 1, 9), 有効行動 4095 kept. Not known: which of the
two earlier changes (有効行動 4095 or 表示 bit 2) made the debuff work; if it stops working, bit 2 is the suspect.
Visual: 発動エフェクト = the song's own Bmap_BrazeArts_Song2_Trigger (a stand-in: the game has no roar effect in Skill.bin; not
previewed). Sound unchanged (SE_ACT_Gambit_ZOC_Appear, plus 演出ボイス BlazeArts1, the unit's arts shout).
Owner 2026-12-10: "select a better effect for it that place the unit's voiceline for taunt". Searched the update romfs (owner's
second PC, read only): no Taunt / Provoke / War Cry effect or voice category exists. Map effect: Bmap_Stratagem_Trigger_Assault (the
Assault gambit's map start-up burst, used by SID_火計). Voice: 演出ボイス 'Strategy' (the per-character gambit shout,
V_<lang>_AV_<id>_Strategy_NN, nearly every voice ID has it; BlazeArts1..6 exist for only 18 voice IDs, so 'BlazeArts1' was silent for
most units). Not verified: that this field accepts a category other than BlazeArtsN (no vanilla skill uses one). Sound:
SE_ACT_Gambit_Assault (name found in the sound data; not heard). Previous version cmd_mapmotion.before_warcryfx.py.
Backup bak_cmdmapmotion/Skill.bin (first run). Run after war_cry.py, repair.py, duel.py, shield_ally.py and the Riposte
script when they are rerun. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_cmdmapmotion/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
ROWS = ['SID_FW_リポストの構え', 'SID_FW_鬨の声', 'SID_FW_修理', 'SID_FW_決闘', 'SID_FW_盾の守り']
S = SK(G + 'Skill.bin'); J = [f[0] for f in S.F].index('表示'); assert S.F[J][1] == 'b16' and S.F[J][3] == 754
for k in ROWS:
    v = S.get(k, J); assert v & ~0x204 == 3, (k, v)
    if v != v | 0x200: S.num(k, J, v | 0x200)
WC = 'SID_FW_鬨の声'; JA = [f[0] for f in S.F].index('有効行動'); assert S.F[JA][1] == 'b16'
SONG = 'SID_狂騒の歌_３部'
for j, want in ((J, S.get(SONG, J) & ~4), (JA, S.get(SONG, JA))):   # 表示 0x203: bit 2 off = played on the map (see above)
    assert want in (0x203, 4095), want
    if S.get(WC, j) != want: S.num(WC, j, want)
JE = [f[0] for f in S.F].index('発動エフェクト'); assert S.F[JE][1] == 'string'
FX = 'Bmap_Stratagem_Trigger_Assault'; assert S.get('SID_火計', JE) == FX   # the Assault gambit's map start-up burst
if S.get(WC, JE) != FX: S.sptr(WC, JE, FX)
JV = [f[0] for f in S.F].index('演出ボイス'); JS = [f[0] for f in S.F].index('発動サウンド')
assert S.F[JV][1] == 'string' and S.F[JS][1] == 'string'
if S.get(WC, JV) != 'Strategy': S.sptr(WC, JV, 'Strategy')
if S.get(WC, JS) != 'SE_ACT_Gambit_Assault': S.sptr(WC, JS, 'SE_ACT_Gambit_Assault')
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin'); diff = []
for k in N.rows:
    for j in range(len(N.F)):
        a, b = N.get(k, j), (B.get(k, j) if k in B.rows else None)
        if a != b: diff.append((k, N.F[j][0], b, a))
assert len(N.rows) == len(B.rows)
for d in diff: print(d)
assert all(d[0] in ROWS and d[1] == '表示' or d[0] == WC and d[1] in ('有効行動', '発動エフェクト', '演出ボイス', '発動サウンド')
           or d[0] == 'SID_FW_盾の守り' and d[1] in ('無効スキル', '配置確率')
           or d[0] == 'SID_FW_修理' and d[1] == 'BMAPモーション' or d[0] == 'SID_[e]FW_鬨の声[効果]' for d in diff), diff   # shield_target.py, repair_motion_test.py
print('cmd map motion: ok', len(diff), 'cells')
